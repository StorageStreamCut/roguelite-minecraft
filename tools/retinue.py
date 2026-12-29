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
        b('right','wood',-.5,1,-3,1,14,1)
        for y in [-1,14]:
            b('right','gold',-.5,y,-2.6,1,3,2)
        b('right','silver',-.5,-1,-.4,1,18,1)
    elif name=='executor':
        b('right','wood',-1,7,-14,2,2,19)
        b('right','silver',-1.5,1,-16,3,12,5)
        b('right','gold',-1.55,5,-15,3,4,3)
    else:
        b('right','wood',-.5,7,-4,1,1,8)
        b('right','gold',-1,4,-5,2,7,1)
        b('right','silver',-.5,6,-17,1,3,12)
        b('right','light',-.55,7,-18,1,1,13)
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
