"""Offline ZIP modpack imports. Inspect the archive before publishing any files."""
import json
import os
import re
import shutil
import stat
import unicodedata
import zipfile

import workspace as ws
from workspace import require

MAX_ZIP = 4 * 1024**3
MAX_EXPANDED = 12 * 1024**3
PACK_DIRS = ("mods", "mods-disabled", "config", "defaultconfigs", "scripts", "kubejs",
             "resources", "structures", "crafttweaker", "global_packs", "openloader")
CORE_DIRS = ("libraries", "versions")
CLIENT_MOD = re.compile(r"^(?:【[^】]+】)?(?:optifine|aoainfo|smoothfont|inventoryhud|mousetweaks|"
                        r"bettertitlescreen|sodium|iris|modmenu|oculus|embeddium)(?:[-_. ]|$)", re.I)
FORGE_JAR = re.compile(r"forge-(\d+\.\d+(?:\.\d+)?)-([\d.]+)(?:-universal)?\.jar", re.I)
FORGE_ARGS = re.compile(r"libraries/net/minecraftforge/forge/([\d.]+)-([\d.]+)/(?:win|unix)_args.txt")
NEO_ARGS = re.compile(r"libraries/net/neoforged/neoforge/([^/]+)/(?:win|unix)_args.txt")


def index_zip(archive, *, strip_wrappers=True):
    files = {}
    seen = set()
    total = 0
    require(len(archive.infolist()) <= 80000, "ZIP 条目过多（最多 8 万个）。")
    for entry in archive.infolist():
        name = entry.orig_filename
        # Some Windows archivers write Chinese filenames without the UTF-8 flag.
        if not entry.flag_bits & 0x800 and not name.isascii():
            raw = name.encode("cp437")
            for encoding in ("utf-8", "gbk"):
                try:
                    name = raw.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue
        name = name.replace("\\", "/").removeprefix("./")
        if not name and entry.is_dir():
            continue
        require(not name.startswith("/") and "\0" not in name, "ZIP 包含非法路径。")
        parts = name.removesuffix("/").split("/")
        require(len(parts) <= 48 and len(name) <= 1024, "ZIP 路径过长。")
        for part in parts:
            ws.component(part)
        require(not stat.S_ISLNK(entry.external_attr >> 16) and not entry.flag_bits & 1,
                "不支持包含符号链接或加密文件的 ZIP。")
        if name.endswith("/") or "__MACOSX" in parts or parts[-1].startswith("._") or parts[-1] == ".DS_Store":
            continue
        total += entry.file_size
        require(total <= MAX_EXPANDED, "ZIP 解压后不能超过 12 GiB。")
        key = unicodedata.normalize("NFC", name).casefold()
        require(key not in seen, f"ZIP 中存在重复路径：{name}")
        seen.add(key)
        files[name] = entry
    require(files, "ZIP 为空。")
    # Strip enclosing directories, but never strip a game directory itself.
    while strip_wrappers and len({p.split("/")[0] for p in files}) == 1:
        first = next(iter(files))
        if "/" not in first or first.split("/")[0] in (*PACK_DIRS, *CORE_DIRS, "overrides"):
            break
        files = {p.split("/", 1)[1]: entry for p, entry in files.items()}
    return files


def read_manifest(archive, files):
    def read(name):
        if name not in files:
            return {}
        require(files[name].file_size <= 8 * 1024**2, "整合包清单过大。")
        value = json.loads(archive.read(files[name]).decode("utf-8-sig"))
        require(isinstance(value, dict), f"{name} 格式错误。")
        return value

    manifest, meta = read("manifest.json"), read("mcbbs.packmeta")
    game = manifest.get("minecraft", {})
    require(isinstance(game, dict), "清单中的 Minecraft 信息无效。")
    loaders, addons, entries = game.get("modLoaders", []), meta.get("addons", []), meta.get("files", [])
    for group in (loaders, addons, entries):
        require(isinstance(group, list) and all(isinstance(v, dict) for v in group), "整合包清单格式错误。")
    require("modrinth.index.json" not in files and not manifest.get("files")
            and not any(f.get("type") in ("curse", "curseforge", "remote") for f in entries),
            "该包需要在线下载模组。请先用启动器完成安装，再将含 mods、config 等目录的实例打成 ZIP。")
    primary = next((v for v in loaders if v.get("primary")), loaders[0] if loaders else {})
    addons = {a["id"]: a["version"] for a in addons}
    version = game.get("version") or addons.get("game", "")
    loader = primary.get("id") or next((k + "-" + addons[k] for k in ("forge", "neoforge", "fabric")
                                        if k in addons), "")
    title = manifest.get("name") or meta.get("name", "")
    require(all(isinstance(v, str) for v in (version, loader, title)), "整合包清单格式错误。")
    overrides = manifest.get("overrides", "overrides")
    require(isinstance(overrides, str), "整合包覆盖目录无效。")
    return title[:128], version, loader.lower(), overrides.rstrip("/") + "/"


def core_info(runtime):
    """Return only versions that can be inferred from a standard launcher name."""
    match = FORGE_JAR.fullmatch(runtime) or FORGE_ARGS.fullmatch(runtime.lstrip("@"))
    if match:
        return match[1], "forge-" + match[2]
    match = NEO_ARGS.fullmatch(runtime.lstrip("@"))
    if match:
        return "", "neoforge-" + match[1]
    if runtime.lower().startswith("fabric"):
        return "", "fabric"
    return "", ""


def bundled_runtime(files):
    args = "win_args.txt" if os.name == "nt" else "unix_args.txt"
    candidates = [p for p in files if FORGE_JAR.fullmatch(p) or p in (
        "server.jar", "fabric-server-launch.jar", "fabric-server-launcher.jar")]
    candidates += ["@" + p for p in files if p.endswith("/" + args)
                   and (FORGE_ARGS.fullmatch(p) or NEO_ARGS.fullmatch(p))]
    return min(candidates, key=lambda p: (not p.startswith("@"), not core_info(p)[1], p), default="")


def core_member(path, runtime):
    if path.split("/")[0] in CORE_DIRS:
        return True
    if path == runtime or re.fullmatch(r"minecraft_server\.[\d.]+\.jar", path):
        return True
    return runtime.lower().startswith("fabric") and path in ("server.jar", "fabric-server-launcher.properties")


def copy_core(source, runtime, dest):
    for entry in ws.entries(source):
        if entry.is_dir() and entry.name in CORE_DIRS:
            for file in ws.walk(entry):
                target = dest / file.relative_to(source)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(file, target)
        elif entry.is_file() and core_member(entry.name, runtime):
            shutil.copy2(entry, dest)


class Pack:
    def __init__(self, archive):
        files = index_zip(archive)
        self.title, self.version, self.loader, prefix = read_manifest(archive, files)
        wrapped = any(p.startswith(prefix) for p in files)
        content = {p[len(prefix):]: info for p, info in files.items() if p.startswith(prefix)} if wrapped else files
        self.files = files if wrapped and bundled_runtime(files) else content
        self.runtime = bundled_runtime(self.files)
        version, loader = core_info(self.runtime)
        self.version = self.version or version
        self.loader = self.loader or loader
        require(not self.version or ws.VERSION.fullmatch(self.version), "无法识别清单中的 Minecraft 版本。")
        self.content = {p: info for p, info in content.items()
                        if "/" in p and p.split("/")[0] in PACK_DIRS}
        self.mods = {}
        for path in self.content:
            folder, name = path.split("/", 1)
            if (folder not in ("mods", "mods-disabled") or "/" in name
                    or not name.lower().endswith((".jar", ".jar.disabled"))):
                continue
            jar = re.sub(r"\.disabled$", "", name, flags=re.I)
            require(jar.casefold() not in self.mods, f"模组重复：{jar}")
            self.mods[jar.casefold()] = (path, jar, folder == "mods-disabled" or name != jar)
        require(self.mods or self.runtime, "未找到 mods 下的模组或可用的服务端核心。请检查 ZIP 目录结构。")

    def compatible(self, version, runtime):
        game, loader = core_info(runtime)
        if not runtime or (self.version and version and self.version != version):
            return False
        if game and version and version != game:
            return False
        if self.loader:
            return self.loader == loader or (loader == "fabric" and self.loader.startswith("fabric-"))
        return not self.mods or not runtime.lower().startswith(("minecraft_server.", "paper-", "spigot-"))

    def preview(self, sources):
        cores = []
        if self.compatible(self.version, self.runtime):
            cores.append(dict(source="@zip", version=self.version, runtime=self.runtime, disabled=[]))
        for source, runtime in sources:
            if self.compatible(source.version, runtime):
                disabled = [m["name"].casefold().removesuffix(".disabled")
                            for m in source.mods() if not m["enabled"]]
                cores.append(dict(source=source.key, version=source.version, runtime=runtime,
                                  disabled=[key for key in disabled if key in self.mods]))
        mods = [dict(name=name, key=key, disabled=off, client=bool(CLIENT_MOD.match(name)))
                for key, (_, name, off) in sorted(self.mods.items())]
        return dict(title=self.title, version=self.version, loader=self.loader, cores=cores, mods=mods,
                    files=len(self.content), folders=sorted({p.split("/")[0] for p in self.content}))

    def install(self, archive, dest, version, runtime, disabled, source):
        require(self.compatible(version, runtime), "服务端与整合包的版本或加载器不匹配。")
        require(isinstance(disabled, list) and all(isinstance(k, str) and k in self.mods for k in disabled),
                "模组列表已变更，请重新选择 ZIP。")
        files = self.content.copy()
        if source:
            copy_core(source, runtime, dest)
        else:
            require(runtime == self.runtime, "压缩包中没有所选核心。")
            files.update((p, entry) for p, entry in self.files.items() if core_member(p, runtime))
        disabled = set(disabled)
        targets = {path: ("mods-disabled/" if key in disabled else "mods/") + name
                   for key, (path, name, _) in self.mods.items()}
        require(shutil.disk_usage(dest).free > sum(i.file_size for i in files.values()), "磁盘可用空间不足。")
        for path, entry in files.items():
            # Every path component was checked in index_zip. Only new regular files
            # are created in an empty, private staging directory.
            target = dest / targets.get(path, path)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(entry) as src, target.open("xb") as out:
                shutil.copyfileobj(src, out, 1024 * 1024)
            if path in targets or path == runtime:
                require(zipfile.is_zipfile(target), f"文件不是有效的 JAR：{target.name}")
            if path == runtime:
                with zipfile.ZipFile(target) as jar:
                    require("META-INF/MANIFEST.MF" in jar.namelist()
                            and jar.getinfo("META-INF/MANIFEST.MF").file_size <= ws.MAX_TEXT
                            and re.search(rb"(?im)^main-class:\s*\S+", jar.read("META-INF/MANIFEST.MF")),
                            f"不含可启动的 Main-Class：{target.name}")
        if FORGE_JAR.fullmatch(runtime) and version == "1.12.2":
            require((dest / "minecraft_server.1.12.2.jar").is_file() and (dest / "libraries").is_dir(),
                    "Forge 1.12.2 核心缺少原版服务端或 libraries，请选择已安装的服务器。")
        require(ws.runtimes(dest)[:1] == [runtime], "服务端核心不完整或入口不明确，请检查来源。")
