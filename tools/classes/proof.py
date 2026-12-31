"""A's card strip and a common 14 px / unit front and reverse sheet."""

from render import Image, draw, ui, Path
from masters import names
from PIL import ImageDraw

out = Path("docs/handoff/classes")
out.mkdir(exist_ok=True)


def plates():
    strip = Image.new("RGBA", (2880, 800))
    page = Image.new("RGB", (2880, 1440), "#25262a")
    pen = ImageDraw.Draw(page)
    for base in (680, 1400):
        for h in (0, 224, 448):
            pen.line((0, base - h, 2879, base - h), "#434349" if not h else "#303237", 2)
    ink = Image.new("RGB", (2880, 707), "#dedbd3")
    for i, name in enumerate(names):
        card = draw(name, "presentation", 0, -4)
        card.save(ui / f"{name}.png")
        strip.paste(card, (i * 720, 0))
        front = draw(name, "presentation", 0, -3, 14)
        rear = draw(name, "stowed" if name == "warrior" else "neutral", 180, -3, 14)
        page.paste(front, (720 * i, 0), front)
        page.paste(rear, (720 * i, 720), rear)
        ink.paste((15, 15, 18), (720 * i, 0, 720 * i + 720, 800), front.getchannel("A"))
    strip.save(out / "v3.png")
    page.save(out / "turnaround.png")
    ink.save(out / "silhouettes.png")


if __name__ == "__main__":
    plates()
