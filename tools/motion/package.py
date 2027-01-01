"""Bundle the committed C sources, current recordings and the corresponding reference JAR."""
import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
GITHUB = "https://github.com/StorageStreamCut/roguelite-minecraft/commit/"
MOTION = "docs/handoff/motion/"
ASSETS = "src/main/resources/assets/lastcitadel/"
STUDIES = ("priest-reading", "ranger-exchange", "mage-staff")
MOVIES = {hero + suffix + ".mp4" for hero in STUDIES for suffix in ("", "-slow")}
MOVIES.update(("warrior-classes.mp4", "warrior-sweep.mp4", "ranger-shot.mp4"))


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def content(revision):
    """Use blobs, including for binary files. Neither local CRLF settings nor untracked files apply."""
    listing = git("ls-tree", "-r", "-z", revision)
    paths = {}
    for entry in listing.split(b"\0"):
        if not entry:
            continue
        header, name = entry.split(b"\t", 1)
        mode, kind, oid = header.split()
        name = name.decode("utf-8")
        if name.startswith(MOTION) and name.endswith(".mp4") and name[len(MOTION):] not in MOVIES:
            continue
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError(f"Unexpected tree entry: {name}")
        paths[name] = (int(mode, 8), oid)
    missing = {MOTION + name for name in MOVIES} - paths.keys()
    if missing:
        raise ValueError(f"Missing recordings: {sorted(missing)}")
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as proc:
        for path, (mode, oid) in sorted(paths.items()):
            proc.stdin.write(oid + b"\n")
            proc.stdin.flush()
            key, kind, size = proc.stdout.readline().split()
            if key != oid or kind != b"blob":
                raise ValueError(f"Wrong object for {path}")
            data = proc.stdout.read(int(size))
            if len(data) != int(size) or proc.stdout.read(1) != b"\n":
                raise ValueError(f"Short read for {path}")
            if path.endswith(".bat"):  # Match the wrapper checkout rule from .gitattributes.
                data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            yield path, data, mode
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("git cat-file failed")


def table(rows):
    out = StringIO(newline="")
    csv.writer(out).writerows(rows)
    return out.getvalue().encode("utf-8-sig")


def start(revision, jar_hash):
    return f"""# LastCitadel · Передача C → A и B

**C-R05 · WAITING_FOR_APPROVAL** · Minecraft 1.21.1 · NeoForge 21.1.269 · Java 21

[Точный коммит {revision}]({GITHUB}{revision}) в ветке `feature/remaster-3d-props`.

1. Полностью распакуйте ZIP. Откройте [START.html](START.html) в браузере или отдельные [MP4](docs/handoff/motion/). Для обеих скоростей оставьте скорость плеера 1×. Времена планов приведены в [справочнике](art/motion/README.md).
2. Прочитайте [инструкцию для A и B](docs/handoff/c-to-ab-classes.md) перед переносом в свои ветки. Там перечислены исходники C-R01–C-R05, зависимости, команды сборки и границы интеграции.
3. [Таблица клипов](reference/clips.csv) содержит ключи загрузчика и локальное время в мс. [Таблица креплений](reference/anchors.csv) даёт иерархию и исходные локальные преобразования. Для положения в текущем кадре нужен `ClassFigure.toBone` после `pose`.
4. [Журнал C](docs/handoff/agent-c.md) фиксирует объём проверки. Решение владельца по C-R05 ещё не записано. Анимации воспроизведены в клиенте отдельно от боевой логики.

Для сборки из корня выполните `.\\gradlew.bat assemble` на Windows или `./gradlew assemble` на Linux и macOS. Требуется JDK 21. Сборка C в `reference/lastcitadel-0.1.0.jar` нужна для сверки. В ветках A/B используйте собственный итоговый JAR. Одновременно два варианта `lastcitadel` устанавливать нельзя.

SHA-256 контрольного JAR — `{jar_hash}`. В [SHA256SUMS](SHA256SUMS) перечислены контрольные суммы файлов. Из распакованного каталога на Linux можно выполнить `sha256sum -c SHA256SUMS`. Исторические дубли доступны по ссылкам в журнале. Архив собран из отслеживаемых файлов указанного коммита, без истории Git и локальных рабочих каталогов.
""".encode()


def package(output, revision, jar):
    date = int(git("show", "-s", "--format=%ct", revision))
    stamp = datetime.fromtimestamp(date, timezone.utc).timetuple()[:6]
    checksums = {}
    anchors = [["hero_id", "bone", "parent", "x", "y", "z", "rx_deg", "ry_deg", "rz_deg"]]
    clips = [["resource_id", "length_ms", "loop", "additive", "stride_blocks", "stance",
              "ready_ms", "contact_ms", "recover_ms"]]
    viewer = None
    with ZipFile(output, "x") as archive, ZipFile(BytesIO(jar)) as runtime:
        def add(path, data, mode=0o100644):
            entry = ZipInfo(path, stamp)
            entry.create_system = 3
            entry.external_attr = mode << 16
            archive.writestr(entry, data)
            checksums[path] = sha256(data).hexdigest()

        for path, data, mode in content(revision):
            if path == MOTION + "index.html":
                viewer = data.decode("utf-8").replace("<head>", '<head>\n<base href="docs/handoff/motion/">')
                begin = viewer.index('<a id="commit"')
                end = viewer.index("</a>", begin)
                viewer = viewer[:begin] + f'<a id="commit" href="{GITHUB}{revision}">{revision[:12]}' + viewer[end:]
            if path == "art/motion/clips.json":
                for hero, actions in json.loads(data).items():
                    for action, spec in actions.items():
                        clips.append([f"lastcitadel:classes/{hero}/{action}", round(1000 * spec["seconds"]),
                                      spec["loop"], spec["additive"], spec.get("strideBlocks"), spec.get("stance"),
                                      spec.get("readyMs"), spec.get("contactMs"), spec.get("recoverMs")])
            if path.startswith(ASSETS + "figures/motion/"):
                rig = json.loads(data)
                for bone, node in rig["nodes"].items():
                    anchors.append([rig["id"], bone, node["parent"], *node["offset"], *node["rotation"]])
            if path.startswith(ASSETS):
                asset = path[len(ASSETS):]
                if asset.startswith(("figures/motion/", "figures/classes/", "textures/entity/classes/",
                                     "textures/gui/classes/", "neoforge/animations/entity/classes/")):
                    shipped = runtime.read("assets/lastcitadel/" + asset)
                    if shipped != data and not (path.endswith(".json") and shipped.replace(b"\r\n", b"\n") == data):
                        raise ValueError(f"Reference JAR differs at {path}")
            add(path, data, mode)

        if not viewer or len(anchors) == 1 or len(clips) == 1:
            raise ValueError("Incomplete motion assets")
        add("reference/anchors.csv", table(anchors))
        add("reference/clips.csv", table(clips))
        add("reference/lastcitadel-0.1.0.jar", jar)
        add("START.md", start(revision, sha256(jar).hexdigest()))
        add("START.html", viewer.encode())
        sums = "".join(f"{digest}  {path}\n" for path, digest in sorted(checksums.items()))
        add("SHA256SUMS", sums.encode())

    with output.open("rb") as stream:
        digest = sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    print(f"{revision} · {len(checksums)} files · {len(anchors)-1} pivots · {len(clips)-1} clips")
    print(f"{digest.hexdigest()}  {output.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, default=ROOT / "build/libs/lastcitadel-0.1.0.jar")
    parser.add_argument("--output", type=Path, help="New ZIP path. Existing files are left untouched.")
    args = parser.parse_args()
    head = git("rev-parse", "HEAD").decode("ascii").strip()
    target = args.output or ROOT / "build" / f"LastCitadel-C-to-AB-{head[:12]}.zip"
    target.parent.mkdir(parents=True, exist_ok=True)
    package(target, head, args.jar.read_bytes())
