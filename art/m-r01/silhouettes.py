"""Two discarded paper studies and the selected, measured in-game silhouette."""
from pathlib import Path
import json
import math
from itertools import product
from PIL import Image, ImageDraw, ImageFont
from motion import unpack, world

here = Path(__file__).resolve().parent
out = here.parents[1] / 'docs/handoff/agent-m/frames'
out.mkdir(parents=True, exist_ok=True)
paper, ink, rust, chalk = '#d4c7ac', '#1b222b', '#843626', '#f2e5c9'
sheet = Image.new('RGB', (1176, 576), ink)
draw = ImageDraw.Draw(sheet)


def label(x, y, text, face, size, color):
    font = ImageFont.truetype('C:/Windows/Fonts/' + face + '.ttf', size)
    draw.text((x, y), text, font=font, fill=color, anchor='lm')


def studies(index):
    mask = Image.new('1', (38, 44))
    box = ImageDraw.Draw(mask)
    if index == 0:
        # Watchman: kettle helm, heavy collar, high-waisted quilt and a low knife.
        for bounds in [(16,11,21,11),(15,12,22,12),(14,13,23,15),(12,15,25,16),
                       (15,17,22,20),(16,20,21,22),(13,21,24,23),(12,22,15,25),
                       (22,22,25,25),(15,24,22,30),(14,30,23,32),(13,33,24,35),
                       (14,35,17,40),(20,35,23,40),(12,39,16,41),(20,39,24,41),
                       (11,25,13,29),(10,28,13,32),(24,25,26,31),(23,30,26,33),
                       (7,31,15,31),(8,29,9,34),(6,32,7,35),(4,34,6,37),(3,37,4,38)]:
            box.rectangle(bounds, fill=1)
    elif index == 1:
        # A scorched, forked banner over a narrow, upright lancer.
        for bounds in [(23,2,23,33),(22,3,24,4),(24,5,31,11),(26,6,33,9),
                       (30,8,34,9),(32,10,34,10),(27,11,28,13),(25,11,25,12),
                       (15,10,18,11),(14,12,19,13),(13,14,20,19),(14,20,19,21),
                       (12,21,21,24),(10,21,13,23),(10,24,12,28),(9,27,11,31),
                       (20,22,24,24),(21,25,23,31),(13,24,19,31),(12,30,20,34),
                       (15,33,16,36),(19,32,21,37),(12,35,14,41),(11,40,14,41),
                       (18,35,20,41),(19,40,22,41),(6,30,14,30),(6,28,7,32),
                       (4,21,5,29),(3,14,4,25),(3,12,3,14)]:
            box.rectangle(bounds, fill=1)
    else:
        model = json.loads((here/'export/figures/soldier.json').read_bytes())
        row = json.loads((here/'export/motion/soldier.json').read_bytes())['clips']['idle']['frames'][0]
        pose = unpack(row)
        # Orthographic 3/4 projection, 4 samples per model unit before thresholding.
        a = math.radians(38)
        mask = Image.new('L', (152, 176))
        box = ImageDraw.Draw(mask)
        for k, data in model.items():
            for b in data['boxes']:
                points = {}
                for ijk in product(range(2), repeat=3):
                    x,y,z = world(pose[k], [b[i]+ijk[i]*b[i+3] for i in range(3)])
                    points[ijk] = (4*(22+x*math.cos(a)+z*math.sin(a)), 4*(18+y))
                for axis, side in product(range(3), range(2)):
                    quad = []
                    for u,v in [(0,0),(1,0),(1,1),(0,1)]:
                        key = [u,v]; key.insert(axis,side)
                        quad.append(points[tuple(key)])
                    box.polygon(quad, fill=255)
        mask = mask.resize((38,44), Image.Resampling.BOX).point(lambda x: 255 if x>105 else 0)
    return mask.resize((304,352), Image.Resampling.NEAREST)


label(34, 40, 'Проклятый солдат', 'georgiab', 32, chalk)
label(794, 42, 'M–R01   /   РАЗРУШЕННЫЕ УЛИЦЫ', 'consolab', 20, '#d4a462')
for i, (title, reason) in enumerate([('Караульный', 'Широкие поля гасят взгляд'),
                                    ('Знаменосец', 'Знамя читается как маркер элиты'),
                                    ('Дозорный', 'Плечо и тесак задают ось удара')]):
    x = 28+i*376
    draw.rectangle((x,82,x+366,540), fill=chalk if i==2 else paper)
    draw.line((x+20,456,x+345,456),fill='#aa977c',width=1)
    label(x+17,107,'0'+str(i+1)+('   /   ВЫБОР M' if i==2 else '   /   ЭТЮД'),'consolab',17,rust)
    sheet.paste(ink,(x+27,120,x+331,472),studies(i))
    label(x+18,484,title,'georgiab',23,ink)
    label(x+18,516,reason,'arial',17,ink)
sheet.save(out/'silhouettes.png', optimize=True)
