"""Add an Iris dimension route to a separate, byte-checked derivative of the approved Grey Noon archive."""
from hashlib import sha256
from pathlib import Path
import argparse
import re
import zipfile

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "knell/noon/shaderpacks/LastCitadel-GreyNoon-0.2.zip"
APPROVED = "a86aeb867bf7150391d493ca33ff0864dcb905b2148a7aa6b4d59b970139440d"
ROUTES = "shaders/dimension.properties"
FOLDER = "shaders/tidewatch/"
NOTE = "// LastCitadel B - Tidewatch, 2027-01-02. Based on Grey Noon 0.2. LGPL-3.0-or-later.\n"
NAME = "LastCitadel-GreyNoon-0.2-TideNight-1.0.zip"


def check(ok, error):
    if not ok:
        raise ValueError(error)


def change(source, before, after):
    check(source.count(before) == 1, f"Expected exactly one occurrence of {before}")
    return source.replace(before, after)


def build(out):
    check(sha256(BASE.read_bytes()).hexdigest() == APPROVED, "Unknown Grey Noon version")
    with zipfile.ZipFile(BASE) as z:
        old = {n: z.read(n) for n in z.namelist()}
    additions = {}
    new = dict(old)
    new[ROUTES] += b"\n# LastCitadel B, 2027-01-02\ndimension.tidewatch = lastcitadel:tidewatch\n"
    parts = ("solid_blocks_vertex", "water_blocks_vertex", "composite_vertex", "skytextured_fragment")
    for filename in parts:
        text = old["shaders/common/" + filename + ".glsl"].decode("utf-8")
        if filename == "skytextured_fragment":
            text = change(text, "blockColor.rgb *= sky_luma_correction;",
                          "blockColor.rgb *= sky_luma_correction * (1.0 + 0.40 * smoothstep(0.12, 0.68, blockColor.g));")
        elif filename == "composite_vertex":
            text = change(text, "exposure = (exp(-exposure) * 3.03) + 0.6;",
                           "exposure = 1.03 + exp(-exposure) * 0.13;")
            text = change(text, "dayBlend(LIGHT_SUNSET_COLOR, LIGHT_DAY_COLOR, LIGHT_NIGHT_COLOR) * 1.2 * vol_attenuation",
                          "vec3(0.026, 0.029, 0.030) * vol_attenuation")
        else:
            text = change(text, '#include "/src/light_vertex.glsl"',
                          '#include "/src/light_vertex.glsl"\n    #include "/tidewatch/lanterns.glsl"')
            text = change(text, '#include "/src/fog_vertex.glsl"',
                          '#include "/src/fog_vertex.glsl"\n    frogAdjust *= smoothstep(25.0, 94.0, gl_FogFragCoord);')
        additions[FOLDER + filename + ".glsl"] = (NOTE + text).encode()
    additions[FOLDER + "lanterns.glsl"] = (HERE / "lanterns.glsl").read_text(encoding="utf-8").encode()
    # Iris reads an entire program set from the route. Keep the approved fallback entrypoints
    # and point only this copy at the revised include files. No edits to world0/-1/1 or root.
    for name, data in old.items():
        if not re.fullmatch(r"shaders/[^/]+\.[fv]sh", name):
            continue
        text = data.decode("utf-8")
        for inc in parts:
            text = text.replace(f"/common/{inc}.glsl", f"/tidewatch/{inc}.glsl")
        text = re.sub(r"#define USE_BASIC_SH[^\n]*\n\s*#ifdef USE_BASIC_SH\s*#define UNKNOWN_DIM\s*#endif",
                      "#define UNKNOWN_DIM", text)
        head, rest = text.split("\n", 1)
        additions[FOLDER + name.split("/")[1]] = (head + "\n" + NOTE + rest).encode()
    additions["TIDEWATCH.md"] = (HERE / "NOTICE.md").read_text(encoding="utf-8").encode()
    check(not additions.keys() & old.keys(), "Existing path in base pack")
    new.update(additions)
    out.mkdir(parents=True, exist_ok=True)
    path = out / NAME
    with zipfile.ZipFile(path, "x") as z:
        for name, data in sorted(new.items()):
            entry = zipfile.ZipInfo(name, (2027, 1, 2, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(path) as z:
        check(z.testzip() is None and len(z.namelist()) == len(new), "ZIP integrity")
        for name, data in old.items():
            if name != ROUTES:
                check(z.read(name) == data, name)
        check(z.read(ROUTES).startswith(old[ROUTES]), "Routing changed")
        for name in additions:
            if name.startswith(FOLDER):
                for include in re.findall(r'^\s*#include "(/[^"]+)"', z.read(name).decode(), re.MULTILINE):
                    check("shaders" + include in new, include)
    print("PASS", len(old)-1, "original files identical, one appended route,", len(additions), "new")
    print(sha256(path.read_bytes()).hexdigest(), path)
    return path


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path, help="New output directory outside any live client")
    build(cli.parse_args().out)
