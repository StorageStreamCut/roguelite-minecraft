"""Last Citadel • original cuboid figures. Run in project root with Pillow 13.
Coordinates follow the Java model (16 units per block, y down, front -z).
Emit a compact runtime mesh, box-UV atlas and an editable Blockbench project.
"""
from pathlib import Path
import base64, json, random, uuid
from PIL import Image, ImageColor, ImageDraw

assets = Path('src/main/resources/assets/lastcitadel')
textures = assets/'textures/entity'
models = assets/'figures'
source = Path('art/figures')
for folder in [textures, models, source]:
    folder.mkdir(exist_ok=True, parents=True)

# steel, cloth, trim, eyes
colours = {
    'soldier':  '49516a 88303c bd915f fc9350',
    'archer':   '405863 235151 b3895b 6afbdc',
    'shield':   '485c78 323968 f4b951 ffa949',
    'magus':    '49395e 662a82 d0a760 f46bff',
    'executor': '523e4c 83242b d16446 ff4940',
    'plague':   '4c5944 405830 b99251 c1fc46',
    'soul':     '376b83 23476b 63cee3 b2ffff',
    'knight':   '27273c 511a47 b67b47 ff275f',
    'king':     '4b3657 842346 f3b74d f898ff',
}
joints = dict(body=(0,0,0), head=(0,0,0), right=(-6,2,0), left=(6,2,0),
              step_r=(-2,12,0), step_l=(2,12,0), cloak=(0,1,2.4))

class Figure:
    def __init__(self, name, palette, pivots=joints):
        self.name = name
        self.colors = dict(zip(['metal','cloth','gold','light'],palette.split()))
        self.colors.update(void='121122', bone='bea591', wood='623e32',silver='9bacc3',leather='58393b')
        self.pivots = pivots
        self.parts = {k: [] for k in pivots}
        self.image = Image.new('RGBA',(128,128))
        self.ink = ImageDraw.Draw(self.image)
        self.rng = random.Random(name)
        self.x = self.y = self.row = 0

    def box(self, part, material, x,y,z,w,h,d):
        width,height = 2*(w+d),h+d
        if self.x+width>128:
            self.x,self.y,self.row = 0,self.y+self.row,0
        assert self.y+height<=128, self.name
        u,v=self.x,self.y
        self.parts[part].append([x,y,z,w,h,d,u,v])
        rgb=ImageColor.getrgb('#'+self.colors[material])
        for yy in range(height):
            for xx in range(width):
                light = self.rng.randint(-6,6)
                if material!='light':
                    light += (21 if yy in (0,d) else -20 if yy==height-1 else 0)
                    if xx % (w+d) in (0,d) and yy>=d: light+=12
                    if yy>d and yy%5==1 and material=='metal': light-=16
                self.image.putpixel((u+xx,v+yy),tuple(max(0,min(255,c+light)) for c in rgb))
        self.x+=width
        self.row=max(self.row,height)
        return u+d,v+d

    def export(self):
        name=self.name
        self.image.save(textures/(name+'.png'))
        def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'lastcitadel/'+name+'/'+key))
        mesh={}
        cubes=[]
        groups=[]
        for part,pivot in self.pivots.items():
            boxes=self.parts[part]
            if not boxes:continue
            mesh[part]=dict(pivot=pivot,boxes=boxes)
            px,py,pz=pivot
            origin=[-px,24-py,pz]
            group=dict(name=part,origin=origin,uuid=uid(part),children=[],isOpen=False)
            groups.append(group)
            for i,(x,y,z,w,h,d,u,v) in enumerate(boxes):
                ref=uid(part+str(i))
                group['children'].append(ref)
                start=[-px-x-w,24-py-y-h,pz+z]
                cube={'name':f'{part}_{i}', 'from':start, 'to':[a+b for a,b in zip(start,[w,h,d])],
                      'origin':origin,'uv_offset':[u,v],'box_uv':True,'uuid':ref,'type':'cube',
                      'faces':{f:{'texture':0} for f in ('north','south','east','west','up','down')}}
                cubes.append(cube)
        (models/(name+'.json')).write_text(json.dumps(mesh,separators=(',',':'))+'\n')
        data=base64.b64encode((textures/(name+'.png')).read_bytes()).decode()
        project={'meta':{'format_version':'4.10','model_format':'modded_entity','box_uv':True},
                 'name':name,'resolution':{'width':128,'height':128},'elements':cubes,'outliner':groups,
                 'textures':[dict(name=name+'.png',id='0',uuid=uid('texture'),mode='bitmap',
                                  source='data:image/png;base64,'+data)]}
        (source/(name+'.bbmodel')).write_text(json.dumps(project,separators=(',',':'))+'\n')


def separate_faces(boxes):
    """Offset overlapping trim per joint. Keep integer UV sizes and all pivots."""
    for i, box in enumerate(boxes):
        for axis in (2,1,0):
            # Also consider surfaces which can touch after the other two offsets.
            others = [old for old in boxes[:i] if all(
                min(box[d]+box[d+3],old[d]+old[d+3]) >= max(box[d],old[d])-.15
                for d in range(3) if d != axis)]
            for delta in (0,-.04,.04,-.08,.08,-.12,.12):
                if all(abs(box[axis]+delta+side*box[axis+3]-old[axis]-side*old[axis+3])>.025
                       for old in others for side in (0,1)):
                    box[axis] = round(box[axis]+delta,3)
                    break
            else:
                raise ValueError(f'Coincident faces near {box}')


def insignia(f):
    """Large, asymmetric role cues visible even without colour or a name tag."""
    b, name = f.box, f.name
    if name == 'soldier':
        # Torn horsehair crest and riveted neck guard.
        b('head','cloth',-1,-9,4,2,5,2)
        b('head','cloth',-.5,-6,5.1,1,4,1)
        b('head','metal',-3,-2,-4,6,2,1)
        for x in (-2.5,-.5,1.5):
            b('head','void',x,-1.7,-4.1,1,1,1)
    elif name == 'archer':
        b('head','cloth',-3,-9,-3,6,2,7)
        b('head','cloth',-2,-10,0,4,2,5)
        b('head','cloth',-1,-9,4,2,3,2)
        b('head','leather',-3,-2.5,-4,6,2,1)
        b('body','leather',4,-1,3.8,4,12,3)
        b('body','gold',3.9,-1.5,3.7,4,2,3)
        for i in range(3):
            b('body','wood',4.2+i,-6-i,4.4,1,6+i,1)
            b('body','light',4.2+i,-7-i,4,1,2,2)
    elif name == 'shield':
        # Battlements and a long tapered foot on the tower shield.
        for x in (-4,-.5,3):
            b('left','gold',x,-2,-4,2,2,2)
        for i in range(3):
            b('left','metal',-3+i,14+i,-4,7-i*2,1,2)
        b('left','gold',0,12,-4.3,1,4,1)
        b('head','metal',-5,-7,-5,10,2,10)
        b('head','gold',-5,-5.5,-5.1,10,1,1)
    elif name == 'magus':
        # A floating split crystal framed by two prongs.
        for s in (-1,1):
            b('head','gold',s*4-.5,-10,-3,1,4,2)
            b('head','light',s*5-.5,-11,-3,1,2,2)
            b('right','gold',s*3-.5,-10,-2.5,1,5,2)
            b('right','light',s*2.5-.5,-11,-2.5,1,2,2)
        b('head','light',-.5,-7,-4.25,1,3,1)
        b('right','light',-.5,-12,-2,1,2,1)
        b('body','cloth',-3,11,-2.25,6,10,1)
        b('body','gold',-3,20,-2.4,6,1,1)
    elif name == 'executor':
        b('head','cloth',-3.5,-9,-3.5,7,2,7)
        b('head','cloth',-2,-10,-2,4,2,5)
        b('head','void',-3,-3,-4.3,6,3,1)
        b('body','leather',-3.5,4,-3.2,7,13,1)
        b('body','gold',-3.5,9,-3.4,7,2,1)
        b('right','metal',-1.6,2,-14,3,10,5)
        for i in range(3):
            b('right','silver',-1,12+i,-16+i,2,1,4)
        for part,s in (('right',-1),('left',1)):
            b(part,'metal',s*3-1,-2, -2,2,5,4)
            b(part,'bone',s*3-.5,-4,0,1,3,1)
    elif name == 'plague':
        b('head','leather',-5.5,-7,-5.5,11,1,11)
        b('head','metal',-3,-10,-3,6,3,6)
        b('head','gold',-3,-9,-3.1,6,1,1)
        b('head','void',-1,-1.8,-8.2,2,1,1)
        for s in (-1,1):
            b('right','bone',s*2-1,-8,-2,2,2,1)
            b('right','bone',s*3-.5,-9,-2,1,2,1)
            b('body','gold',s*3.5-.5,10,-3,1,3,1)
            b('body','light',s*3.5-1,13,-3.5,2,3,2)
    elif name == 'soul':
        # Broken nimbus, chains and a lantern instead of a spell crystal.
        b('head','light',-4,-11,2,8,1,1)
        for i in range(3):
            b('cloak','gold',-1,2+4*i,1+i,2,4,1)
            b('cloak','light',-1.5,4+4*i,1.3+i,3,1,1)
        b('cloak','light',-2,14,3,4,4,2)
        for s in (-1,1):
            b('head','light',s*4.5-1,-10,2,2,1,1)
            b('head','light',s*5.5-.5,-9,2,1,5,1)
            b('head','light',s*5-.5,-4,2,1,2,1)
            b('body','light',s*3-.5,1,-2.8,1,9,1)
            b('right','gold',s*2-.5,-10,-2,1,4,1)
        b('right','gold',-2,-11,-3.5,4,1,4)
        b('right','light',-.5,-13,-2,1,2,1)
    elif name == 'knight':
        for s in (-1,1):
            b('head','gold',s*4-1,-8,-2,2,3,3)
            b('head','metal',s*5-1,-10,-1,2,4,2)
            b('head','gold',s*5.5-.5,-12,0,1,3,1)
            b('left','gold',s*3,2,-5,1,4,1)
            b('left','metal',s*4,1,-5,1,3,1)
        b('left','light',-.5,5,-5.1,2,2,1)
        b('right','metal',-1,5,-9,2,5,4)
    elif name == 'king':
        for s,part in ((-1,'right'),(1,'left')):
            b('head','gold',s*4-.5,-10,2,1,2,2)
            b('head','light',s*4-.5,-11,2,1,1,1)
            b(part,'gold',s*3-1.5,-3,-3,3,2,6)
            b(part,'metal',s*4-1,-5,-2,2,3,4)
            b(part,'gold',s*4.5-.5,-6,-2,1,2,4)
        b('body','cloth',-3,10,-2.35,6,11,1)
        b('body','gold',-.5,12,-2.7,1,9,1)
        b('right','gold',-1,2,-5,2,11,1)
        b('right','light',-1.1,6,-5.2,2,3,1)


def warrior(name,palette):
    f=Figure(name,palette)
    b=f.box
    robes=name in ('magus','plague','soul','archer')
    heavy=name in ('executor','knight','king','shield')
    b('body','cloth',-4,0,-2,8,12,4)
    b('body','metal',-4.5,0,-2.5,9,7,5)
    b('body','gold',-1,1,-2.95,2,5,1)
    b('body','light',-.5,2,-3.1,1,2,1)
    b('body','leather',-4.5,9,-2.5,9,2,5)
    b('body','gold',-1,9,-2.8,2,2,1)
    b('body','cloth',-2,11,-2.5,4,5 if robes else 3,1)
    b('cloak','cloth',-4,0,0,8,19 if heavy or robes else 13,1)
    b('cloak','gold',-1,1,.1,2,7,1)
    b('head','void',-3.5,-7,-3.5,7,7,7)
    b('head','cloth' if robes else 'metal',-4,-8,-4,8,4,8)
    b('head','gold',-4,-5,-4.1,8,1,1)
    for sign,arm,foot in [(-1,'right','step_r'),(1,'left','step_l')]:
        b('head','metal' if not robes else 'cloth',sign*3.1-1,-4,-3.6,2,4,7)
        b('head','light',sign*1.65-1,-3.85,-3.7,2,1,1)
        b(arm,'cloth',-1.5,-1,-1.5,3,11,3)
        b(arm,'metal',-2,-2,-2,4,4,4)
        b(arm,'gold',-2,1,-2.1,4,1,1)
        if heavy:
            b(arm,'metal',-2.5,-2.4,-2.5,5,3,5)
            b(arm,'gold',-2.5,-.4,-2.6,5,1,1)
        b(arm,'leather',-2,5,-2,4,4,4)
        b(foot,'void',-1.5,0,-1.5,3,10,3)
        b(foot,'metal',-1.96,6,-2.1,4,6,4)
        b(foot,'gold',-1.5,6,-2.2,3,1,1)
    if heavy:
        b('head','metal',-2,-2.6,-4,4,3,2)
        b('head','gold',-.5,-5,-4.3,1,5,1)
    if name=='king':
        b('head','gold',-4.5,-8.5,-4.5,9,2,9)
        for x in [-4,0,4]:
            b('head','gold',x-.5,-11,-4.5,1,3,1)
        b('head','light',-.5,-8,-4.8,1,1,1)
    elif name in ('knight','soldier'):
        b('head','cloth',-1,-10,-2,2,3,7)
    if name in ('shield','knight'):
        b('left','gold',-4,0,-4,9,14,2)
        b('left','metal',-3,1,-4.4,7,12,1)
        b('left','gold',0,2,-4.7,1,10,1)
        b('left','gold',-2,4,-4.65,5,1,1)
        b('left','light',0,4,-4.9,1,1,1)
    if name in ('magus','plague','soul'):
        b('right','wood',-.5,-6,-2,1,26,1)
        b('right','gold',-2,-6,-3.5,4,2,4)
        b('right','light',-1.5,-9,-3,3,3,3)
        if name=='plague':
            b('head','bone',-1.5,-3,-6,3,3,3)
            b('head','bone',-1,-2,-8,2,2,3)
    elif name=='archer':
        # Recurved limbs and a bowstring outside the sleeve, visible head-on.
        b('right','leather',-1,5,-3,2,5,2)
        for y in (1,10):
            b('right','wood',-1.6,y,-3,2,4,2)
        for y in (-1,13):
            b('right','gold',-3,y,-2.8,2,3,2)
        for y in (-3,15):
            b('right','wood',-4.5,y,-2,2,3,2)
        for y in (-4,17):
            b('right','light',-4.4,y,-2,1,2,1)
        b('right','silver',-4.5,-2,-1.4,1,19,1)
    elif name=='executor':
        b('right','wood',-1,7,-14,2,2,19)
        b('right','silver',-1.5,1,-16,3,12,5)
        b('right','gold',-1.55,5,-15,3,4,3)
    else:
        b('right','wood',-.5,7,-4,1,1,8)
        b('right','gold',-1,4,-5,2,7,1)
        b('right','silver',-.5,6,-17,1,3,12)
        b('right','light',-.55,7,-18,1,1,13)
    insignia(f)
    for boxes in f.parts.values():
        separate_faces(boxes)
    f.export()

def mimic():
    f=Figure('mimic','624038 991653 e8a742 ffea67',
             dict(body=(0,0,0),head=(0,6,5),step_l=(5,15,0),step_r=(-5,15,0)))
    b=f.box
    b('body','wood',-8,8,-5,16,8,10)
    b('body','void',-7,1,-4,14,9,8)
    b('body','cloth',-3,6,-9,6,2,7)
    b('body','gold',-8,14,-5.5,16,2,11)
    b('head','metal',-8,-8,-10,16,5,10)
    b('head','gold',-8,-4,-10.5,16,2,11)
    b('head','gold',-2,-5,-11,4,5,2)
    b('head','void',-.5,-4,-11.2,1,2,1)
    for sign,leg in [(1,'step_l'),(-1,'step_r')]:
        b('body','gold',sign*6-1,8,-5.5,2,6,11)
        b('head','gold',sign*6-1,-8.4,-10.4,2,5,11)
        b('head','light',sign*4-1.5,-6,-10.1,3,1,1)
        b(leg,'metal',-2,0,-2,4,8,4)
        b(leg,'gold',-2.5,6,-4,5,3,6)
    for x in [-7,-4,3,6]:
        b('head','bone',x,-2,-10,2,3,2)
        b('body','bone',x,6,-5,2,3,1)
    f.export()

if __name__=='__main__':
    mimic()
    for name,palette in colours.items():
        warrior(name,palette)
