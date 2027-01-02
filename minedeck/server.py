"""MineDeck is intentionally loopback-only. Never expose the API on a LAN."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import secrets
import signal
import sys
import tempfile
import threading
import time
import urllib.parse
import webbrowser
import zipfile

import manager
from packzip import MAX_ZIP
from workspace import MAX_JAR, MAX_TEXT, require

HOST = "127.0.0.1"
PORT = 18765
ORIGIN = f"http://{HOST}:{PORT}"
TOKEN = secrets.token_urlsafe(32)
WEB = Path(__file__).parent / "web"
ASSETS = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
          "/style.css": ("style.css", "text/css"), "/scene.js": ("scene.js", "text/javascript")}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, status, content, mime="application/json"):
        if not isinstance(content, bytes):
            content = json.dumps(content).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; "
                         "object-src 'none'; base-uri 'none'; img-src 'self' data:")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.headers.get("Host") != f"{HOST}:{PORT}" or self.path not in ASSETS:
            return self.respond(404, {})
        name, mime = ASSETS[self.path]
        content = (WEB / name).read_bytes()
        if name == "index.html":
            content = content.replace(b"SESSION_TOKEN", TOKEN.encode())
        self.respond(200, content, mime)

    def do_POST(self):
        if (self.headers.get("Host") != f"{HOST}:{PORT}" or self.headers.get("Origin") != ORIGIN
                or self.headers.get("X-MineDeck") != TOKEN or not self.path.startswith("/api/")):
            return self.respond(403, {"error": "本地会话已失效，请刷新页面。"})
        action = self.path[5:]
        try:
            length = int(self.headers.get("Content-Length", "-1"))
            binary = self.headers.get("Content-Type") == "application/octet-stream"
            self.connection.settimeout(120)
            if action == "preview-zip":
                require(binary and 0 < length <= MAX_ZIP, "请选择 4 GiB 以内的整合包 ZIP。")
                result = self.server.preview(self.rfile, length)
                return self.respond(200, result)
            require(0 < length <= (MAX_JAR if binary else 4 * MAX_TEXT), "文件为空或超出大小限制。")
            raw = self.rfile.read(length)
            require(len(raw) == length, "上传中断。")
            if binary:
                require(action in ("upload", "create"), "不支持上传。")
                data = json.loads(urllib.parse.unquote(self.headers["X-Details"]))
            else:
                require(action != "upload", "请选择文件。")
                data = json.loads(raw)
            require(isinstance(data, dict), "请求格式错误。")
            with manager.LOCK:
                if action == "quit":
                    require(not any(j.active() for j in manager.JOBS.values()), "请先停止面板下所有服务器。")
                    self.server.closing = True
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
                    result = {}
                else:
                    require(not self.server.closing, "面板正在退出。")
                    if action in ("create-zip", "discard-zip"):
                        result = self.server.finish_preview(action, data)
                    else:
                        result = manager.dispatch(action, data, raw if binary else None)
        except zipfile.BadZipFile:
            return self.respond(400, {"error": "无效或损坏的 ZIP / JAR 文件。"})
        except Exception as exc:
            return self.respond(400, {"error": str(exc) or "操作失败，请检查文件和权限。"})
        self.respond(200, result)


class Panel(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"
    closing = False
    pending = None
    uploading = threading.Lock()

    def preview(self, reader, length):
        # Stream once to a temporary file, never buffer the whole pack in RAM.
        require(self.uploading.acquire(False), "另一个 ZIP 正在上传，请稍后再试。")
        try:
            stream = tempfile.TemporaryFile()
            try:
                while length:
                    chunk = reader.read(min(length, 1024 * 1024))
                    require(chunk, "ZIP 上传中断。")
                    stream.write(chunk)
                    length -= len(chunk)
                with manager.LOCK:
                    require(not self.closing, "面板正在退出。")
                    result = manager.dispatch("preview-zip", {}, stream)
                    self.clear_preview()
                    ticket = secrets.token_hex(16)
                    self.pending = (ticket, stream, time.monotonic() + 900)
                    return dict(result, ticket=ticket)
            except Exception:
                stream.close()
                raise
        finally:
            self.uploading.release()

    def finish_preview(self, action, data):
        if self.pending and time.monotonic() >= self.pending[2]:
            self.clear_preview()
        if not self.pending or data.get("ticket") != self.pending[0]:
            require(action == "discard-zip", "预览已过期或被替换，请重新选择 ZIP。")
            return {}
        result = {}
        if action == "create-zip":
            result = manager.dispatch(action, data, self.pending[1])
        self.clear_preview()
        return result

    def clear_preview(self):
        if self.pending:
            self.pending[1].close()
            self.pending = None

    def service_actions(self):
        pending = self.pending
        if pending and time.monotonic() >= pending[2]:
            with manager.LOCK:
                if self.pending is pending:
                    self.clear_preview()

    def server_close(self):
        with manager.LOCK:
            self.closing = True
            self.clear_preview()
        super().server_close()


def shutdown(*_):
    raise KeyboardInterrupt


def main():
    signal.signal(signal.SIGTERM, shutdown)
    try:
        panel = Panel((HOST, PORT), Handler)
    except OSError:
        sys.exit(f"端口 {PORT} 已被占用。如果面板已启动，请访问 {ORIGIN}")
    with panel:
        print(f"MineDeck  {ORIGIN}\n请保留此终端。关服后使用面板左下角的退出按钮。", flush=True)
        if "--no-browser" not in sys.argv:
            webbrowser.open(ORIGIN)
        try:
            panel.serve_forever()
        except KeyboardInterrupt:
            with manager.LOCK:
                panel.closing = True
                for job in manager.JOBS.values():
                    if job.active() and job.state != "stopping":
                        try:
                            job.send("stop")
                        except (OSError, ValueError):
                            pass
            for job in manager.JOBS.values():
                if job.active():
                    print("等待 Minecraft 保存世界并退出…", flush=True)
                    job.proc.wait()


if __name__ == "__main__":
    main()
