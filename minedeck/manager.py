"""Minecraft process lifecycle. The panel owns only the JVMs it starts."""
from collections import deque
from functools import lru_cache
import io
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

import packzip
import workspace as ws
import worldzip
from workspace import Instance, child, component, require, write

LOCK = threading.RLock()
JOBS = {}
JAVA_VERSIONS = (8, 11, 16, 17, 21, 25)


def default_java(version):
    v = tuple(map(int, version.split(".")))
    if v >= (26, 0):
        return 25
    if v >= (1, 20, 5):
        return 21
    if v >= (1, 18):
        return 17
    return 16 if v >= (1, 17) else 8


@lru_cache(maxsize=32)
def java_major(exe):
    try:
        result = subprocess.run([str(exe), "-version"], capture_output=True, timeout=6)
        match = re.search(rb'version "(?:1\.)?(\d+)', result.stderr + result.stdout)
        return int(match[1]) if match else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def java_path(major, tool="java"):
    binary = tool + (".exe" if os.name == "nt" else "")
    folder = ws.ROOT / ("JAVA" + str(major))
    homes = [folder / "Windows"] if os.name == "nt" else [
        folder / "MAC" / "Contents/Home", folder / "MAC"]
    if sys.platform == "darwin":
        found = subprocess.run(["/usr/libexec/java_home", "-F", "-v", "1.8" if major == 8 else str(major)],
                               capture_output=True, text=True, timeout=5)
        if not found.returncode:
            homes.append(Path(found.stdout.strip()))
    for var in (f"JAVA{major}_HOME", "JAVA_HOME"):
        if os.getenv(var):
            homes.append(Path(os.environ[var]))
    system = shutil.which(binary)
    for home in homes:
        exe = home / "bin" / binary
        if exe.is_file() and (tool == "javap" or java_major(exe) == major):
            return exe
    if system and (tool == "javap" or java_major(system) == major):
        return Path(system)
    return None


def settings_path(instance):
    return child(ws.ROOT, ".minedeck/profiles/" + instance.key + ".json")


def settings(instance):
    config = settings_path(instance)
    options = json.loads(config.read_text("utf-8")) if config.exists() else {}
    entries = ws.runtimes(instance.path)
    runtime = options.get("runtime") or (entries[0] if entries else "")
    if runtime.startswith("@"):
        runtime = re.sub(r"(win|unix)_args.txt$", "win_args.txt" if os.name == "nt"
                         else "unix_args.txt", runtime)
    props = ws.properties(child(instance.path, "server.properties"))
    port = props.get("server-port", "25565").strip()
    return dict(runtime=runtime, entries=entries, java=options.get("java", default_java(instance.version)),
                minimum=options.get("minimum", 4), maximum=options.get("maximum", 8),
                port=int(port) if port.isdecimal() and len(port) <= 5 else 0,
                players=props.get("max-players", "20"),
                eula=ws.properties(child(instance.path, "eula.txt")).get("eula", "").strip() == "true")


def check_port(port):
    require(1 <= port <= 65535, "端口范围为 1–65535。")
    require(not any(j.port == port and j.active() for j in JOBS.values()), "面板中的其他实例正在使用该端口。")
    with socket.socket() as sock:
        try:
            sock.bind(("", port))
        except OSError:
            raise ValueError(f"端口 {port} 不可用，请检查是否已在其他窗口开服。")


def set_port(path, port):
    data = path.read_bytes() if path.exists() else b""
    line = f"server-port={port}".encode()
    data, count = re.subn(rb"(?m)^[ \t]*server-port[ \t]*[=:][^\r\n]*", line, data)
    if not count:
        data = data.rstrip(b"\r\n") + (b"\n" if data else b"") + line + b"\n"
    if path.exists():
        ws.backup(path)
    write(path, data)


def configure(instance, data):
    minimum, maximum = int(data["minimum"]), int(data["maximum"])
    major, port = int(data["java"]), int(data["port"])
    require(1 <= minimum <= maximum <= 256, "内存范围为 1–256 GiB，初始值不能大于上限。")
    require(major in JAVA_VERSIONS, "不支持该 Java 版本。")
    require(data["runtime"] in ws.runtimes(instance.path), "请选择服务端入口。")
    if not java_path(major):
        raise ValueError(f"未找到 Java {major}，请安装并设置 JAVA{major}_HOME 后重启面板。")
    check_port(port)
    props = child(instance.path, "server.properties")
    if ws.properties(props).get("server-port") != str(port):
        set_port(props, port)
    options = dict(minimum=minimum, maximum=maximum, java=major, runtime=data["runtime"])
    write(settings_path(instance), json.dumps(options).encode())


def check_jar(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(any(n.endswith(".class") for n in archive.namelist()), "JAR 中没有 Java 类。")


def preview_zip(stream):
    with zipfile.ZipFile(stream) as archive:
        pack = packzip.Pack(archive)
    sources = []
    for item in ws.discover():
        if item["pack"] or (pack.version and item["version"] != pack.version):
            continue
        source = Instance(item["key"])
        if status(source.key)["state"] not in ("stopped", "failed"):
            continue
        options = settings(source)
        if options["runtime"] in options["entries"]:
            sources.append((source, options["runtime"]))
    return pack.preview(sources)


def create(data, upload=None, pack_file=None):
    version, name, port = data["version"], component(data["name"].strip()), int(data["port"])
    require(ws.VERSION.fullmatch(version) and not name.startswith(".")
            and name.casefold() not in ("pkg", "mappings", "sourcecode", "java8", "tools"),
            "请使用数字版本号和独立的服务器名称。")
    check_port(port)
    key = version + "/" + name
    dest = child(ws.ROOT, key)
    require(not dest.exists(), "同名目录已存在。")
    source = None
    if pack_file is not None:
        require(data.get("trusted") is True, "请确认整合包来源可信。")
        if data["source"] != "@zip":
            source = Instance(data["source"])
            require(not source.pack and source.version == version, "请选择同版本服务端核心。")
            require_stopped(source)
            options = settings(source)
            require(data["runtime"] == options["runtime"] and data["runtime"] in options["entries"],
                    "服务端入口已变更，请重新选择 ZIP。")
    elif upload is not None:
        check_jar(upload)
    else:
        source = Instance(data["source"])
        require(not source.pack and source.version == version, "只能从同版本服务器创建副本。")
        require_stopped(source)
    dest.parent.mkdir(exist_ok=True)
    # Stage in the same filesystem. A failed copy never publishes a half-created instance.
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".creating-") as temp:
        staging = Path(temp) / "instance"
        staging.mkdir()
        if pack_file is not None:
            with zipfile.ZipFile(pack_file) as archive:
                pack = packzip.Pack(archive)
                pack.install(archive, staging, version, data["runtime"], data["disabled"],
                             source.path if source else None)
        elif source:
            for entry in ws.entries(source.path):
                if entry.is_file() and entry.suffix == ".jar" and "installer" not in entry.name:
                    shutil.copy2(entry, staging)
                elif entry.name in ("libraries", "mods", "mods-disabled", "config", "defaultconfigs",
                                    "scripts", "kubejs", "resources", "structures", "versions"):
                    for item in ws.walk(entry):
                        copy = staging / item.relative_to(source.path)
                        copy.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(item, copy)
        else:
            write(staging / "server.jar", upload)
        set_port(staging / "server.properties", port)
        require(ws.runtimes(staging), "未找到可用的服务端入口。")
        require(not dest.exists() and not ws.linked(dest), "同名目录已存在。")
        staging.rename(dest)
    return {"key": key}


class Job:
    def __init__(self, instance, config, exe):
        self.port = config["port"]
        self.started = time.time()
        self.lines = deque(maxlen=800)
        self.state = "starting"
        cmd = [str(exe), f"-Xms{config['minimum']}G", f"-Xmx{config['maximum']}G",
               "-Dfile.encoding=UTF-8", "-Dterminal.jline=false", "-Dterminal.ansi=false"]
        runtime = config["runtime"]
        if runtime.startswith("@"):
            cmd.append(runtime)
        else:
            cmd.extend(["-jar", runtime])
        self.proc = subprocess.Popen(cmd + ["nogui"], cwd=instance.path, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     encoding="utf-8", errors="replace")
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        with self.proc.stdout as stream:
            for line in stream:
                self.lines.append(line.rstrip()[:8192])
                if "Done (" in line and self.state == "starting":
                    self.state = "running"
        code = self.proc.wait()
        self.proc.stdin.close()
        self.lines.append(f"[MineDeck] JVM 已退出，退出码 {code}")
        self.state = "stopped" if not code and self.state != "starting" else "failed"

    def active(self):
        return self.proc.poll() is None

    def send(self, command):
        require(self.active() and self.state != "stopping", "当前进程不可用。")
        require(command and len(command) <= 1024 and not re.search(r"[\r\n\x00]", command),
                "请输入单行控制台命令。")
        self.proc.stdin.write(command + "\n")
        self.proc.stdin.flush()
        if command.lower() == "stop" and self.active():
            self.state = "stopping"


def require_stopped(instance):
    job = JOBS.get(instance.key)
    require(not job or not job.active(), "该服务器正在运行，请先关服。")


def prepare_start(instance, config, agreed):
    require(config["runtime"] in config["entries"], "找不到服务端入口，请检查启动设置。")
    check_port(config["port"])
    major = config["java"]
    exe = java_path(major)
    require(exe, f"没有找到 Java {major}，请安装并设置 JAVA{major}_HOME。")
    if not config["eula"]:
        require(agreed is True, "需先阅读并接受 Minecraft EULA。")
        write(child(instance.path, "eula.txt"), b"eula=true\n")
    return exe


def reset_world(instance, data):
    require(data.get("confirmed") is True, "请先确认清档范围并确认已停服。")
    plan = ws.world_plan(instance)
    require(data.get("revision") == plan["revision"], "存档或配置已变化，请重新确认清档。")
    config = settings(instance)
    launch = data.get("launch") is True
    if launch:
        exe = prepare_start(instance, config, False)
    else:
        check_port(config["port"])
    backup = ws.archive_world(instance, plan)
    result = dict(backup=backup, launched=False)
    if launch:
        try:
            JOBS[instance.key] = Job(instance, config, exe)
            result["launched"] = True
        except (OSError, ValueError) as exc:
            # The archive already succeeded; don't invite a second reset on a launch error.
            result["launchError"] = str(exc)
    return result


def status(key):
    job = JOBS.get(key)
    return dict(state=job.state if job else "stopped",
                uptime=int(time.time() - job.started) if job and job.active() else 0)


def dispatch(action, data, upload=None):
    if action == "list":
        return dict(items=ws.discover(), versions=JAVA_VERSIONS)
    if action == "create":
        return create(data, upload)
    if action == "preview-zip":
        return preview_zip(upload)
    if action == "create-zip":
        require(upload is not None, "请先选择整合包 ZIP。")
        return create(data, pack_file=upload)
    instance = Instance(data["key"])
    key = instance.key
    job = JOBS.get(key)
    group, relative = data.get("group"), data.get("path")
    if action == "detail":
        return dict(**instance.summary(), **status(key), mods=instance.mods(),
                    config=None if instance.pack else settings(instance))
    if action == "files":
        return dict(files=list(instance.files(group)))
    if action == "read":
        return instance.text(group, relative)
    if action == "jar":
        path = instance.file(group, relative)
        require(path.name.lower().endswith((".jar", ".jar.disabled")), "请选择 JAR。")
        return ws.jar_content(path, data.get("member"), java_path(default_java(instance.version), "javap"),
                              instance.version)
    if action == "logs" and not instance.pack:
        if relative:
            text = ws.tail(instance.file("logs", relative))
        elif job:
            text = "\n".join(job.lines.copy())[-262144:]
        else:
            text = ws.tail(child(instance.path, "logs/latest.log"))
        return dict(text=text, **status(key))
    if action == "command":
        require(job, "没有由面板启动的服务器。")
        job.send(data["command"].strip())
        return status(key)
    require_stopped(instance)
    if action == "create-file":
        return instance.create_file(group, relative)
    if action == "save":
        return instance.text(group, relative, data)
    if action == "upload":
        check_jar(upload)
        return instance.upload(data["name"], upload, data.get("replace"))
    if action in ("enable", "disable", "delete"):
        return instance.change_mod(relative, action)
    require(not instance.pack, "客户端整合包不能作为服务端启动。")
    if action == "configure":
        configure(instance, data)
    elif action == "preview-reset":
        return dict(**ws.world_plan(instance), eula=settings(instance)["eula"])
    elif action == "reset-world":
        return reset_world(instance, data)
    elif action in ("export-world", "preview-world", "import-world"):
        require(upload is not None, "需要存档 ZIP。")
        port = settings(instance)["port"]
        check_port(port)
        if action == "export-world":
            return worldzip.export_world(instance, upload)
        if action == "preview-world":
            plan = ws.world_plan(instance, allow_missing=True)
            with zipfile.ZipFile(upload) as archive:
                return worldzip.inspect(archive, instance, plan)[1]
        return worldzip.import_world(instance, upload, data, lambda: check_port(port))
    elif action == "start":
        config = settings(instance)
        exe = prepare_start(instance, config, data.get("agreed"))
        JOBS[key] = Job(instance, config, exe)
    else:
        raise ValueError("未知操作。")
    return status(key)
