"""Directory conventions and file operations for the local Minecraft workspace."""
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import uuid
import zipfile
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
VERSION = re.compile(r"\d+\.\d+(?:\.\d+)?")
TEXT = {".cfg", ".conf", ".ini", ".properties", ".json", ".jsonc", ".txt",
        ".toml", ".yaml", ".yml", ".xml", ".snbt", ".tml", ".csv", ".lang",
        ".zs", ".js", ".java", ".kt", ".groovy", ".lua", ".md", ".patch",
        ".mcmeta", ".mcfunction", ".mf", ".info", ".accesswidener", ".gradle"}
MAX_TEXT = 2 * 1024 * 1024
MAX_JAR = 512 * 1024 * 1024
CODE_DIRS = ("scripts", "kubejs", "resources", "structures", "resourcepacks", "shaderpacks")
CODE_TEXT = TEXT | {".glsl", ".vsh", ".fsh"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def component(name):
    require(isinstance(name, str) and name and name[-1] not in ". "
            and name not in (".", "..") and not re.search(r'[<>:"/\\|?*\x00-\x1f]', name)
            and not re.match(r"(?i)^(con|prn|aux|nul|com\d|lpt\d)(\.|$)", name),
            "文件名无效，请勿使用路径分隔符、特殊字符或保留名称。")
    return name


def linked(path):
    try:
        attrs = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(attrs.st_mode) or bool(
        getattr(attrs, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def child(base, relative):
    """Restrict paths even when an existing parent is a junction or symlink."""
    for part in relative.split("/"):
        base = base / component(part)
        require(not linked(base), "不支持符号链接或目录联接。")
    return base


def entries(folder):
    if not folder.is_dir() or linked(folder):
        return []
    return sorted((p for p in folder.iterdir() if not linked(p) and not p.name.startswith(".")),
                  key=lambda p: p.name.casefold())


def walk(folder):
    for path in entries(folder):
        if path.is_dir():
            yield from walk(path)
        elif path.is_file():
            yield path


def properties(path):
    if not path.is_file():
        return {}
    return parse_properties(path.read_text("utf-8-sig", errors="replace"))


def parse_properties(text):
    return dict(re.findall(r"(?m)^[ \t]*([\w.-]+)[ \t]*[=:][ \t]*(.*)$",
                           text))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(".tmp-" + uuid.uuid4().hex)
    try:
        with tmp.open("xb") as temp:
            temp.write(data)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def backup(path):
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]
    dest = child(ROOT, ".minedeck/backups/" + stamp) / path.relative_to(ROOT)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dest)
    return dest.relative_to(ROOT).as_posix()


def world_plan(instance, allow_missing=False):
    """Derive the targets from the server, never from a submitted directory list."""
    require(not instance.pack, "客户端整合包不支持管理服务器存档。")
    props = child(instance.path, "server.properties")
    raw = props.read_bytes() if props.is_file() else b""
    text = raw.decode("utf-8-sig")
    values = parse_properties(text)
    name = values.get("level-name", "world").rstrip("\r")
    require("level-name" in values or not re.search(r"(?m)^\s*level-name\b", text),
            "无法识别 level-name，请检查 server.properties。")
    # Java Properties.store escapes non-ASCII characters in older Minecraft versions.
    name = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m[1], 16)), name)
    component(name)
    reserved = {"mods", "mods-disabled", "config", "defaultconfigs", "libraries", "versions",
                "plugins", "logs", "backups", "crash-reports", "cache", *CODE_DIRS}
    require(not name.startswith(".") and name.casefold() not in reserved,
            "存档目录与受保护的服务器目录冲突。")
    folders = [] if allow_missing and not child(instance.path, name).exists() else [name]
    bukkit = child(instance.path, "bukkit.yml").is_file()
    # Bukkit-style servers store these dimensions alongside the main world.
    for suffix, dimension in (("_nether", "DIM-1"), ("_the_end", "DIM1")):
        sibling = child(instance.path, name + suffix)
        if sibling.exists():
            require(folders and bukkit and child(sibling, dimension).is_dir(),
                    f"无法确认 {sibling.name} 是否为独立维度，已取消操作。")
            folders.append(sibling.name)

    revision = hashlib.sha256(raw)
    revision.update(repr((instance.key, name, bukkit)).encode())
    for folder in folders:
        path = child(instance.path, folder)
        level = child(path, "level.dat")
        require(path.is_dir() and level.is_file(), f"未找到 {folder}/level.dat，请确认该服已生成世界。")
        for item in (path, level, child(path, "session.lock")):
            if item.exists():
                info = item.stat()
                revision.update(repr((str(item), info.st_ino, info.st_mtime_ns, info.st_size)).encode())
    return dict(name=name, bukkit=bukkit, folders=folders, revision=revision.hexdigest(),
                fixedSeed=bool(values.get("level-seed", "").strip()))


def archive_world(instance, plan, staged=None):
    # Rename on the same volume: large saves need no second copy. Never recursively delete.
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]
    dest = child(ROOT, f".minedeck/world-backups/{stamp}/{instance.key}")
    if plan["folders"]:
        dest.mkdir(parents=True)
    moved = []

    def move(source, target):
        require(not target.exists() and not linked(target), f"目录已存在，请检查：{target.name}")
        source.rename(target)
        moved.append((source, target))

    try:
        for folder in plan["folders"]:
            move(child(instance.path, folder), dest / folder)
        if staged:
            for source in sorted(staged.iterdir()):
                move(source, child(instance.path, source.name))
    except (OSError, ValueError):
        # Undo publication before moving the original folders back.
        for source, target in reversed(moved):
            if source.exists() or linked(source):
                raise ValueError(f"存档目录已被重新创建，请停服并检查备份：{dest}")
            target.rename(source)
        raise
    return dest.relative_to(ROOT).as_posix() if plan["folders"] else None


def runtimes(folder):
    jars = [p.name for p in entries(folder) if p.is_file() and p.suffix.lower() == ".jar"
            and not re.search(r"-(installer|sources|javadoc|client)\b", p.name, re.I)]
    jars.sort(key=lambda s: (not s.lower().startswith(("forge-", "fabric", "neoforge", "paper")),
                             s.startswith("minecraft_server")))
    argfile = "win_args.txt" if os.name == "nt" else "unix_args.txt"
    args = []
    for loader in ("net/minecraftforge/forge", "net/neoforged/neoforge"):
        for build in entries(child(folder, "libraries/" + loader)):
            if build.is_dir() and child(build, argfile).is_file():
                args.append("@" + (build / argfile).relative_to(folder).as_posix())
    return args + jars


class Instance:
    def __init__(self, key):
        parts = key.split("/")
        require(len(parts) in (2, 3) and VERSION.fullmatch(parts[0])
                and (parts[1] == "pkg") == (len(parts) == 3), "无效实例。")
        self.key, self.version, self.name = key, parts[0], parts[-1]
        self.pack = len(parts) == 3
        self.path = child(ROOT, key)
        require(self.path.is_dir() and not self.name.startswith(".")
                and self.name in os.listdir(self.path.parent), "实例不存在，请刷新列表。")
        self.base = self.path
        self.manifest = {}
        if self.pack:
            manifest = child(self.path, "manifest.json")
            if manifest.is_file():
                try:
                    value = json.loads(manifest.read_text("utf-8-sig"))
                    if isinstance(value, dict):
                        self.manifest = value
                except ValueError:
                    pass
            overrides = child(self.path, "overrides")
            if overrides.is_dir():
                self.base = overrides
        else:
            require(self.name not in ("mappings", "sourceCode", "JAVA8", "tools")
                    and (runtimes(self.path) or child(self.path, "server.properties").is_file()),
                    "目录中没有服务端入口或 server.properties。")

    def summary(self):
        return dict(key=self.key, version=self.version, name=self.name, pack=self.pack,
                    label=self.manifest.get("name") or self.name,
                    release=self.manifest.get("version", ""))

    def mods(self):
        items = []
        for sub in ("mods", "mods-disabled"):
            for path in entries(child(self.base, sub)):
                if path.is_file() and path.name.lower().endswith((".jar", ".jar.disabled")):
                    items.append(dict(name=path.name, path=sub + "/" + path.name,
                                      enabled=sub == "mods" and path.suffix.lower() == ".jar",
                                      size=path.stat().st_size))
        return items

    def mod(self, relative):
        require(relative in {m["path"] for m in self.mods()}, "模组已移动或不存在。")
        return child(self.base, relative)

    def change_mod(self, relative, action):
        path = self.mod(relative)
        if action == "delete":
            saved = backup(path)
            path.unlink()
            return {"backup": saved}
        name = re.sub(r"\.disabled$", "", path.name, flags=re.I)
        target = child(self.base, ("mods/" if action == "enable" else "mods-disabled/") + name)
        require(not target.exists(), "目标目录已有同名文件。")
        target.parent.mkdir(exist_ok=True)
        path.rename(target)
        return {}

    def upload(self, name, data, replace):
        require(component(name).lower().endswith(".jar") and not name.startswith("."), "请选择 JAR 文件。")
        old = self.mod(replace) if replace else None
        enabled = not old or (old.parent.name == "mods" and old.suffix.lower() == ".jar")
        dest = child(self.base, ("mods/" if enabled else "mods-disabled/") + name)
        require(not dest.exists() or (old and old.name == name and dest == old),
                "文件已存在，请选择该模组的「替换」。")
        saved = backup(old) if old else None
        write(dest, data)
        if old and old != dest:
            old.unlink()
        return {"backup": saved}

    def files(self, group):
        result = {}

        def add(folder, prefix, allowed):
            for path in walk(folder):
                if path.suffix.lower() in allowed:
                    result[prefix + "/" + path.relative_to(folder).as_posix()] = path

        if group == "config":
            names = ("manifest.json",) if self.pack else (
                "server.properties", "whitelist.json", "ops.json", "banned-players.json",
                "banned-ips.json", "user_jvm_args.txt")
            for name in names:
                path = child(self.path, name)
                if path.is_file():
                    result[name] = path
            add(child(self.base, "config"), "config", TEXT)
            for path in entries(self.base):
                if path.is_file() and path.suffix.lower() in {".yml", ".yaml", ".toml"}:
                    result[path.name] = path
        elif group == "code":
            for folder in CODE_DIRS:
                add(child(self.base, folder), folder, CODE_TEXT)
            add(child(ROOT, self.version + "/sourceCode"), "sourceCode", TEXT | {".jar"})
        elif group == "logs" and not self.pack:
            for sub in ("logs", "crash-reports"):
                add(child(self.path, sub), sub, {".log", ".txt", ".gz"})
        else:
            raise ValueError("未知文件分类。")
        return result

    def file(self, group, relative):
        if group == "mods":
            return self.mod(relative)
        path = self.files(group).get(relative)
        require(path, "文件不存在，请刷新。")
        return path

    def create_file(self, group, relative):
        parts = relative.split("/")
        allowed = {"config": ("config",), "code": CODE_DIRS}
        require(len(parts) > 1 and parts[0] in allowed.get(group, ())
                and not any(part.startswith(".") for part in parts), "请在配置或脚本目录内创建文件。")
        path = child(self.base, relative)
        suffix = path.suffix.lower()
        require(suffix in (TEXT if group == "config" else CODE_TEXT), "不支持该文件类型。")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            if suffix == ".json":
                stream.write(b"{}\n")
        return {}

    def text(self, group, relative, update=None):
        path = self.file(group, relative)
        require(group in ("config", "code") and path.suffix != ".jar"
                and path.stat().st_size <= MAX_TEXT, "只支持 2 MiB 以内的文本文件。")
        raw = path.read_bytes()
        content = raw.decode("utf-8-sig")
        editable = not relative.startswith("sourceCode/") and relative not in ("manifest.json", "user_jvm_args.txt")
        removable = editable and "/" in relative
        revision = hashlib.sha256(raw).hexdigest()
        if update is None:
            return dict(text=content, editable=editable, removable=removable, revision=revision)
        require(editable and revision == update.get("revision"), "文件只读或已变更，请重新打开。")
        if update.get("remove"):
            require(removable, "不可删除根目录配置。")
            saved = backup(path)
            path.unlink()
            return {"backup": saved}
        new = update["text"].replace("\r\n", "\n")
        if relative == "server.properties":
            port = parse_properties(new).get("server-port", "25565").strip()
            require(port.isdecimal() and 1 <= int(port) <= 65535, "server-port 必须是 1–65535 的整数。")
        if path.suffix.lower() == ".json":
            json.loads(new)
        if "\r\n" in content:
            new = new.replace("\n", "\r\n")
        encoded = new.encode("utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8")
        require(len(encoded) <= MAX_TEXT, "文件过大。")
        saved = backup(path)
        write(path, encoded)
        return dict(backup=saved, revision=hashlib.sha256(encoded).hexdigest())


def discover():
    versions = [p for p in entries(ROOT) if VERSION.fullmatch(p.name) and p.is_dir()]
    versions.sort(key=lambda p: tuple(map(int, p.name.split("."))), reverse=True)
    result = []
    for version in versions:
        for folder in entries(version) + entries(child(version, "pkg")):
            if not folder.is_dir() or folder.name == "pkg":
                continue
            try:
                result.append(Instance(folder.relative_to(ROOT).as_posix()).summary())
            except (ValueError, OSError):
                continue
    return result


def member_names(version, text):
    # Display hints only: don't change class bytes or replace strings in the JAR.
    symbols = set(re.findall(r"\b(?:field|func)_\d+_\w*\b", text))
    names = {}
    if symbols and version == "1.12.2":
        for table in ("methods.csv", "fields.csv"):
            path = child(ROOT, f"{version}/mappings/stable_39/{table}")
            if path.is_file():
                with path.open(encoding="utf-8-sig", newline="") as stream:
                    for row in csv.DictReader(stream):
                        if row["searge"] in symbols:
                            names[row["searge"]] = row["name"]
    return names


def jar_content(path, member, javap, version):
    with zipfile.ZipFile(path) as archive:
        if not member:
            return dict(files=sorted(n for n in archive.namelist()
                                     if Path(n).suffix.lower() in TEXT | {".class"}),
                        javap=bool(javap))
        entry = archive.getinfo(member)
        require(entry.file_size <= MAX_TEXT, "条目超过 2 MiB。")
        if member.endswith(".class"):
            require(javap, "请安装带 javap 的 JDK 来查看字节码。")
            # Use an isolated file so class paths in the mod manifest are not followed.
            with tempfile.TemporaryDirectory() as temp:
                target = Path(temp) / "View.class"
                target.write_bytes(archive.read(entry))
                proc = subprocess.run([str(javap), "-J-Dfile.encoding=UTF-8", "-c", "-p", str(target)],
                                      capture_output=True, timeout=20, cwd=temp)
                require(proc.returncode == 0, "javap 无法读取该类，请检查 JDK 版本。")
                text = proc.stdout.decode("utf-8", "replace")
                return dict(text=text, names=member_names(version, text))
        require(Path(member).suffix.lower() in TEXT, "该文件不是可读文本。")
        return dict(text=archive.read(entry).decode("utf-8-sig", "replace"))


def tail(path):
    if not path or not path.is_file():
        return ""
    if path.suffix == ".gz":
        with gzip.open(path, "rb") as stream:
            data = stream.read(16 * 1024 * 1024 + 1)
            require(len(data) <= 16 * 1024 * 1024, "日志解压后超过 16 MiB，请在本机查看。")
    else:
        with path.open("rb") as stream:
            stream.seek(max(0, path.stat().st_size - 256 * 1024))
            data = stream.read(256 * 1024)
    return "\n".join(data.decode("utf-8", "replace").splitlines()[-800:])
