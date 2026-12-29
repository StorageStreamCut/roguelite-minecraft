"""M1 original rooms. Requires nbtlib 2.0.4. Run from project root."""
from pathlib import Path
from io import BytesIO
import gzip
from nbtlib import Compound, File, List, Int, String

root = Path("src/main/resources/data/lastcitadel/structure/kingdom")
root.mkdir(parents=True, exist_ok=True)
palette = ["air", "deepslate_bricks", "polished_basalt", "chiseled_stone_bricks",
           "ochre_froglight", "red_nether_bricks", "gilded_blackstone", "tuff_bricks",
           "purple_stained_glass", "polished_blackstone_bricks"]


def block(x, y, z, r, style):
    a, b = abs(x), abs(z)
    if y == 0:
        if max(a,b) == r-1 and min(a,b)%4 == 0:
            return 4
        if b == 2 or (style == 2 and a == 2):
            return 6
        if b < 2 or (style == 2 and a < 2):
            return 5
        return 1 if (a+b)%3 else 7
    if a == r and b < 2 and y < 5:
        return 0
    if max(a,b) == r:
        if min(a,b) % 4 == 0:
            return 3 if y in (1,5) else 2
        if y in (2,3,4):
            return 8 if y == 3 else 4
        return 9
    if y == 6:
        return 4 if a == b == 1 else 9
    if a == b == r-2 and style != 3:
        return 4 if y == 4 else 2
    return 0


for style, name in enumerate(["gate", "hall", "altar", "court", "throne", "market"]):
    r = [6, 7, 8, 12, 10, 6][style]
    n = 2*r+1
    entries = List[Compound]()
    for x in range(n):
        for z in range(n):
            for y in range(7):
                state = block(x-r,y,z-r,r,style)
                entries.append(Compound(pos=List[Int]([x,y,z]),state=Int(state)))
    data = File(dict(DataVersion=Int(3955),size=List[Int]([n,7,n]),blocks=entries,
                     entities=List[Compound](),palette=List[Compound](
                         [Compound(Name=String("minecraft:"+v)) for v in palette])))
    buffer = BytesIO()
    data.write(buffer)
    path = root / (name+".nbt")
    path.write_bytes(gzip.compress(buffer.getvalue(),mtime=0))
    with gzip.open(path) as stream:
        room = File.parse(stream)
    assert len(room["blocks"]) == n*n*7
    for x in [0,n-1]:
        assert all(block(x-r,y,0,r,style) == 0 for y in [1,2,3])
    print(name,n)
