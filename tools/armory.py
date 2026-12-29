"""Original 32 px inventory sprites and class insignia. Python 3 + Pillow, no game files as inputs."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1] / 'src/main/resources/assets/lastcitadel'
INK, BRASS, GOLD, EDGE = '#18172d', '#a7653f', '#ffc978', '#fff4c2'
TEAL, VIOLET, SUN = '#56e8bd', '#be94ff', '#ffec85'
NAMES = {
    'short_bow': ('Короткий лук', 'Shortbow'),
    'dagger': ('Кинжал дозора', 'Watch dagger'),
    'staff': ('Посох мага', 'Mage staff'),
    'wand': ('Боевой жезл', 'War wand'),
}


def sprite(name):
    canvas = Image.new('RGBA', (32, 32))
    pen = ImageDraw.Draw(canvas)

    def stroke(points, color, size=1):
        pen.line(points, fill=color, width=size, joint='curve')

    def gem(x, y, radius, color):
        pen.polygon([(x-radius,y), (x,y-radius), (x+radius,y), (x,y+radius)], color, INK)
        stroke([(x-radius+2,y), (x,y-radius+2)], EDGE)
        pen.point((x, y+1), 'white')

    def haft(x, y, endx, endy):
        for size, color in [(5, INK), (3, BRASS), (1, GOLD)]:
            stroke([(x,y), (endx,endy)], color, size)
        gem(x,y,3,GOLD)

    if name == 'short_bow':
        stroke([(2,5),(26,29)], '#bed3d9')
        arc = [(2,5),(10,4),(14,7),(20,9),(23,12),(25,18),(28,22),(26,29)]
        for size, color in [(5,INK),(3,BRASS),(1,GOLD)]:
            stroke(arc, color, size)
        stroke([(17,8),(23,14)], INK, 4)
        gem(20,11,4,TEAL)
        stroke([(6,26),(24,7)], EDGE)
        pen.polygon([(27,4),(21,6),(25,10)],TEAL,INK)
        stroke([(6,22),(6,26),(10,26)], TEAL, 2)
    elif name == 'dagger':
        haft(5,26,15,16)
        pen.polygon([(11,15),(21,6),(29,2),(25,12),(16,20)], '#6788b0', INK)
        pen.polygon([(12,15),(28,3),(14,18)], '#defeff')
        stroke([(7,12),(10,12),(19,21),(19,24)], INK, 4)
        stroke([(7,12),(10,12),(19,21),(19,24)], GOLD, 2)
        gem(14,17,4,TEAL)
    else:
        haft(4,27,21,10)
        if name == 'staff':
            for n in (6,13):
                stroke([(n,30-n),(n+4,30-n)], VIOLET, 2)
            stroke([(14,4),(15,12),(19,16),(27,17)], INK, 5)
            stroke([(14,4),(15,12),(19,16),(27,17)], GOLD, 2)
            gem(23,8,7,VIOLET)
            gem(10,9,2,VIOLET)
            gem(24,22,2,VIOLET)
        else:
            stroke([(10,6),(25,21)], INK, 5)
            stroke([(10,6),(25,21)], GOLD, 3)
            stroke([(15,3),(28,16)], EDGE, 2)
            gem(20,11,6,SUN)
            gem(26,5,4,EDGE)
    return canvas


def export():
    for key in NAMES:
        art = sprite(key)
        art.save(ROOT / f'textures/item/{key}.png')
        model = dict(parent='minecraft:item/handheld', textures={'layer0': f'lastcitadel:item/{key}'})
        (ROOT / f'models/item/{key}.json').write_text(json.dumps(model) + '\n')
    for role, key in [('ranger','short_bow'), ('mage','staff'), ('priest','wand')]:
        sprite(key).save(ROOT / f'textures/gui/{role}.png')
    for i, lang in enumerate(['ru_ru','en_us']):
        path = ROOT / f'lang/{lang}.json'
        entries = json.loads(path.read_text(encoding='utf-8'))
        entries.update({'item.lastcitadel.' + key: pair[i] for key, pair in NAMES.items()})
        path.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    export()
