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

    def test_reset_world_scope_and_backup(self):
        files = ["level.dat", "playerdata/user.dat", "advancements/user.json", "stats/user.json",
                 "data/ftb_lib/universe.dat", "DIM-1/map", "DIM1/map", "AoA_Abyss/map"]
        keep = ["mods/main.jar", "config/example.cfg", "scripts/a.zs", "ops.json", "whitelist.json",
                "eula.txt", "backups/test.zip", "other/level.dat", "logs/latest.log"]
        for name in files:
            ws.write(self.base / "world" / name, b"save")
        for name in keep:
            ws.write(self.base / name, b"keep")
        plan = self.call("preview-reset")
        self.assertEqual(plan["folders"], ["world"])
        self.assertTrue((self.base / "world/level.dat").exists())
        result = self.call("reset-world", confirmed=True, revision=plan["revision"])
        self.assertFalse(result["launched"])
        self.assertFalse((self.base / "world").exists())
        self.assertTrue((self.base / "server.properties").exists())
        for name in files:
            self.assertEqual((self.root / result["backup"] / "world" / name).read_bytes(), b"save")
        for name in keep:
            self.assertEqual((self.base / name).read_bytes(), b"keep")
        with self.assertRaises(ValueError):
            self.call("reset-world", confirmed=True, revision=plan["revision"])

    def test_reset_requires_confirmation_unchanged_world_and_stopped_server(self):
        level = self.base / "world/level.dat"
        ws.write(level, b"old")
        rev = self.call("preview-reset")["revision"]
        with self.assertRaises(ValueError):
            self.call("reset-world", revision=rev)
        with patch.dict(manager.JOBS, {self.key: unittest.mock.Mock()}), self.assertRaises(ValueError):
            self.call("reset-world", confirmed=True, revision=rev)
        with patch.object(manager, "check_port", side_effect=ValueError), self.assertRaises(ValueError):
            self.call("reset-world", confirmed=True, revision=rev)
        ws.write(level, b"changed")
        with self.assertRaisesRegex(ValueError, "已变化"):
            self.call("reset-world", confirmed=True, revision=rev)
        self.assertEqual(level.read_bytes(), b"changed")

    def test_reset_invalid_paths_and_client(self):
        for name in ("../other", "C:\\other", "", "mods", "config", "nested/world", ".private"):
            ws.write(self.base / "server.properties", f"level-name={name}\n".encode())
            if name in ("config", "mods"):
                ws.write(self.base / name / "level.dat", b"protected")
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.call("preview-reset")
        key = "1.12.2/pkg/client"
        ws.write(self.root / key / "world/level.dat", b"client")
        with self.assertRaises(ValueError):
            self.call("preview-reset", key=key)
        ws.write(self.base / "server.properties", b"level-name=world\n")
        ws.write(self.base / "world/level.dat", b"save")
        linked = ws.linked
        with patch.object(ws, "linked", side_effect=lambda p: p.name == "world" or linked(p)):
            with self.assertRaisesRegex(ValueError, "链接"):
                self.call("preview-reset")

    def test_reset_launch_preflight_and_failure(self):
        ws.write(self.base / "server.properties", b"level-name=\\u6D4B\\u8BD5\r\nlevel-seed=42\r\n")
        level = self.base / "测试/level.dat"
        ws.write(level, b"save")
        plan = self.call("preview-reset")
        self.assertTrue(plan["fixedSeed"])
        self.assertEqual(plan["folders"], ["测试"])
        args = dict(confirmed=True, launch=True, revision=plan["revision"])
        with patch.object(manager, "java_path", return_value="java"):
            with self.assertRaisesRegex(ValueError, "EULA"):
                self.call("reset-world", **args)
            self.assertTrue(level.is_file())
            ws.write(self.base / "eula.txt", b"eula=true\n")
            with patch.object(manager, "Job", side_effect=OSError("launch failed")):
                result = self.call("reset-world", **args)
        self.assertEqual(result["launchError"], "launch failed")
        self.assertTrue((self.root / result["backup"] / "测试/level.dat").is_file())

    def test_reset_split_dimensions_rollback_and_launch(self):
        ws.write(self.base / "eula.txt", b"eula=true\n")
        ws.write(self.base / "bukkit.yml", b"")
        folders = ["world", "world_nether", "world_the_end"]
        for name, sub in zip(folders, ["region", "DIM-1", "DIM1"]):
            ws.write(self.base / name / "level.dat", b"save")
            (self.base / name / sub).mkdir()
        plan = self.call("preview-reset")
        self.assertEqual(plan["folders"], folders)
        rename = Path.rename

        def fail_second(source, target):
            if source == self.base / folders[1]:
                raise PermissionError("busy")
            return rename(source, target)

        with patch.object(Path, "rename", fail_second), self.assertRaises(PermissionError):
            self.call("reset-world", confirmed=True, revision=plan["revision"])
        self.assertTrue(all((self.base / name / "level.dat").exists() for name in folders))
        with patch.object(manager, "java_path", return_value="java"), patch.object(manager, "Job") as job:
            result = self.call("reset-world", confirmed=True, launch=True, revision=plan["revision"])
            self.assertTrue(result["launched"])
            job.assert_called_once()
        self.assertTrue(all((self.root / result["backup"] / name / "level.dat").exists() for name in folders))
