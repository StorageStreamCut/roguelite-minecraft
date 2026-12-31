"""Original 32 px inventory sprites and class insignia. Python 3 + Pillow, no game files as inputs."""
import json
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw

ROOT = Path(__file__).resolve().parents[1] / 'src/main/resources/assets/lastcitadel'
INK, BRASS, GOLD, EDGE = '#18172d', '#a7653f', '#ffc978', '#fff4c2'
TEAL, VIOLET, SUN = '#56e8bd', '#be94ff', '#ffec85'
NAMES = {
    'sword_shield': ('Меч стражи', 'Guard sword'),
    'battle_axe': ('Боевой топор', 'Battle axe'),
    'citadel_shield': ('Щит цитадели', 'Citadel shield'),
    'greatsword': ('Тяжёлый меч', 'Greatsword'),
    'arbalest': ('Арбалет', 'Arbalest'),
    'swift_bow': ('Скорострельный лук', 'Swift bow'),
    'flame_staff': ('Огненный посох', 'Ember staff'),
    'frost_staff': ('Ледяной посох', 'Frost staff'),
    'holy_sceptre': ('Священный скипетр', 'Holy sceptre'),
    'light_chain': ('Цеп света', 'Flail of light'),
    'fallen_crown': ('Клинок павшей короны', 'Blade of the fallen crown'),
    'last_order': ('Стрела последнего приказа', 'Arrow of the last order'),
    'rift': ('Скипетр раскола', 'Rift sceptre'),
    'redemption': ('Печать искупления', 'Seal of redemption'),
    'short_bow': ('Короткий лук', 'Shortbow'),
    'dagger': ('Кинжал дозора', 'Watch dagger'),
    'staff': ('Посох мага', 'Mage staff'),
    'wand': ('Боевой жезл', 'War wand'),
}

WARRIOR = json.loads((Path(__file__).resolve().parents[1] / 'art/armory/warrior.json').read_text())


def pixel_sheet(key):
    source = WARRIOR[key]
    colors = {k: ImageColor.getcolor(color, 'RGBA') for k, color in source['palette'].items()}
    rows = source['rows']
    if len(rows) not in (16, 32) or any(len(row) != len(rows) for row in rows):
        raise ValueError(f'Expected a square 16 or 32 pixel pattern for {key}')
    image = Image.new('RGBA', (len(rows), len(rows)))
    image.putdata([colors[c] for row in rows for c in row])
    return image


def sprite(name):
    if name in WARRIOR:
        return pixel_sheet(name).resize((32, 32), Image.Resampling.NEAREST)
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

    if name == 'arbalest':
        stroke([(5,6),(7,24),(25,26)], EDGE)
        haft(4,27,24,7)
        stroke([(6,4),(14,7),(24,17),(27,25)], INK, 5)
        stroke([(6,4),(14,7),(24,17),(27,25)], GOLD, 2)
        stroke([(10,21),(27,4)], '#9dd7ee', 2)
        gem(26,5,4,TEAL)
        gem(11,20,3,GOLD)
    elif name in ('greatsword', 'fallen_crown'):
        royal = name == 'fallen_crown'
        haft(4,27,12,19)
        pen.polygon([(7,17),(23,1),(30,1),(30,8),(14,24)], INK)
        pen.polygon([(8,17),(23,2),(29,2),(29,8),(14,23)], VIOLET if royal else '#68809d')
        pen.polygon([(8,17),(23,2),(28,2),(11,20)], '#dad8ff' if royal else '#b4e1f3')
        stroke([(12,19),(26,5)], '#512650' if royal else '#344364', 2)
        stroke([(3,12),(19,28)], INK, 5)
        stroke([(3,12),(19,28)], GOLD, 3)
        if royal:
            for i in (0,5,10):
                stroke([(5+i,14+i),(10+i,9+i)], GOLD, 2)
                gem(10+i,9+i,3,VIOLET)
        gem(10,21,4,VIOLET if royal else TEAL)
    elif name in ('short_bow','swift_bow','last_order'):
        stroke([(2,5),(26,29)], '#bed3d9')
        arc = [(2,5),(10,4),(14,7),(20,9),(23,12),(25,18),(28,22),(26,29)]
        for size, color in [(5,INK),(3,BRASS),(1,GOLD)]:
            stroke(arc, color, size)
        stroke([(17,8),(23,14)], INK, 4)
        jewel = dict(short_bow=TEAL, swift_bow='#b7ee65', last_order='#90ccff')[name]
        gem(20,11,4,jewel)
        if name == 'swift_bow':
            for x in (4,8,12):
                stroke([(x,4),(x+2,1)], jewel, 2)
                stroke([(27,30-x),(30,28-x)], jewel, 2)
        if name == 'last_order':
            for x,y in [(8,4),(14,7),(24,17),(27,23)]:
                gem(x,y,4,jewel)
            stroke([(9,25),(27,7)], '#ccfcff')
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
        if name == 'light_chain':
            for i in range(5):
                x, y = 20-i*3, 10-i if i < 3 else 4+i
                pen.ellipse((x-2,y-2,x+2,y+2),outline=GOLD)
            gem(7,11,6,SUN)
            gem(7,11,3,EDGE)
        elif name == 'flame_staff':
            pen.polygon([(12,6),(20,9),(20,1),(24,7),(31,4),(27,15),(16,18)], '#ac3531', INK)
            pen.polygon([(17,11),(22,7),(23,11),(28,8),(25,14),(18,16)], '#ff8b39')
            gem(20,13,4,SUN)
        elif name == 'frost_staff':
            for a,b in [((14,1),(29,16)),((12,9),(31,9)),((22,0),(22,18)),((15,16),(29,2))]:
                stroke([a,b], '#528fd2',3)
                stroke([a,b], '#cdfbfb')
            gem(22,9,5,'#59f2ff')
        elif name == 'rift':
            pen.polygon([(11,4),(20,9),(16,13),(24,17),(29,10),(28,20),(11,19)], VIOLET,INK)
            gem(24,7,7,'#47286a')
            stroke([(25,2),(22,7),(26,7),(21,13)], '#ffc5ff',2)
        elif name == 'holy_sceptre':
            pen.ellipse((12,2,29,19),outline=GOLD,width=2)
            for x in (13,18,23):
                stroke([(x,11),(x+5,6)], EDGE, 2)
            gem(21,10,5,SUN)
        elif name == 'redemption':
            pen.ellipse((10,1,30,21),INK,GOLD,width=2)
            pen.ellipse((13,4,27,18),outline=EDGE)
            stroke([(20,5),(20,17)],SUN,3)
            stroke([(15,10),(25,10)],SUN,3)
            gem(20,10,3,'#ea8174')
        elif name == 'staff':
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


# Draw release, half draw and full draw directly in item coordinates. No captured game textures.
BOWS = ('short_bow', 'swift_bow', 'last_order', 'arbalest')
RELICS = {
    'fallen_crown': ('#d4a0ff', [(10,21),(10,9),(15,14),(20,19)]),
    'last_order': ('#8edbff', [(20,11),(14,7),(8,4),(27,23),(24,17)]),
    'rift': ('#d48fff', [(25,3),(23,6),(25,7),(23,10),(21,13)]),
    'redemption': ('#ffc35a', [(20,6),(24,10),(20,14),(16,10),(20,10)]),
}


def volley(key, step):
    canvas = Image.new('RGBA', (32,32))
    pen = ImageDraw.Draw(canvas)
    color = {'short_bow':TEAL,'swift_bow':'#bbf374','last_order':'#8edbff','arbalest':'#9ee3ed'}[key]

    def edge(path, tone=GOLD):
        for width, ink in ((5,INK),(3,BRASS),(1,tone)):
            pen.line(path,ink,width,joint='curve')

    def stud(x,y,r):
        pen.polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],color,INK)
        pen.line([(x-1,y),(x,y-1)],'white')

    pull = [0,4,8][step]
    arbalest = key == 'arbalest'
    if arbalest:
        edge([(4,27),(24,7)],'#ceeeff')
        ends = [(6,4),(27,25)]
        grip = (15-pull//2,16+pull//2)
        edge([ends[0],(14,7),(24,17),ends[1]],color)
        edge([(6,20),(11,25)])
        stud(6,25,3)
        stud(20,11,3)
    else:
        flex = [0,1,2][step]
        ends = [(2,5+flex),(26-flex,29)]
        grip = (14-pull,17+pull)
        edge([ends[0],(10,4),(14,7),(20,9),(23,12),(25,18),(28,22),ends[1]])
        pen.line([(17,8),(23,14)],INK,4)
        stud(20,11,4)
        if key == 'swift_bow':
            for x in (4,8,12):
                pen.line([(x,4),(x+2,1)],color,2)
                pen.line([(27,30-x),(30,28-x)],color,2)
        if key == 'last_order':
            for x,y in [(8,4),(14,7),(24,17),(27,23)]:
                stud(x,y,4)
    pen.line([ends[0],grip,ends[1]],'#e4edff')
    if step == 0:
        # Empty string just after release, with two short streaks along the flight path.
        pen.line([(21,5),(25,1)],EDGE,2)
        pen.line([(26,10),(30,6)],color,2)
        pen.line([(23,8),(29,2)],'white')
    else:
        x,y = grip
        tip = (29-step,2+step)
        pen.line([grip,tip],INK,3)
        pen.line([grip,tip],EDGE)
        a,b = tip
        pen.polygon([(a,b),(a-6,b+1),(a-1,b+6)],color,INK)
        pen.line([(x,y-4),grip,(x+4,y)],color,2)
    return canvas


def gleam(key):
    # A second material layer keeps the HUD's flat 32 px icon independent of atlas animation.
    color, points = RELICS[key]
    size = 32
    frames = 2*len(points)
    strip = Image.new('RGBA',(size,size*frames))
    pen = ImageDraw.Draw(strip)
    for frame in range(frames):
        x,y = points[frame//2]
        y += frame*size
        ray = 2 if frame%2 == 0 else 1
        pen.line([(x-ray,y),(x+ray,y)],color)
        pen.line([(x,y-ray),(x,y+ray)],color)
        pen.point((x,y),'white')
    path = ROOT / f'textures/item/{key}_gleam.png'
    strip.save(path)
    path.with_suffix('.png.mcmeta').write_text(json.dumps({'animation':{'frametime':4,'interpolate':True}})+'\n')


def weapon_models(key):
    def model(texture):
        layers = {'layer0': f'lastcitadel:item/{texture}'}
        if key in RELICS:
            layers['layer1'] = f'lastcitadel:item/{key}_gleam'
        return {'parent':'minecraft:item/handheld', 'textures':layers}

    def write(name,data):
        indent = 2 if key in BOWS or key in RELICS or key == 'citadel_shield' else None
        (ROOT / f'models/item/{name}.json').write_text(json.dumps(data, indent=indent) + '\n')

    base = model(key)
    if key in RELICS:
        gleam(key)
    if key == 'citadel_shield':
        name = 'citadel_shield_guard'
        sprite(name).save(ROOT / f'textures/item/{name}.png')
        write(name, model(name))
        base['overrides'] = [
            {'predicate': {'lastcitadel:guard': 1}, 'model': f'lastcitadel:item/{name}'}
        ]
    if key in BOWS:
        base['overrides'] = []
        for step, (pose, threshold) in enumerate([('release',.25),('draw',.5),('ready',1)]):
            name = f'{key}_{pose}'
            volley(key,step).save(ROOT / f'textures/item/{name}.png')
            write(name, model(name))
            base['overrides'].append({'predicate':{'lastcitadel:draw':threshold},'model':f'lastcitadel:item/{name}'})
    write(key, base)


def export():
    for key in NAMES:
        sprite(key).save(ROOT / f'textures/item/{key}.png')
        weapon_models(key)
    pixel_sheet('citadel_shield').save(ROOT / 'textures/gui/warrior.png')
    for role, key in [('ranger','short_bow'), ('mage','staff'), ('priest','wand')]:
        sprite(key).save(ROOT / f'textures/gui/{role}.png')
    for i, lang in enumerate(['ru_ru','en_us']):
        path = ROOT / f'lang/{lang}.json'
        entries = json.loads(path.read_text(encoding='utf-8'))
        entries.update({'item.lastcitadel.' + key: pair[i] for key, pair in NAMES.items()})
        path.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    export()
