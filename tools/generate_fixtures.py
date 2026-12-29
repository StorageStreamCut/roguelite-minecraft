"""Generate tiny original dev-only structure templates and a placeholder icon. Python 3, stdlib."""
from pathlib import Path
import gzip
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1] / "src/dev/resources"
OUT = ROOT / "data/lastcitadel/structure/fixture"
OUT.mkdir(parents=True, exist_ok=True)

def integer(value):
    return struct.pack(">i", value)

def string(value):
    raw = value.encode("utf8")
    return struct.pack(">H", len(raw)) + raw

def tag(kind, name, payload):
    return bytes([kind]) + string(name) + payload

def array(kind, entries):
    return bytes([kind]) + integer(len(entries)) + b"".join(entries)

def vec(*xyz):
    return array(3, [integer(v) for v in xyz])

def structure(name, size, wall):
    palette = [tag(8, "Name", string("minecraft:" + b)) + bytes(1)
               for b in ("stone_bricks", "air", "polished_deepslate", "sea_lantern")]
    blocks = []
    width, height, depth = size
    for y in range(height):
        for x in range(width):
            for z in range(depth):
                state = 0 if y == 0 else 1
                if wall and y > 0 and (x in (0, width-1) or z in (0, depth-1)):
                    if not (x in (0, width-1) and abs(z-depth//2) <= 1 and y <= 3):
                        state = 2 if y != 3 or (x + z) % 4 else 3
                if y == 0 and x % 4 == 2 and z % 4 == 2:
                    state = 3
                blocks.append(tag(9, "pos", vec(x,y,z)) + tag(3, "state", integer(state)) + bytes(1))
    root = tag(3, "DataVersion", integer(3955)) + tag(9, "size", vec(*size))
    root += tag(9, "palette", array(10, palette)) + tag(9, "blocks", array(10, blocks))
    root += tag(9, "entities", array(10, [])) + bytes(1)
    data = gzip.compress(tag(10, "", root), mtime=0)
    (OUT / (name + ".nbt")).write_bytes(data[:9] + bytes([255]) + data[10:])

def chunk(kind, raw):
    return integer(len(raw)) + kind + raw + struct.pack(">I", zlib.crc32(kind+raw))

structure("empty", (3,3,3), False)
structure("lobby", (21,5,21), True)
for key in ("start", "middle", "goal"):
    structure(key, (9,5,9), True)
icons = ROOT / "assets/lastcitadel/textures/gui"
icons.mkdir(parents=True, exist_ok=True)
pixels = bytearray()
for y in range(16):
    pixels.append(0)
    for x in range(16):
        d = abs(2*x-15)+abs(2*y-15)
        pixels.extend((243,197,105,255) if d in (6,12,14) else (26,19,45,255 if d < 14 else 0))
png = bytes.fromhex("89504e470d0a1a0a") + chunk(b"IHDR", struct.pack(">2I5B",16,16,8,6,0,0,0))
(icons / "fixture.png").write_bytes(png + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))
