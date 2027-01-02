"""World transfers use only temporary instances and a disposable loopback panel."""
import gzip
import http.client
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch
import urllib.parse
import zipfile

import manager
import server
import workspace as ws


LEVEL = gzip.compress(b"\x0a\x00\x00\x0a\x00\x04Data\x00\x00")


def zipped(entries):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        for name, value in entries.items():
            archive.writestr(name, value)
    stream.seek(0)
    return stream


class WorldTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for p in (patch.object(ws, "ROOT", self.root), patch.object(manager, "JOBS", {}),
                  patch.object(manager, "check_port")):
            p.start()
            self.addCleanup(p.stop)
        self.key = "1.12.2/测试服"
        self.base = self.root / self.key
        ws.write(self.base / "server.properties", b"level-name=custom\n")
        self.world = self.base / "custom"

    def call(self, action, stream, **options):
        return manager.dispatch(action, {"key": self.key, **options}, stream)

    def install(self, stream):
        preview = self.call("preview-world", stream)
        return self.call("import-world", stream, revision=preview["revision"], confirmed=True)

    def test_bare_world_and_wrapped_replacement(self):
        result = self.install(zipped({"level.dat": LEVEL, "region/old.mca": b"old", "session.lock": b"x"}))
        self.assertIsNone(result["backup"])
        self.assertFalse((self.world / "session.lock").exists())
        stream = zipped({"包/新世界/level.dat": LEVEL, "包/新世界/region/new.mca": b"new",
                         "包/新世界/playerdata/test.dat": b"player", "包/ops.json": b"not imported"})
        result = self.install(stream)
        self.assertEqual((self.world / "region/new.mca").read_bytes(), b"new")
        self.assertEqual((self.world / "playerdata/test.dat").read_bytes(), b"player")
        self.assertFalse((self.world / "region/old.mca").exists())
        self.assertFalse((self.base / "ops.json").exists())
        self.assertEqual((self.root / result["backup"] / "custom/region/old.mca").read_bytes(), b"old")

    def test_invalid_input_and_stale_preview(self):
        ws.write(self.world / "level.dat", LEVEL)
        for files in ({"README": b""}, {"level.dat": b"not NBT"},
                      {"one/level.dat": LEVEL, "two/level.dat": LEVEL},
                      {"level.dat": LEVEL, "../server.properties": b"bad"},
                      {"level.dat": LEVEL, "server.properties": b"bad"}):
            with self.subTest(files=files), self.assertRaises(ValueError):
                self.install(zipped(files))
        stream = zipped({"level.dat": LEVEL})
        revision = self.call("preview-world", stream)["revision"]
        with self.assertRaises(ValueError):
            self.call("import-world", stream, revision=revision)
        ws.write(self.world / "session.lock", b"changed")
        with self.assertRaisesRegex(ValueError, "已变化"):
            self.call("import-world", stream, revision=revision, confirmed=True)
        with patch.dict(manager.JOBS, {self.key: Mock()}):
            for action in ("export-world", "preview-world", "import-world"):
                with self.assertRaisesRegex(ValueError, "关服"):
                    self.call(action, stream)
        self.assertEqual((self.world / "level.dat").read_bytes(), LEVEL)
        self.assertFalse((self.root / ".minedeck").exists())

    def test_failed_extraction_or_publication_restores_world(self):
        ws.write(self.world / "level.dat", LEVEL)
        ws.write(self.world / "original", b"old")
        rename = Path.rename

        def fail_publication(source, target):
            if source.parent.name.startswith(".importing-"):
                raise PermissionError("busy")
            return rename(source, target)

        for failure in (patch("worldzip.shutil.copyfileobj", side_effect=OSError("full")),
                        patch.object(Path, "rename", fail_publication)):
            with failure, self.assertRaises(OSError):
                self.install(zipped({"level.dat": LEVEL, "new": b"new"}))
            self.assertEqual((self.world / "original").read_bytes(), b"old")
            self.assertFalse((self.world / "new").exists())
            self.assertFalse(list(self.base.glob(".importing-*")))

    def test_split_dimensions_and_version(self):
        ws.write(self.base / "bukkit.yml", b"")
        files = {"origin/level.dat": LEVEL, "origin_nether/level.dat": LEVEL,
                 "origin_nether/DIM-1/region/map": b"nether", "origin_the_end/level.dat": LEVEL,
                 "origin_the_end/DIM1/region/map": b"end"}
        self.install(zipped(files))
        stream = io.BytesIO()
        self.call("export-world", stream)
        other = "1.20.1/bukkit"
        ws.write(self.root / other / "server.properties", b"")
        with self.assertRaisesRegex(ValueError, "相同版本"):
            self.call("preview-world", stream, key=other)
        self.install(stream)
        self.assertEqual((self.base / "custom_nether/DIM-1/region/map").read_bytes(), b"nether")
        self.assertEqual((self.base / "custom_the_end/DIM1/region/map").read_bytes(), b"end")

    def test_http_download_and_import(self):
        ws.write(self.world / "level.dat", LEVEL)
        ws.write(self.world / "AoA_Abyss/region/map.mca", b"region")
        ws.write(self.world / "session.lock", b"lock")
        ws.write(self.base / "ops.json", b"private")
        other = "1.12.2/另一个服"
        ws.write(self.root / other / "server.properties", b"server-port=25567\n")
        with server.Panel((server.HOST, 0), server.Handler) as panel:
            thread = threading.Thread(target=panel.serve_forever, args=(0.02,), daemon=True)
            thread.start()

            def request(path, data=None, status=200):
                conn = http.client.HTTPConnection(*panel.server_address, timeout=5)
                headers = {"Host": f"{server.HOST}:{server.PORT}"}
                if data is None:
                    conn.request("GET", path, headers=headers)
                else:
                    headers.update({"Origin": server.ORIGIN, "X-MineDeck": server.TOKEN})
                    if isinstance(data, bytes):
                        headers["Content-Type"] = "application/octet-stream"
                        headers["X-Details"] = urllib.parse.quote(json.dumps(dict(key=other)))
                    else:
                        headers["Content-Type"] = "application/json"
                        data = json.dumps(data)
                    conn.request("POST", "/api/" + path, data, headers)
                response = conn.getresponse()
                body = response.read()
                conn.close()
                self.assertEqual(response.status, status, body[:300])
                return body if response.getheader("Content-Type") == "application/zip" else json.loads(body)

            try:
                export = request("export-world", {"key": self.key})
                raw = request(export["url"])
                self.assertEqual(len(raw), export["size"])
                request(export["url"], status=404)
                with zipfile.ZipFile(io.BytesIO(raw)) as z:
                    self.assertEqual(set(z.namelist()), {"custom/level.dat", "custom/AoA_Abyss/region/map.mca"})
                preview = request("preview-world", raw)
                args = dict(key=other, ticket=preview["ticket"], confirmed=True)
                request("create-zip", args, 400)
                request("import-world", dict(args, key=self.key), 400)
                self.assertFalse((self.root / other / "world").exists())
                request("import-world", args)
                request("import-world", args, 400)
                self.assertEqual((self.root / other / "world/AoA_Abyss/region/map.mca").read_bytes(), b"region")
                self.assertIsNone(panel.pending)
                self.assertIsNone(panel.download)
            finally:
                panel.shutdown()
                thread.join()
