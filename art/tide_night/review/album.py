"""Package verified Minecraft captures for offline review. No visual effects or HUD overlays."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import subprocess as sp

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
RUN = PROJECT / "build/BR05"
DOC = PROJECT / "docs/handoff/b-r05"
SCENES = {
    "square": ("Центральная площадь", "Площадь", "От точки входа видны часы, обе стрелки и лестница. Луна видна слева от башни."),
    "alley": ("Улица у оружейной", "Улица", "Проследите путь от ближних плит к вывеске. Под навесом остаются видны стойки и бочки."),
    "street": ("Восточная улица", "Восток", "Под синими флагами виден проход. Сравните фонари над входом и рисунок плитки в тени."),
    "harbour": ("Гавань", "Гавань", "Белые огни причала отделяют край настила от воды. На фоне неба видны паруса и такелаж."),
    "tavern": ("Таверна снаружи", "Таверна", "Свет в окнах и огни у лестницы выделяют вход. Под карнизом сохраняется тень."),
    "hearth": ("Таверна изнутри", "Очаг", "Свечи, камин и стойка освещены по-разному. Все шесть NPC в зале. Между снимками они перемещаются."),
    "patrons": ("Стойка таверны", "Жители", "У стойки видны лица и вещи на столе. Камера неподвижна, жители могут менять позу и место."),
    "yard": ("Тренировочный двор", "Двор", "Сравните мишени у стены, стойки манекенов и маркер на земле."),
    "lights": ("Указатели под часами", "Указатели", "Слева указатель на оружейную, справа на портного. Фонари выделяют выходы по обе стороны лестницы."),
    "hall": ("Зал портала", "Зал", "Холодный свет идёт от Врат. Обратите внимание на кромки ступеней и тень между колоннами."),
    "gate": ("Врата прилива", "Врата", "Исходная модель QA-B02. Нити течения и частицы сняты в разных фазах. В разделе проверок есть повтор с этой же точки."),
    "moon": ("Небо над цитаделью", "Луна", "Взгляд из той же точки на площади выше и левее. Положение звёзд и луны закреплено на небесной сфере."),
}
PRESETS = {
    "dusk": "e-dusk01", "grey": "e-cloud01", "off": "night-off", "iris": "night-iris",
    "mid": "e-dim01", "mid-grey": "e-noon01", "stock": "night-stock",
    "bare": "control-bare", "packs": "control-packs", "loader": "control-iris", "noon": "control-grey",
    "a": "palettes", "b": "palettes", "c": "palettes",
}
OPTIONS = [
    ("До и после · Iris", "grey", "iris", "До · 12600 · Grey Noon", "После · 18000 · TideNight"),
    ("До и после · без шейдера", "dusk", "off", "До · 12600", "После · 18000"),
    ("Итог · без шейдера и с Iris", "off", "iris", "Без шейдера", "Iris · TideNight"),
]
PALETTES = [
    ("A и B · выбор света", "a", "b", "A · Глубокие тени", "B · Серебро"),
    ("C и B · выбор света", "c", "b", "C · Тёплый свет", "B · Серебро"),
    ("A и C · крайние варианты", "a", "c", "A · Глубокие тени", "C · Тёплый свет"),
]


def catalogue():
    coords = dict(line.split(maxsplit=1) for line in (HERE / "cameras.txt").read_text().splitlines()
                  if line and not line.startswith("#"))
    sources = {}

    def add(mode, name):
        camera = mode + "-" + name if mode in ("a", "b", "c") else name
        key = mode + "-" + name
        sources[key] = (PRESETS[mode], camera)
        return key

    def meta(id):
        x, y, z, yaw, pitch, fov = coords[id].split()
        return f"XYZ  {x}  {y}  {z}   ·   Поворот {yaw}°   ·   Наклон {pitch}°   ·   FOV {fov}°"

    def group(options, names):
        items = []
        for name in names:
            title, short, note = SCENES[name]
            if options is PALETTES:
                note = "Одна копия, 18000, без шейдера. В A тени глубже, в C блики шире и теплее. Выбран B."
            pairs = [[add(a, name), add(b, name), left, right] for _, a, b, left, right in options]
            items.append([title, short, meta(name), note, pairs])
        return {"modes": [o[0] for o in options], "items": items}

    scenes = group(OPTIONS, SCENES)
    tests = group(PALETTES, ("square", "alley", "street", "harbour", "tavern", "hearth", "yard", "hall"))
    checks = []

    def compare(title, short, a, b, left, right, note, name="square", other=None):
        pair = [add(a, name), add(b, other or name), left, right]
        camera = "square" if name in ("outside", "back") else name
        checks.append([title, short, meta(camera), note, [pair]])

    compare("Время без шейдера", "Часы", "dusk", "mid", "12600", "18000",
            "Профиль E и прежнее небо. В полночь темнеет небо. Вверху над башней виден край квадратной луны.")
    compare("Время с Grey Noon", "Часы · Iris", "grey", "mid-grey", "12600", "18000",
            "Исходный Grey Noon 0.2 на профиле E. В полночь хорошо заметны оранжевые засветки и светлые полосы на камне.")
    compare("Внешние ресурс-паки", "Ресурсы", "bare", "packs", "Только базовые ресурсы", "BR01 и BR02",
            "18000, без Iris. В обоих кадрах загружен мод B со встроенными ресурсами. Меняется только пара внешних паков.")
    compare("Загрузка Iris и Sodium", "Загрузчик", "packs", "loader", "Без Iris и Sodium", "Iris и Sodium · шейдер выкл.",
            "18000, BR01 и BR02. Включение клиентской пары без шейдера отделено от выбора шейдерпака.")
    compare("Включение Grey Noon", "Шейдер", "loader", "noon", "Шейдер выключен", "Grey Noon 0.2",
            "Одна конфигурация Iris и Sodium, 18000, старое небо. Пак меняет экспозицию и добавляет свой факельный свет.")
    compare("Шейдер и свет площади", "Площадь", "stock", "iris", "Исходный Grey Noon", "С маршрутом Tidewatch",
            "В обоих кадрах уже включены B и полночь. Сравните свет на плитах и цвет стен под фонарями.")
    compare("Врата с новым небом", "Сияние", "stock", "iris", "Исходный Grey Noon", "С маршрутом Tidewatch",
            "При неизменном времени и эффекте сравните свечение проёма, звёзд и частиц перед ним.", "gate")
    compare("Свет на причале", "Причал", "stock", "iris", "Исходный Grey Noon", "С маршрутом Tidewatch",
            "Оба кадра с новым небом и палитрой B в полночь. Для этого измерения убран второй оранжевый вклад от факелов.", "harbour")
    compare("Вид над крышами", "Крыши", "off", "iris", "Без шейдера", "Iris · TideNight",
            "Общий план над водой. Сверьте очертания башен и корабля с тёплыми окнами на левом берегу.", "roofs")
    for shot, title, short, note in [
        ("wharf", "Спуск к воде", "Спуск", "Светильники по краям обозначают спуск с камня на деревянный настил."),
        ("inn", "Вход в таверну", "Вход", "Виден порог под вывеской, различимы края ступеней."),
        ("taproom", "Посетители у очага", "Гости", "Сравните освещённую стойку, табуреты и фигуры в тени."),
        ("stairs", "Лестница к порталам", "Ступени", "Над первым пролётом видны указатели к казармам и реликвиям."),
    ]:
        compare(title, short, "off", "iris", "Без шейдера", "Iris · TideNight", note, shot)
    for mode, suffix in (("off", "без шейдера"), ("iris", "с Iris")):
        compare("Течение " + suffix, "Врата" + (" · Iris" if mode == "iris" else ""), mode, mode,
                "Первый кадр", "Следующий кадр",
                "Две съёмки с неподвижной камеры. Нити и искры смещаются, ступени и оправа остаются на месте.",
                "gate", "gate-later")
    compare("Серый полдень вне лобби", "Полдень", "stock", "iris", "Исходный пакет", "С маршрутом Tidewatch",
            "Обычное измерение тестовой копии. В обоих прогонах работает исходная программа Grey Noon. Облака двигаются.", "outside")
    compare("Внешний мир с разными профилями", "Снаружи", "off", "iris", "Без шейдера", "Iris · Grey Noon",
            "В обеих копиях камера вышла в minecraft:overworld. Здесь нет фиксированной полуночи и эффекта B.", "outside")
    compare("Возврат без шейдера", "Назад", "off", "off", "При входе", "После возврата",
            "После выхода в обычный мир восстановились луна, звёзды и та же таблица света. Шейдер выключен.", "square", "back")
    compare("Возврат с тем же профилем", "Назад · Iris", "iris", "iris", "При входе", "После возврата",
            "Одна сессия. Камера перешла в обычный мир и вернулась на площадь без ручного переключения шейдера.", "square", "back")
    return [scenes, tests, {"items": checks}], sources


def save(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def pack(doc, dest):
    page = (doc / "index.html").read_text(encoding="utf-8")
    page = page.replace('<script src="frames.js"></script>',
                        '<script>' + (doc / "frames.js").read_text(encoding="utf-8") + '</script>')
    frames = {p.stem: "data:image/webp;base64," + base64.b64encode(p.read_bytes()).decode("ascii")
              for p in sorted((doc / "frames").glob("*.webp"))}
    if set(frames) != set(catalogue()[1]):
        raise ValueError("Incomplete album")
    save(dest, page.replace("const embedded = {};", "const embedded = " + json.dumps(frames) + ";"))
    print(sha256(dest.read_bytes()).hexdigest(), dest)


def encode(doc):
    from PIL import Image
    from imageio_ffmpeg import get_ffmpeg_exe
    data, sources = catalogue()
    manifest = ["webp\tsession\tcamera\tsha256_source_png"]
    frames = doc / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    for name, (session, camera) in sorted(sources.items()):
        root = RUN / ("view-" + session)
        if not (root / "BR05.pass").read_text().startswith("BR05 PASS"):
            raise ValueError(session)
        raw = root / (camera + ".png")
        with Image.open(raw) as image:
            if image.size != (1600, 900):
                raise ValueError(raw)
            image.verify()
        dest = frames / (name + ".webp")
        sp.run([get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                "-i", str(raw), "-vf", "scale=1120:630:flags=lanczos", "-q:v", "88",
                "-c:v", "libwebp", "-pix_fmt", "yuv420p", "-compression_level", "5", str(dest)], check=True)
        with Image.open(dest) as image:
            image.load()
            if image.format != "WEBP" or image.size != (1120, 630):
                raise ValueError(dest)
        manifest.append("\t".join((dest.name, session, camera, sha256(raw.read_bytes()).hexdigest())))
    save(doc / "captures.tsv", "\n".join(manifest) + "\n")
    save(doc / "frames.js", "const album = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n")
    print("PASS", len(sources), "matched WebP frames from", len(set(PRESETS.values())), "sessions")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--encode", action="store_true", help="Requires the local Minecraft captures")
    cli.add_argument("--standalone", type=Path, help="Can be used with the checked-in WebP files alone")
    cli.add_argument("--doc", type=Path, default=DOC)
    args = cli.parse_args()
    if args.encode:
        encode(args.doc)
    if args.standalone:
        pack(args.doc, args.standalone)
    if not (args.encode or args.standalone):
        cli.error("Use --encode and/or --standalone")
