"""Last Citadel • export Blockbench projects to 1.21.1 Java blocks, items and NBT."""
from argparse import ArgumentParser
from base64 import b64decode
from gzip import compress
from io import BytesIO
from itertools import product
from math import cos, radians, sin
import json
from pathlib import Path

from nbtlib import File, Compound, Int, String, List
from PIL import Image

import ironwork
import joinery
import lighting
import service
from pigments import paint
from workshop import tidy

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "art/props"
RES = ROOT / "src/main/resources"
ASSETS = RES / "assets/lastcitadel"
PNG = ASSETS / "textures/block/props"
MODELS = ASSETS / "models/block/props"
NBT = RES / "data/lastcitadel/structure/props"
DIRECTIONS = ("north", "east", "south", "west")
NORMALS = {"west":(0,0), "east":(0,1), "down":(1,0), "up":(1,1), "north":(2,0), "south":(2,1)}


def designs():
    return [joinery.trestle(), joinery.round_table(), joinery.chair(), joinery.stool(),
            joinery.counter(), joinery.counter(True), service.mugs(), service.supper(), service.carafe(),
            lighting.crown(), lighting.small_chandelier(), lighting.sconce(), lighting.candles(),
            ironwork.sign(), ironwork.sign(False), ironwork.swords(), ironwork.polearms()]


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    # Keep one cube per line for useful diffs, and readable small resource files.
    if "elements" in obj:
        def line(item):
            return json.dumps(item, ensure_ascii=False, separators=(",",":"))
        rows = [f'  "{k}":{line(v)}' for k,v in obj.items() if k != "elements"]
        rows.append('  "elements":[\n    ' + ',\n    '.join(map(line,obj["elements"])) + '\n  ]')
        text = "{\n" + ",\n".join(rows) + "\n}"
    else:
        text = json.dumps(obj, ensure_ascii=False, indent=2)
    path.write_text(text+"\n", encoding="utf-8", newline="\n")


def hidden(cube, face, static):
    """Cull a face only when its whole surface is covered by a single solid neighbour."""
    if any(cube.get("rotation", ())):
        return False
    axis, plus = NORMALS[face]
    a,b = cube["from"],cube["to"]
    plane = (b if plus else a)[axis] + (.0001 if plus else -.0001)
    for other in static:
        lo,hi = other["from"],other["to"]
        if lo[axis] < plane < hi[axis] and all(lo[i] <= a[i] and hi[i] >= b[i] for i in range(3) if i != axis):
            return True
    return False


def bake(bb):
    res = [bb["resolution"][i] for i in ("width","height")]
    assert len(bb["textures"]) == 1 and bb["meta"]["model_format"] == "java_block"
    texture = b64decode(bb["textures"][0]["source"].split(",",1)[1])
    with Image.open(BytesIO(texture)) as img:
        assert img.width == img.height and img.width & (img.width-1) == 0
    cubes = [c for c in bb["elements"] if c.get("export",True)]
    static = [c for c in cubes if not any(c.get("rotation",()))]
    elements = []
    for c in cubes:
        assert c["type"] == "cube" and all(c["to"][i] > c["from"][i] for i in range(3))
        tags = {}
        for face, entry in c["faces"].items():
            if entry.get("texture") is None or hidden(c,face,static):
                continue
            uv = [tidy(u*16/res[i%2]) for i,u in enumerate(entry["uv"])]
            assert all(0 <= u <= 16 for u in uv)
            tags[face] = {"uv":uv, "texture":"#surface"}
            if entry.get("rotation"):
                tags[face]["rotation"] = entry["rotation"]
        if not tags:
            continue
        result = {k:c[k] for k in ("from","to")}
        rotations = [(a,d) for a,d in zip("xyz",c.get("rotation",())) if d]
        if rotations:
            assert len(rotations) == 1 and abs(rotations[0][1]) in (22.5,45), c["name"]
            result["rotation"] = dict(axis=rotations[0][0], angle=rotations[0][1], origin=c["origin"])
        if not c.get("shade", True):
            result.update(shade=False, neoforge_data={"block_light":15, "ambient_occlusion":False})
        result["faces"] = tags
        elements.append(result)
    return texture, elements


def moved(element, dy):
    def offset(p):
        return [p[0],tidy(p[1]+dy),p[2]]
    e = dict(element)
    for k in ("from","to"):
        e[k] = offset(e[k])
        assert all(-16 <= a <= 32 for a in e[k])
    if "rotation" in e:
        e["rotation"] = dict(e["rotation"], origin=offset(e["rotation"]["origin"]))
    return e


def bounds(elements):
    """Visible AABB relative to template minimum, including all element rotations."""
    low, high = [32.0]*3, [-16.0]*3
    for cube in elements:
        for point in product(*zip(cube['from'],cube['to'])):
            v = list(point)
            if 'rotation' in cube:
                r = cube['rotation']
                axis = 'xyz'.index(r['axis'])
                i, j = (axis+1)%3, (axis+2)%3
                p = r['origin']
                a, b = v[i]-p[i], v[j]-p[j]
                theta = radians(r['angle'])
                v[i] = p[i]+a*cos(theta)-b*sin(theta)
                v[j] = p[j]+a*sin(theta)+b*cos(theta)
            low = [min(a,b) for a,b in zip(low,v)]
            high = [max(a,b) for a,b in zip(high,v)]
    return [[round(value/16,4) for value in bound] for bound in (low,high)]


def template(p, on_table=False):
    # Minimal palette stamp, without air, supports, entities, loot or commands.
    palette, blocks = List[Compound](), List[Compound]()
    for y in range(2 if p.tall else 1):
        properties = Compound(facing=String("north"))
        if p.tall:
            properties["half"] = String(("lower","upper")[y])
        if p.mount == "surface":
            properties["on_table"] = String("true" if on_table else "false")
        palette.append(Compound(Name=String("lastcitadel:"+p.key), Properties=properties))
        blocks.append(Compound(pos=List[Int]([0,y,0]), state=Int(y)))
    data = File(dict(DataVersion=Int(3955), size=List[Int]([1,len(blocks),1]),
                     palette=palette, blocks=blocks, entities=List[Compound]()))
    buf = BytesIO()
    data.write(buf)
    target = NBT / "on_table" if on_table else NBT
    target.mkdir(parents=True,exist_ok=True)
    (target / (p.key+".nbt")).write_bytes(compress(buf.getvalue(),mtime=0))


def export(p, rebuild):
    source = ART / (p.key+".bbmodel")
    if rebuild:
        write_json(source,p.bbmodel())
    model = json.loads(source.read_text(encoding="utf-8"))
    texture, elements = bake(model)
    (PNG / (p.key+".png")).write_bytes(texture)
    paint(p.particle,16,16,0).save(PNG / ("chip_"+p.particle+".png"))
    variants = {}
    base = "lastcitadel:block/props/"+p.key
    def model_file(suffix, items, dy=0, state=""):
        parts = [moved(e,dy) for e in items]
        textures = dict(surface=base, particle="lastcitadel:block/props/chip_"+p.particle)
        write_json(MODELS / (p.key+suffix+".json"),
                   dict(parent="minecraft:block/block",textures=textures, elements=parts))
        if not state and p.tall:
            return
        for i, d in enumerate(DIRECTIONS):
            variants[f"facing={d}"+state] = dict(model=base+suffix, y=i*90)

    model_file("", elements, state=",on_table=false" if p.mount=="surface" else "")
    if p.tall:
        for index, name in enumerate(("lower","upper")):
            model_file("_"+name, (e for e in elements if
                       int(e["from"][1]+e["to"][1] >= 32) == index), -16*index,",half="+name)
    if p.mount == "surface":
        model_file("_low",elements,-2,",on_table=true")
    write_json(ASSETS / "blockstates" / (p.key+".json"),dict(variants=variants))
    # Centre the actual height in the inventory, including full two-block silhouettes.
    height = max(c["to"][1] for c in elements)
    scale = tidy(.62*p.gui)
    item = dict(parent=base,display={"gui":dict(rotation=[26,225,0],
            translation=[0,tidy((8-height/2)*scale*.9),0], scale=[scale]*3)})
    if p.tall:
        for hand, rot in (("righthand",45),("lefthand",225)):
            item["display"]["firstperson_"+hand] = dict(rotation=[0,rot,0],translation=[0,-2,0],scale=[.25]*3)
            item["display"]["thirdperson_"+hand] = dict(rotation=[75,rot,0],translation=[0,1,0],scale=[.25]*3)
    write_json(ASSETS / "models/item" / (p.key+".json"), item)
    template(p)
    if p.mount == "surface":
        template(p,True)
    return dict(id="lastcitadel:"+p.key, name=p.ru, mount=p.mount, cells_y=2 if p.tall else 1,
                bounds_north_blocks=bounds(elements),
                anchor="upper" if p.tall and p.mount == "ceiling" else "lower" if p.tall else "single",
                table_template="lastcitadel:props/on_table/"+p.key if p.mount == "surface" else None,
                light=p.light, quads=sum(len(e["faces"]) for e in elements),
                texture_px=model["resolution"]["width"], template="lastcitadel:props/"+p.key,
                states=list(variants))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild-sources", action="store_true", help="Replace .bbmodel files from the workshop designs")
    parser.add_argument("--only", metavar="ID", help="Export one model by short ID")
    args = parser.parse_args()
    for path in (ART,PNG,MODELS,NBT):
        path.mkdir(parents=True,exist_ok=True)
    props = designs()
    assert not args.only or args.only in {p.key for p in props}
    old = ART / "catalog.json"
    catalogue = {item["id"]:item for item in json.loads(old.read_text("utf-8"))} if args.only else {}
    for p in props:
        if not args.only or p.key == args.only:
            entry = export(p,args.rebuild_sources)
            catalogue[entry["id"]] = entry
            print(f'{p.key:23} {entry["quads"]:4} quads, {entry["texture_px"]} px')
    write_json(old,list(catalogue.values()))
    for language, attr in (("ru_ru","ru"),("en_us","en")):
        path = ASSETS / "lang" / (language+".json")
        content = json.loads(path.read_text(encoding="utf-8"))
        for p in props:
            content["block.lastcitadel."+p.key] = getattr(p,attr)
        write_json(path,content)


if __name__ == "__main__":
    main()
