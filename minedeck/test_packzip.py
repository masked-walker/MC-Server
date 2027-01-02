"""ZIP import and temporary upload lifecycle, using disposable local instances."""
import http.client
import io
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
import zipfile

import manager
import packzip
import server
import workspace as ws


def zipped(entries):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in entries.items():
            archive.writestr(name, data)
    return stream.getvalue()


JAR = zipped({"Example.class": b"fixture", "META-INF/MANIFEST.MF": b"Main-Class: Example\n"})
FORGE = "forge-1.12.2-14.23.5.2854.jar"
MANIFEST = {"name": "测试包", "minecraft": {"version": "1.12.2", "modLoaders": [
    {"id": "forge-14.23.5.2854", "primary": True}]}, "files": []}


class ImportTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for mock in (patch.object(ws, "ROOT", self.root), patch.object(manager, "JOBS", {}),
                     patch.object(manager, "check_port")):
            mock.start()
            self.addCleanup(mock.stop)
        self.data = dict(name="新服务器", version="1.12.2", port=25567, source="@zip",
                         runtime="server.jar", disabled=[], trusted=True)
        self.dest = self.root / "1.12.2/新服务器"

    def install(self, entries, **args):
        return manager.dispatch("create-zip", {**self.data, **args}, io.BytesIO(zipped(entries)))

    def test_wrapped_client_pack(self):
        template = self.root / "1.12.2/模板"
        for name in (FORGE, "minecraft_server.1.12.2.jar", "libraries/dep.jar", "mods/old.jar",
                     "mods-disabled/UI.jar", "unrelated.jar"):
            ws.write(template / name, JAR)
        ws.write(template / "config/old.cfg", b"old")
        entries = {"测试/manifest.json": json.dumps(MANIFEST),
                   "测试/overrides/mods/main.jar": JAR, "测试/overrides/mods/AoAInfo-1.jar": JAR,
                   "测试/overrides/mods/UI.jar": JAR, "测试/overrides/mods/Other.jar.disabled": JAR,
                   "测试/overrides/config/新.cfg": b"new", "测试/overrides/scripts/blocks.zs": b"script",
                   "测试/overrides/structures/active/test.rcst": b"struct",
                   "测试/overrides/resources/assets/lang.txt": b"content",
                   "测试/overrides/shaderpacks/skip.zip": b"ignored",
                   "测试/overrides/world/level.dat": b"old", "测试/overrides/eula.txt": b"eula=true",
                   "__MACOSX/._foo": b"skip"}
        preview = manager.preview_zip(io.BytesIO(zipped(entries)))
        self.assertEqual((preview["title"], preview["version"], preview["loader"]),
                         ("测试包", "1.12.2", "forge-14.23.5.2854"))
        core, = preview["cores"]
        self.assertEqual(core["disabled"], ["ui.jar"])
        self.assertEqual([m["name"] for m in preview["mods"] if m["client"]], ["AoAInfo-1.jar"])
        self.assertEqual([m["name"] for m in preview["mods"] if m["disabled"]], ["Other.jar"])
        # Override the suggestion for UI.jar.
        result = self.install(entries, source=core["source"], runtime=core["runtime"],
                              disabled=["aoainfo-1.jar", "other.jar"])
        config = manager.settings(ws.Instance(result["key"]))
        self.assertEqual((config["runtime"], config["port"], config["eula"]), (FORGE, 25567, False))
        for path in ("mods/UI.jar", "mods/main.jar", "mods-disabled/Other.jar", "mods-disabled/AoAInfo-1.jar",
                     "config/新.cfg", "scripts/blocks.zs", "structures/active/test.rcst",
                     "resources/assets/lang.txt", "libraries/dep.jar", "minecraft_server.1.12.2.jar"):
            self.assertTrue((self.dest / path).is_file(), path)
        for path in ("config/old.cfg", "mods/old.jar", "world", "shaderpacks", "eula.txt", "unrelated.jar"):
            self.assertFalse((self.dest / path).exists(), path)
        self.assertTrue((template / "mods-disabled/UI.jar").is_file())

    def test_modern_core_and_mcbbs(self):
        arg = "win_args.txt" if os.name == "nt" else "unix_args.txt"
        path = "libraries/net/minecraftforge/forge/1.20.1-47.4.0/" + arg
        meta = {"addons": [{"id": "game", "version": "1.20.1"}, {"id": "forge", "version": "47.4.0"}]}
        entries = {path: b"arguments", "mcbbs.packmeta": json.dumps(meta), "overrides/mods/A.jar": JAR,
                   "overrides/defaultconfigs/t.toml": b"data", "run.bat": b"ignored"}
        core, = manager.preview_zip(io.BytesIO(zipped(entries)))["cores"]
        result = self.install(entries, **core)
        self.assertEqual(result["key"], "1.20.1/新服务器")
        self.assertEqual(manager.settings(ws.Instance(result["key"]))["runtime"], "@" + path)
        self.assertTrue((self.root / result["key"] / "defaultconfigs/t.toml").exists())
        self.assertFalse((self.root / result["key"] / "run.bat").exists())

    def test_conflicts_and_rollback(self):
        files = {"server.jar": JAR, "mods/Test.jar": JAR}
        for args in ({"trusted": False}, {"disabled": ["missing.jar"]}, {"runtime": "other.jar"}):
            with self.assertRaises(ValueError):
                self.install(files, **args)
        with self.assertRaises(ValueError):
            self.install({**files, "mods/broken.jar": b"broken"})
        self.assertFalse(self.dest.exists())
        self.assertFalse(list(self.dest.parent.glob(".creating-*")))
        self.install(files)
        with self.assertRaises(ValueError):
            self.install(files)
        self.assertEqual((self.dest / "mods/Test.jar").read_bytes(), JAR)

    def test_unsafe_or_incomplete(self):
        symlink = zipfile.ZipInfo("mods/bad.jar")
        symlink.external_attr = 0o120777 << 16
        for bad in ("../bad", "mods/../../bad", "/config/bad", "C:\\bad", "config/CON", symlink,
                    "mods/test.JAR"):
            with self.subTest(path=bad), self.assertRaises(ValueError):
                self.install({"mods/Test.jar": JAR, "server.jar": JAR, bad: b"bad"})
        with patch.object(packzip, "MAX_EXPANDED", 10), self.assertRaises(ValueError):
            self.install({"server.jar": JAR})
        with self.assertRaisesRegex(ValueError, "在线下载"):
            self.install({"manifest.json": json.dumps({**MANIFEST, "files": [{"projectID": 1}]})})
        with self.assertRaisesRegex(ValueError, "未找到"):
            self.install({"config/a": b"not a pack"})
        self.assertFalse(self.dest.exists())

    def test_loader_mismatch(self):
        wrong = "forge-1.12.2-14.23.5.2860.jar"
        ws.write(self.root / "1.12.2/other" / wrong, JAR)
        files = {"manifest.json": json.dumps(MANIFEST), "overrides/mods/main.jar": JAR}
        self.assertEqual(manager.preview_zip(io.BytesIO(zipped(files)))["cores"], [])
        with self.assertRaisesRegex(ValueError, "不匹配"):
            self.install(files, source="1.12.2/other", runtime=wrong)
        self.assertFalse(self.dest.exists())

    def test_http_upload_cancel_and_create(self):
        with server.Panel((server.HOST, 0), server.Handler) as panel:
            thread = threading.Thread(target=panel.serve_forever, args=(0.02,), daemon=True)
            thread.start()

            def request(action, payload, status=200):
                conn = http.client.HTTPConnection(*panel.server_address, timeout=5)
                mime = "application/octet-stream" if isinstance(payload, bytes) else "application/json"
                body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
                conn.request("POST", "/api/" + action, body, {"Host": f"{server.HOST}:{server.PORT}",
                             "Origin": server.ORIGIN, "X-MineDeck": server.TOKEN, "Content-Type": mime})
                response = conn.getresponse()
                result = json.loads(response.read())
                conn.close()
                self.assertEqual(response.status, status, result)
                return result

            try:
                request("preview-zip", b"broken", 400)
                raw = zipped({"server.jar": JAR, "mods/test.jar": JAR, "server.properties": b"old"})
                first = request("preview-zip", raw)
                self.assertFalse(self.dest.exists())
                request("discard-zip", {"ticket": first["ticket"]})
                self.assertIsNone(panel.pending)
                second = request("preview-zip", raw)
                request("create-zip", dict(self.data, ticket=first["ticket"]), 400)
                request("create-zip", dict(self.data, ticket=second["ticket"]))
                self.assertIsNone(panel.pending)
                self.assertEqual(ws.properties(self.dest / "server.properties"), {"server-port": "25567"})
            finally:
                panel.shutdown()
                thread.join()
