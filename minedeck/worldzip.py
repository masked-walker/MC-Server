"""Move Java Edition saves between stopped instances, without merging world files."""
from datetime import datetime
import gzip
from pathlib import Path
import shutil
import tempfile
import zipfile

import packzip
import workspace as ws
from workspace import require

COMMENT = b"MineDeck-world:"
DIMENSIONS = {"_nether": "DIM-1", "_the_end": "DIM1"}


def check_level(archive, entry):
    # Verify the gzip stream and the Java level's root compound before replacing a save.
    limit = 32 * 1024**2
    try:
        with archive.open(entry) as raw, gzip.GzipFile(fileobj=raw) as level:
            data = level.read(limit + 1)
    except (gzip.BadGzipFile, EOFError) as exc:
        raise ValueError("level.dat 已损坏或不是 Java 版存档。") from exc
    require(len(data) <= limit and data.startswith(b"\x0a") and data.endswith(b"\0")
            and b"\x0a\x00\x04Data" in data, "无法识别 Java 版 level.dat，或解压后超过 32 MiB。")


def inspect(archive, instance, plan):
    if archive.comment.startswith(COMMENT):
        version = archive.comment[len(COMMENT):].decode("ascii")
        require(version == instance.version, f"此存档来自 Minecraft {version}，请选择相同版本的服务器。")
    files = packzip.index_zip(archive, strip_wrappers=False)
    roots = {p[:-len("level.dat")] for p in files if p == "level.dat" or p.endswith("/level.dat")}
    require(roots, "未找到 level.dat，请选择 Java 版世界存档 ZIP。")
    # A regular save may be bare or wrapped in one or more folders. Only a Bukkit
    # set may have several independent roots. Never use uploaded names as destinations.
    base = min(roots, key=len)
    mapping = {base: plan["name"]}
    for suffix, dim in DIMENSIONS.items():
        sibling = base.rstrip("/") + suffix + "/"
        if base and any(p.startswith(sibling) for p in files):
            require(sibling in roots, f"分离维度 {sibling} 缺少 level.dat。")
            require(plan["bukkit"], "这是分离维度的 Bukkit 存档，目标服务器目录结构不匹配。")
            require(any(p.startswith(sibling + dim + "/") for p in files),
                    f"未找到分离维度的 {dim} 数据。")
            mapping[sibling] = plan["name"] + suffix
    require(roots == set(mapping), "ZIP 含有多个独立世界，请只打包一个世界。")
    for prefix in mapping:
        check_level(archive, files[prefix + "level.dat"])
    content = {}
    for path, entry in files.items():
        if path.split("/")[-1].casefold() == "session.lock":
            continue
        for prefix, name in mapping.items():
            if path.startswith(prefix):
                relative = path[len(prefix):]
                require(relative.casefold() not in ("server.properties", "eula.txt"),
                        "请只打包世界存档目录，不要打包服务端根目录。")
                content[name + "/" + relative] = entry
                break
    return content, dict(folders=list(mapping.values()), previous=plan["folders"],
                         files=len(content), size=sum(i.file_size for i in content.values()),
                         revision=plan["revision"])


def import_world(instance, stream, data, check_stopped):
    require(data.get("confirmed") is True, "请先确认要导入的存档和目标服务器。")
    plan = ws.world_plan(instance, allow_missing=True)
    require(data.get("revision") == plan["revision"], "存档或配置已变化，请重新选择 ZIP。")
    with tempfile.TemporaryDirectory(dir=instance.path, prefix=".importing-") as temp:
        staged = Path(temp)
        with zipfile.ZipFile(stream) as archive:
            content, preview = inspect(archive, instance, plan)
            require(shutil.disk_usage(staged).free > preview["size"], "磁盘可用空间不足。")
            for name, entry in content.items():
                target = staged / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(entry) as src, target.open("xb") as out:
                    shutil.copyfileobj(src, out, 1024 * 1024)
        check_stopped()
        require(plan == ws.world_plan(instance, allow_missing=True), "存档已变化，请重新选择 ZIP。")
        return dict(backup=ws.archive_world(instance, plan, staged), folders=preview["folders"])


def export_world(instance, stream):
    plan = ws.world_plan(instance)
    expanded = 0

    def add_tree(folder):
        nonlocal expanded
        for path in folder.iterdir():
            require(not ws.linked(path), f"存档包含链接，不能完整导出：{path.name}")
            if (path.name.casefold() == "session.lock" or path.name in (".DS_Store", "__MACOSX")
                    or path.name.startswith("._")):
                continue
            if path.is_dir():
                add_tree(path)
            else:
                require(path.is_file(), f"不支持的存档文件：{path.name}")
                expanded += path.stat().st_size
                require(expanded <= packzip.MAX_EXPANDED, "存档超过 12 GiB，请停服后手动复制存档目录。")
                archive.write(path, path.relative_to(instance.path).as_posix())
                require(stream.tell() <= packzip.MAX_ZIP, "导出 ZIP 超过 4 GiB，请停服后手动复制存档目录。")

    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED, compresslevel=1, strict_timestamps=False) as archive:
        archive.comment = COMMENT + instance.version.encode("ascii")
        for folder in plan["folders"]:
            add_tree(ws.child(instance.path, folder))
    size = stream.tell()
    require(size <= packzip.MAX_ZIP, "导出 ZIP 超过 4 GiB，请停服后手动复制存档目录。")
    require(plan == ws.world_plan(instance), "打包期间存档发生变化，请确认已停服并重新导出。")
    # Refuse to offer a ZIP that the importer couldn't read back.
    with zipfile.ZipFile(stream) as archive:
        inspect(archive, instance, plan)
    stream.seek(0)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return dict(filename=f"{instance.name[:40]}-{instance.version}-{stamp}.zip", size=size)
