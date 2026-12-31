"""A's card strip and a common 14 px / unit front and reverse sheet."""

from render import Image, draw, ui, Path
from masters import names
from PIL import ImageDraw

out = Path("docs/handoff/classes")
out.mkdir(exist_ok=True)


def plates():
    pair = Image.new("RGB", (2880, 700), "#29292d")
    strip = Image.new("RGBA", (2880, 800))
    page = Image.new("RGB", (2880, 1440), "#25262a")
    pen = ImageDraw.Draw(page)
    for base in (680, 1400):
        for h in (0, 224, 448):
            pen.line((0, base - h, 2879, base - h), "#434349" if not h else "#303237", 2)
    ink = Image.new("RGB", (2880, 707), "#dedbd3")
    for i, name in enumerate(names):
        if name in ("ranger", "priest"):
            card = draw(name, "presentation", 0, -4)
            card.save(ui / f"{name}.png")
            i2 = 0 if name == "ranger" else 1440
            for j, angle in enumerate((0, 180)):
                im = draw(name, "presentation", angle, -5, 18)
                pair.paste(im, (i2 + 720 * j, 0), im)
        else:
            card = Image.open(ui / f"{name}.png")
        strip.paste(card, (i * 720, 0))
        front = draw(name, "presentation", 0, -3, 14)
        rear_pose = {"warrior": "stowed", "mage": "neutral"}.get(name, "presentation")
        rear = draw(name, rear_pose, 180, -3, 14)
        page.paste(front, (720 * i, 0), front)
        page.paste(rear, (720 * i, 720), rear)
        ink.paste((15, 15, 18), (720 * i, 0, 720 * i + 720, 800), front.getchannel("A"))
    pair.save(out / "hunt.png")
    strip.save(out / "v3.png")
    page.save(out / "turnaround.png")
    ink.save(out / "silhouettes.png")


if __name__ == "__main__":
    plates()
