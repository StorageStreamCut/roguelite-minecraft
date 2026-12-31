"""Orthographic proof. 16 units per masonry cube, same camera for both heroes."""

from render import draw, ui, Path, Image, np
from masters import names
from PIL import ImageDraw, ImageFilter
import math, random

out = Path("docs/handoff/classes")
out.mkdir(exist_ok=True)


def court():
    rng = random.Random(422)
    W, H = 1600, 670
    floor = 528
    pitch = -9
    u = 144
    v = round(u * math.cos(math.radians(pitch)))
    rise = round(-u * math.sin(math.radians(pitch)))
    scene = Image.new("RGB", (W, H), "#232630")
    d = ImageDraw.Draw(scene)

    def slab(x, y, w, h, base, bevel):
        # 16x16-pixel hand-cut sandstone tiles
        tile = Image.new("RGB", (16, 16))
        p = ImageDraw.Draw(tile)
        for i in range(16):
            for j in range(16):
                z = rng.choice([-6, -4, -1, 0, 0, 2, 5]) + (
                    bevel if j == 0 or i == 0 else -bevel if i == 15 or j == 15 else 0
                )
                p.point((i, j), tuple(max(0, c + z) for c in base))
        scene.paste(tile.resize((w, h), Image.Resampling.NEAREST), (x, y))

    for i in range(13):
        x = -136 + i * u
        for j in range(5):
            slab(x, floor - 5 * rise - (j + 1) * v, u, v, (38, 40, 47), 5)
        for j in range(-5, 7):
            slab(x, floor + j * rise, u, rise, (61, 62, 68), 7)
    for x in [8, 1448, 728]:
        for j in (0, 1):
            slab(x, floor - (j + 1) * v, u, v, (88, 89, 91), 17)
        slab(x, floor - 2 * v - rise, u, rise, (119, 119, 115), 13)
    for x in [152, 1304]:
        slab(x, floor - v, u, v, (62, 63, 65), 13)
        slab(x, floor - v - rise, u, rise, (90, 91, 93), 11)
    for x, key, yaw in [(440, "warrior", -20), (1160, "mage", 16)]:
        shadow = Image.new("L", scene.size)
        pen = ImageDraw.Draw(shadow)
        pen.ellipse((x - 135, floor - 21, x + 134, floor + 23), 147)
        pen.ellipse((x - 86, floor - 13, x + 82, floor + 13), 224)
        scene.paste((12, 11, 18), (0, 0, W, H), shadow.filter(ImageFilter.GaussianBlur(9)))
        im = draw(key, "presentation", yaw, pitch, u / 16)
        scene.paste(im, (x - 360, floor - 680), im)
    return scene


def plates():
    page = Image.new("RGB", (2880, 650), "#28282b")
    ink = Image.new("RGB", (1440, 650), "#d7d4ce")
    for i, key in enumerate(names):
        for j, yaw in enumerate((0, 180)):
            im = draw(key, "presentation", yaw, -3)
            page.paste(im, (i * 1440 + j * 720, 22), im)
            if not j:
                im.save(ui / f"{key}.png")
                ink.paste((16, 16, 18), (720 * i, 22, 720 * i + 720, 822), im.getchannel("A"))
    page.save(out / "masters.png")
    ink.save(out / "silhouettes.png")
    court().save(out / "scale.png")


if __name__ == "__main__":
    plates()
