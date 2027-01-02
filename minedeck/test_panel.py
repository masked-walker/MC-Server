"""Run with python -B -m unittest discover -s minedeck. No real server is started."""
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import manager
import workspace as ws


def jar():
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        archive.writestr("Example.class", b"fixture")
        archive.writestr("info.txt", b"mod info")
    return data.getvalue()


class PanelTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for mock in (patch.object(ws, "ROOT", self.root), patch.object(manager, "JOBS", {}),
                     patch.object(manager, "check_port")):
            mock.start()
            self.addCleanup(mock.stop)
        self.key = "1.12.2/测试服 A"
        self.base = self.root / self.key
        ws.write(self.base / "minecraft_server.1.12.2.jar", jar())
        ws.write(self.base / "forge-1.12.2-installer.jar", jar())
        ws.write(self.base / "forge-1.12.2.jar", jar())
        ws.write(self.base / "server.properties", b"server-port=25565\r\nmax-players=4\r\n")

    def call(self, op, binary=None, **args):
        return manager.dispatch(op, {"key": self.key, **args}, binary)

    def test_discover_clone_import(self):
        ws.write(self.base / "world/level.dat", b"world")
        ws.write(self.base / "mods/main.jar", jar())
        ws.write(self.base / "logs/latest.log", b"log")
        result = self.call("create", name="B", version="1.12.2", port=25566, source=self.key)
        clone = self.root / result["key"]
        self.assertFalse((clone / "world").exists())
        self.assertFalse((clone / "logs").exists())
        self.assertTrue((clone / "mods/main.jar").exists())
        config = self.call("detail", key=result["key"])["config"]
        self.assertEqual((config["runtime"], config["port"]), ("forge-1.12.2.jar", 25566))
        self.assertFalse(config["eula"])
        key = self.call("create", jar(), name="C", version="1.21.1", port=25567)["key"]
        self.assertEqual(self.call("detail", key=key)["config"]["java"], 21)
        self.assertEqual(len(self.call("list")["items"]), 3)
        with self.assertRaises(ValueError):
            self.call("create", name="B", version="1.12.2", port=25568, source=self.key)

    def test_client_mod_lifecycle(self):
        key = "1.12.2/pkg/客户端"
        folder = self.root / key / "overrides"
        folder.mkdir(parents=True)
        self.call("upload", jar(), key=key, name="A.jar")
        self.assertFalse(self.call("detail")["mods"])
        with self.assertRaises(ValueError):
            self.call("start", key=key)
        self.call("disable", key=key, path="mods/A.jar")
        self.call("upload", jar(), key=key, name="B.jar", replace="mods-disabled/A.jar")
        self.assertTrue((folder / "mods-disabled/B.jar").exists())
        self.call("enable", key=key, path="mods-disabled/B.jar")
        info = self.call("jar", key=key, group="mods", path="mods/B.jar", member="info.txt")
        self.assertEqual(info["text"], "mod info")
        result = self.call("delete", key=key, path="mods/B.jar")
        self.assertFalse((folder / "mods/B.jar").exists())
        self.assertTrue((self.root / result["backup"]).is_file())

    def test_edit_history_and_stale_save(self):
        file = dict(group="config", path="config/folder/a.json")
        self.call("create-file", **file)
        revision = self.call("read", **file)["revision"]
        first = self.call("save", **file, revision=revision, text='{"name":"测试"}')
        self.assertEqual((self.root / first["backup"]).read_text(), "{}\n")
        with self.assertRaises(ValueError):
            self.call("save", **file, revision=revision, text="{}")
        self.call("save", **file, revision=first["revision"], remove=True)
        self.assertFalse((self.base / file["path"]).exists())

    def test_path_and_runtime_guards(self):
        for path in ("../A.jar", "C:\\A.jar", "sub/A.jar"):
            with self.assertRaises(ValueError):
                self.call("upload", jar(), name=path)
        with self.assertRaises(ValueError):
            self.call("create-file", group="code", path="scripts/../file.js")
        with self.assertRaises(ValueError):
            self.call("configure", minimum=1, maximum=2, java=8, port=25565, runtime="bad.jar")
        with patch.object(manager, "java_path", return_value="java"):
            with self.assertRaises(ValueError):
                self.call("start")
            self.assertFalse((self.base / "eula.txt").exists())
            self.call("configure", minimum=1, maximum=2, java=8, port=25570, runtime="forge-1.12.2.jar")
            self.assertEqual(self.call("detail")["config"]["port"], 25570)
            self.assertIn(b"max-players=4\r\n", (self.base / "server.properties").read_bytes())

    def test_modern_forge(self):
        name = "win_args.txt" if ws.os.name == "nt" else "unix_args.txt"
        relative = "libraries/net/minecraftforge/forge/1.20.1-47.4.0/" + name
        ws.write(self.root / "1.20.1/forge" / relative, b"args")
        config = self.call("detail", key="1.20.1/forge")["config"]
        self.assertEqual((config["runtime"], config["java"]), ("@" + relative, 17))
