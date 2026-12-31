"""Студийный рендер A-R01 для Blender 4.3. Файлы мода только читаются.
blender -b -t 2 -P figures.py -- /путь/к/assets/lastcitadel /папка/кадров [имена]
"""
import bpy
import json
import sys
import math
import os
from math import radians as rad
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
assets, output = map(lambda x: Path(x).resolve(), args[:2])
output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.resolution_percentage = 100
sc.cycles.samples = int(os.environ.get('SAMPLES', 28))
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 3
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.world = bpy.data.worlds.new("Свет")
sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.27, .33, .46, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = .58
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
scene = sc.collection.objects
surfaces = {}

def linear(c):
    return tuple((v / 255. / 12.92 if v <= 10 else ((v / 255. + .055) / 1.055)**2.4)
                 for v in bytes.fromhex(c)) + (1.,)

def mat(c):
    if not isinstance(c, str):
        return c
    if c in surfaces:
        return surfaces[c]
    m = bpy.data.materials.new(c)
    surfaces[c] = m
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    t = m.node_tree
    metal = c.startswith('+')
    emissive = c.startswith('*')
    voxel = c.startswith('~')
    b.inputs['Metallic'].default_value = .52 if metal else .06
    b.inputs['Roughness'].default_value = .39 if metal else .72
    rgba = linear(c[-6:])
    b.inputs['Base Color'].default_value = rgba
    if emissive:
        b.inputs['Emission Color'].default_value = rgba
        b.inputs['Emission Strength'].default_value = 1.5
    if voxel or metal:
        # Дискретные оттенки по сетке в один пиксель скина.
        tex = t.nodes.new('ShaderNodeTexCoord')
        grid = t.nodes.new('ShaderNodeVectorMath')
        grid.operation = 'FLOOR'
        t.links.new(tex.outputs['Object'], grid.inputs[0])
        noise = t.nodes.new('ShaderNodeTexWhiteNoise')
        t.links.new(grid.outputs[0], noise.inputs['Vector'])
        ramp = t.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.interpolation = 'CONSTANT'
        for i, value in enumerate((.64, .86, 1., 1.16)):
            knot = ramp.color_ramp.elements[i] if i < 2 else ramp.color_ramp.elements.new(i/4)
            knot.position = i/4
            knot.color = tuple(p*value for p in rgba[:3]) + (1.,)
        t.links.new(noise.outputs['Value'], ramp.inputs[0])
        t.links.new(ramp.outputs[0], b.inputs['Base Color'])
    return m

def rig(name, pos=(0,0,0), rot=(0,0,0), parent=None):
    n = bpy.data.objects.new(name, None)
    scene.link(n)
    n.parent = parent
    n.location = pos
    n.rotation_euler = tuple(map(rad, rot))
    return n

def cub(parent, loc, size, color, angle=(0,0,0), edge=.055, uv=None, name='voxel'):
    x,y,z = [v/2 for v in size]
    v = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
         (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(4,0,1,5),(5,1,2,6),(6,2,3,7),(7,3,0,4),(7,4,5,6),(0,3,2,1)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(v, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    scene.link(obj)
    obj.location = loc
    obj.parent = parent
    obj.rotation_euler = tuple(map(rad, angle))
    obj.data.materials.append(mat(color))
    if uv:
        u,w,n = uv
        dx, dz, dy = size
        # Развёртка граней стандартного куба ModelPart.
        rects = [(u+dz,w+dz,dx,dy),(u+dz+dx,w+dz,dz,dy),
                 (u+dz*2+dx,w+dz,dx,dy),(u,w+dz,dz,dy),
                 (u+dz,w,dx,dz),(u+dz+dx,w+dz,dx,-dz)]
        layer = mesh.uv_layers.new()
        for i,(l,k,a,b) in enumerate(rects):
            for j,(s,t) in enumerate(((0,0),(0,1),(1,1),(1,0))):
                layer.data[4*i+j].uv = ((l + s*a)/n, 1.-(k+t*b)/n)
    if edge > 0:
        mod = obj.modifiers.new('Фаска','BEVEL')
        mod.width = edge
        mod.segments = 1
        mod.harden_normals = True
    return obj

def lamp(name, pos, point, watts, size, color):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = watts
    data.shape = 'DISK'
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    scene.link(obj)
    obj.location = pos
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
    return obj

def camera(target, az, el, width, w=700, h=800):
    data = bpy.data.cameras.new('Камера')
    obj = bpy.data.objects.new('Камера', data)
    scene.link(obj)
    sc.camera = obj
    data.type = 'ORTHO'
    data.ortho_scale = width
    az,el = rad(az),rad(el)
    obj.location = Vector(target) + Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el), math.sin(el)))*100
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x = w
    sc.render.resolution_y = h

def light(warm=False):
    lamp('Основной',(-24,-32,53),(0,0,18), 34000, 25, (1.,.71,.51) if warm else (1.,.84,.7))
    lamp('Рефлекс',(27,-22,27),(0,0,18), 17000, 24, (.53,.73,1.))
    lamp('Контур',(16,16,42),(0,0,16), (15700 if warm else 48000), 20, (1.,.6,.24) if warm else (1.,.75,.48))
    lamp('Холодный',(-18,10,26),(0,0,15), (12000 if warm else 18000), 13, (.45,.73,1.))

def render(name):
    sc.render.filepath = str(output / (name+'.png'))
    bpy.ops.render.render(write_still=True)
    for obj in list(scene):
        bpy.data.objects.remove(obj, do_unlink=True)

def texture(file):
    image = bpy.data.images.load(str(assets/'textures'/file),check_existing=True)
    m = bpy.data.materials.new(file)
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes.get('Principled BSDF')
    b.inputs['Roughness'].default_value = .68
    tex = t.nodes.new('ShaderNodeTexImage')
    tex.image = image
    tex.interpolation = 'Closest'
    t.links.new(tex.outputs[0], b.inputs['Base Color'])
    t.links.new(tex.outputs[1], b.inputs['Alpha'])
    return image,m

def npc():
    _, cloth = texture('entity/merchant.png')
    figure = json.loads((assets/'figures/merchant.json').read_text())
    root = rig('Странствующий торговец')
    for key, part in figure.items():
        px,py,pz = part['pivot']
        bone = rig(key,(px,pz,24-py), (0,0,-12 if key=='hood' else 0),root)
        for x,y,z,w,h,d,u,v in part['boxes']:
            cub(bone,(x+w/2,z+d/2,-y-h/2),(w,d,h),cloth,edge=.035,uv=(u,v,128))
    return root

def model(item, parent=None, pos=(0,0,0), angle=(0,0,0), scale=1., pivot=(16,16)):
    # Экструзия границы непрозрачных пикселей layer0 и передняя грань.
    spec = json.loads((assets/'models/item'/(item+'.json')).read_text())
    file = spec['textures']['layer0'].split(':')[1]+'.png'
    img, paint = texture(file)
    pixels = img.pixels[:]
    n = img.size[0]
    group = rig(item, pos, angle, parent)
    def filled(i,j):
        return 0<=i<n and 0<=j<n and pixels[(j*n+i)*4+3]>.3
    verts,faces,coords = [],[],[]
    for i in range(n):
        for j in range(n):
            if not filled(i,j):
                continue
            k = len(verts)
            x,y = i-pivot[0], j-pivot[1]
            verts += [(x+u,d,y+v) for d in (-1,1) for u,v in [(0,0),(1,0),(1,1),(0,1)]]
            quads = [[0,1,2,3],[7,6,5,4]]
            for a,(di,dj) in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
                if not filled(i+di,j+dj):
                    b = (a+1)%4
                    quads.append([b,a,a+4,b+4])
            for q in quads:
                faces.append([k+t for t in q])
                coords += [((i+.5)/n,(j+.5)/n)]*4
    mesh = bpy.data.meshes.new(item)
    mesh.from_pydata(verts,[],faces)
    layer = mesh.uv_layers.new()
    for i,uv in enumerate(coords):
        layer.data[i].uv = uv
    obj = bpy.data.objects.new(item,mesh)
    scene.link(obj)
    obj.parent = group
    obj.scale = (scale,scale,scale)
    obj.data.materials.append(paint)
    return group
# Четыре эскиза игрока поверх сетки скина 8×8, 8×12, 4×12.
iron = '+8e9ba8'
steel = '+b6cad2'
edge = '+d5ab62'
brass = '+b08149'
dark = '+45505c'
coal = '~26222b'
leather = '~654332'
umber = '~362727'

def champion(job):
    w = job == 'warrior'
    r = job == 'ranger'
    m = job == 'mage'
    p = job == 'priest'
    primary,deep,lining,ink = {
        'warrior': ('~a12a23','~561c29','~c53c29','*ff8042'),
        'ranger': ('~22604e','~153631','~519573','*94ebaf'),
        'mage': ('~413476','~282346','~7853a1','*91e8ff'),
        'priest': ('~d2c49b','~4c615e','~efe1ba','*ffd16a')
    }[job]
    root = rig(job)
    # Две ноги с отдельными поножами и сапогами.
    for s in (-1,1):
        limb = rig('boot', (s*2.15, s*(1.15 if r else .62),12), (s*4,-s*4,s*6),root)
        cub(limb,(0,0,-6),(4,4,12), coal)
        cub(limb,(0,0,-8),(4.25,4.35,6.6), dark if w else umber)
        cub(limb,(0,-.55,-11.2),(4.5,5.25,1.9),iron if w else leather)
        cub(limb,(0,-.55,-12.1),(4.55,5.28,.6), coal)
        cub(limb,(0,0,-6.8),(4.45,4.55,1), brass if w or p else leather)
        cub(limb,(0,-2.14,-5),(3.8,.85,3.8),iron if w else dark if r else deep)
        cub(limb,(0,-2.57,-4.2),(3.9,.45,.6),edge if w else brass)
        if w:
            cub(limb,(0,-2.17,-8.7),(1.6,.68,2.7),steel)
    cub(root,(0,0,18),(8,4,12),dark if w else primary)
    # Мантия с рваным ступенчатым нижним краем.
    cape = rig('cape',(0,2.1,23.6), (19 if r else 11,0,0),root)
    for i in range(-3,4):
        length = (16 if r else 21) - ((1 if i%2 else 0)+abs(i)*.67)
        cub(cape,(1.9*i,1-abs(i)*.32+(i%2)*.7,-length/2),(2.1,1.12,length),
            deep if i%2 else primary)
        cub(cape,(1.9*i,1-abs(i)*.32+(i%2)*.7,-length+.72),(2.12,1.18,.73),brass if p or m else lining)
    for s in (-1,1):
        if not w:
            cub(root,(3.08*s,0,11 if r else 8.3),(2.65,5,7 if r else 12),deep if r else primary,(0,-s*4,0))
            cub(root,(3.35*s,-2.6,11 if r else 8.3),(1.36,.41,7 if r else 12.35),lining if r else deep)
            cub(root,(s*3.35,-2.88,8.2 if r else 3.2),(1.55,.3,.85),brass)
    cub(root,(0,-2.28,13 if w or r else 10.1),(3,.78,9 if w or r else 14.8),primary if w else deep)
    cub(root,(0,-2.8,9.3 if w or r else 3.6),(3.05,.24,.8),brass)
    cub(root,(0,-2.4,20.6),(8.4,1.26,6.4),iron if w else deep)
    for k in range(3):
        cub(root,(0,-3+k*.11,21.6-k*2.14),(7.7,.67,1.8),
            (steel if k==0 else iron) if w else primary)
    cub(root,(0,-.15,15.2),(8.9,5.9,1.95),umber)
    cub(root,(0,-3.33,15.2),(2.4,.85,2.12),edge)
    cub(root,(0,-3.76,15.2),(1.27,.14,1.1),umber)
    cub(root,(-3.23,-3.12,14.4),(2.4,1.26,2.9),leather)
    cub(root,(-3.23,-3.84,14.87),(1,.19,.77),brass)
    cub(root,(0,-.23,23.43),(9.4,6.32,2.6),primary if w or r else deep)
    cub(root,(0,-3.66,22.94),(7.1,1.26,1.74),primary if w or r else lining)
    cub(root,(0,-3.8,21.32),(4.2,.83,1.54),primary if w or r else brass)
    cub(root,(0,-4.26,20.49),(2.35,.67,2.35),edge,(0,45,0))
    cub(root,(0,-4.66,20.49),(1.22,.19,1.22),ink if m or p else deep,(0,45,0))
    # Наплечники, рукава, перчатки и кисти.
    for s in (-1,1):
        forward = 24 if (s==1 and not r) else 12
        if w:
            forward = 28 if s==1 else 17
        if (m and s<0) or (r and s>0):
            forward = 44
        arm = rig('arm',(s*6.37,0,23.25),(-forward,-s*(12 if s<0 else 8),0),root)
        cub(arm,(0,0,-5.27),(4,4,12),dark if w else deep)
        cub(arm,(0,.07,-.97),(5.5,5.69,3.86),iron if w else primary)
        cub(arm,(0,.07,.63),(5.62,5.78,.76),steel if w else lining)
        cub(arm,(0,.07,-2.72),(5.63,5.78,.94),brass if w or p else lining)
        cub(arm,(0,-.21,-7.2),(4.32,4.51,3.82),iron if w else leather if r else primary)
        for z in (-5.85,-8.62):
            cub(arm,(0,-.21,z),(4.53,4.6,.76),brass if w or p else dark if r else lining)
        cub(arm,(0,-.33,-10.07),(4,4.28,3.1),dark if w else umber)
        cub(arm,(-s*1.6,-2.3,-9.6),(1.57,1.7,1.7),iron if w else leather)
        if s==1 and w:
            model('citadel_shield', arm, (.53,-3.4,-9.65), (16,-3,19), .505)
        if s==-1 and w:
            model('sword_shield', arm, (-.7,-1.7,-10.3), (0,-66,12), .563,(6,6))
        if s==-1 and r:
            model('short_bow',arm,(-1,-3.13,-9.2), (9,-12,-12),.565,(18,18))
        if s==1 and r:
            model('dagger',arm,(1.55,-2.6,-9.5),(24,-1,5),.405,(7,7))
        if s==1 and m:
            model('staff',arm,(.7,-1.1,-12.1),(22,-34,18),.703,(5,5))
        if s==-1 and p:
            model('wand',arm,(-2.01,-2.3,-11),(0,-58,6),.607,(6,6))
        if s==1 and p:
            book = rig('tome',(.63,-3.01,-9.35),(7,-17,0),arm)
            cub(book,(0,0,0),(6,2.3,7.3),umber)
            cub(book,(.32,0,0),(5.89,1.7,6.76),lining)
            cub(book,(0,-1.21,0),(5.77,.16,7.1),'~5b2433')
            cub(book,(0,-1.34,.04),(1.08,.24,4.76),edge)
            cub(book,(0,-1.34,.65),(3.4,.26,1.04),edge)
            for x in (-2.32,2.32):
                for z in (-3,3):
                    cub(book,(x,-1.4,z),(.88,.29,.88),brass)
    # Маски и головные уборы остаются читаемыми в маленькой карточке.
    head = rig('head',(0,0,24), (0,0,{'warrior':-8,'ranger':-13,'mage':12,'priest':9}[job]),root)
    cub(head,(0,0,4),(8,8,8),coal)
    cub(head,(0,-4,4),(7.6,.48,6.9),'~201a26')
    for s in (-1,1):
        cub(head,(s*2.05,-4.3,3.75),(1.84,.18,.87),ink)
    if w:
        cub(head,(0,0,6.78),(9.5,9.44,4.1),iron)
        cub(head,(0,0,8.7),(8.24,8.21,1.5),steel)
        cub(head,(0,0,5.4),(9.86,9.88,1.04),brass)
        cub(head,(0,-4.96,4.49),(1.17,.54,8.23),steel)
        cub(head,(0,-5.25,6.17),(1.28,.27,1.19),edge)
        cub(head,(0,-4.32,1.54),(8.37,1.27,2.88),iron)
        for x in (-2.62,-1.38,1.38,2.62):
            cub(head,(x,-5.04,1.62),(.59,.24,2.22),dark)
        for s in (-1,1):
            cub(head,(s*4.11,.22,2.22),(1.48,8.87,5.1),iron)
            cub(head,(s*4.14,-4.6,3.55),(1.55,1,2.24),dark)
        for i,(y,z,h) in enumerate([(-2.3,9.4,1.65),(-.42,10.07,3.2),(1.55,10.1,4.4),
                                       (3.67,10,3.4),(5.7,8.82,3.32),(7.72,7.61,2.24)]):
            cub(head,(0,y,z),(1.82,2.22,h),lining if i<3 else primary)
    else:
        cub(head,(0,.54,7.7),(9.96,10.68,2.61),primary)
        cub(head,(0,.99,8.94),(7.99,8.54,1.08),lining if p else primary)
        cub(head,(0,-4.7,6.6),(8.34,1.42,1.18),lining if r else brass)
        cub(head,(0,-4.9,5.89),(3.69,1.39,1),primary if r else edge)
        for s in (-1,1):
            cub(head,(s*4.32,.27,3.2),(1.89,10.12,7.89),primary)
            cub(head,(s*4.15,-4.64,2.25),(1.88,1.76,6.75),deep if m else primary)
            cub(head,(s*4.67,-4.9,4.63),(1.37,1.87,2.87),lining)
        cub(head,(0,-4.58,1.17),(7.37,1.37,2.63),primary if m else deep)
        if r:
            cub(head,(0,-5.05,1.75),(6.34,1.37,1.52),primary)
            cub(head,(0,-5.58,2.04),(3.94,.5,1.3),lining)
            cub(head,(0,-5.6,6.34),(1.69,.35,1.69),brass,(0,45,0))
            # Колчан со ступенчатым оперением.
            bag = rig('quiver',(4.62,3.35,22.41),(0,17,0),root)
            cub(bag,(0,0,0),(4.28,3.4,14),leather)
            cub(bag,(0,0,6),(4.6,3.57,1),brass)
            for i in range(3):
                x,h = (i-1)*1.58, 12.6 - i%2*1.59
                cub(bag,(x,0,h-4.9),(.53,.53,10.39),brass)
                cub(bag,(x,0,h-.68),(1.25,1.51,3.43),'~e6cca1')
                cub(bag,(x,0,h-.6),(1.29,1.6,.88),primary)
        if m:
            cub(head,(0,.29,8.4),(14.6,13.89,1.25),deep,(0,4,0))
            cub(head,(0,.29,8.88),(14,13.21,.69),lining,(0,4,0))
            cub(head,(0,.87,10.2),(8.53,8.46,2.65),primary)
            cub(head,(0,.85,9.63),(9.09,9,1.08),brass)
            cub(head,(-.7,1.19,12),(6.53,6.33,2.24),primary)
            cub(head,(-2.02,1.57,13.8),(4.47,4.47,2),primary)
            cub(head,(-3.6,2,15),(3.07,2.58,1.49),lining)
            cub(head,(0,-5.81,6.02),(1.36,.47,1.36),ink,(0,45,0))
            cub(root,(-10.64,-8.33,21.13),(2.94,2.94,2.94),'*81bcff',(33,41,20))
            for x,y,z in [(-12,-7,25),(-9,-7,24),(-13,-9,19.5)]:
                cub(root,(x,y,z),(.84,.84,.84),'*ab90fb',(10,45,0))
        if p:
            cub(head,(0,-4.64,1.14),(5.74,1.37,2.91),brass)
            cub(head,(0,-5,2.88),(1.38,.88,6.33),edge)
            for s in (-1,1):
                cub(head,(s*3,-4.5,8.07),(1.39,1.6,4.01),edge)
                cub(head,(s*2.07,-5.26,1.47),(.89,.64,2.69),dark)
                cub(head,(s*4.73,-3.44,8.8),(1.69,2.08,5.39),brass)
            cub(head,(0,-5.38,8.81),(1.72,1.2,6.89),edge)
            cub(head,(0,-6,6.45),(2.2,.82,2.2),deep,(0,45,0))
            cub(head,(0,-6.6,6.45),(1.14,.47,1.14),ink,(0,45,0))
    return root
def booth():
    # Диорама витрины для макета. В центре исходная фигура из пакета B.
    actor = npc()
    pine, walnut, oak = '~825737', '~46281e', '~69412d'
    plum, red = '~521f35','~832d39'
    metal, band = '+41404a','+645456'
    def plank(x,y,z,dx,dy,dz,finish=oak,angle=(0,0,0)):
        return cub(actor,(x,y,z),(dx,dy,dz),finish,angle,edge=.069)
    for s in (-1,1):
        for i in range(5):
            plank(s*(9.28+i*1.83), .5, 4.77,1.81,10.22,8.48,[pine,oak,walnut,oak,pine][i])
        for z in (.7,8.6):
            plank(13*s,.5,z,10.02,10.85,1.38,walnut)
            plank(13*s,-4.88,z,10.17,.54,1.57,oak)
            for x in (9.5,16.9):
                plank(x*s,-5.27,z,.61,.41,.61,metal)
        for y in (10,):
            plank(s*16,y,19,2.52,2.54,38,walnut)
            plank(s*16,y,21,2.81,2.81,2,band)
            plank(s*16,y,31,2.88,2.88,2,band)
            plank(s*13.9,y,31,1.66,1.6,9,oak,(0,-s*44,0))
    # Две связки груза и оружие за прилавком.
    for j in range(4):
        plank(13, 7.72, 10.1+j*1.55,9+j%2,5.51,1.52,[plum,oak,'~314c4e','~556a72'][j])
        plank(13, 4.87, 10.1+j*1.55,2,.41,1.52,leather)
    for i,key in enumerate(('sword_shield','battle_axe','greatsword')):
        model(key,actor,(-17+i*3,2+i%2,8.7),(1,-54+i*8,1),.43+i*.045,(5,5))
    # Тёмный навес и две подвески с одним фонарём.
    plank(0,9,35,37,2.8,2.33,walnut)
    for i in range(-4,5):
        tone = plum if i%2 else red
        plank(i*4.32,7,37.57,4.35,12.58,1.3,tone,(21,0,0))
        hanging = 4 if abs(i)>2 else 1.8
        plank(i*4.32,1,35.42-hanging/2,4.35,1.12,hanging,tone)
        plank(i*4.32,1,35.61-hanging,4.37,1.19,.54,brass)
    for z in (29.5,28.2,26.9,25.6):
        plank(-14,-.27,z,.67,.67,1.33,band)
    for z in (19.8,24.36):
        plank(-14,-.27,z,4.67,4.67,.88,metal)
    plank(-14,-.27,25.15,3.54,3.54,.87,brass)
    plank(-14,-.27,22.17,3.75,3.75,4.31,'*ffc567')
    for s in (-1,1):
        for t in (-1,1):
            plank(-14+1.79*s,-.27+1.79*t,22,.55,.55,4.37,band)
    lamp('Фонарь',(-11,-1,22.3),(-1,5,17),1900,5,(1.,.34,.075))
    # Пузырьки без игровых подписей, стопка книг и монеты.
    for x,y,z,tone in [(12,1.2,9.33,'~388880'),(15,1,9.4,'~a64736'),(14,-2.,9.33,'~507795')]:
        plank(x,y,z+1.51,2.64,2.59,2.83,tone)
        plank(x,y,z+3.15,1.44,1.41,1.34,tone)
        plank(x,y,z+3.93,1.81,1.81,.51,brass)
        plank(x,y,z+4.39,1.22,1.23,.57,pine)
        plank(x-.51,y-1.36,z+1.76,.46,.15,1.,'~abccc1')
    for k in range(3):
        plank(-13,-1,10+k*1.48,6.32,5,1.39,[plum,walnut,'~225558'][k],(0,0,2-k*3))
        plank(-13,-3.47,10+k*1.48,5.83,.42,.71,'~dcb27c')
    for k in range(5):
        plank(6,-2,10.75+k*.46,1.75,1.81,.46,edge,(0,0,15*k))
    for k in range(2):
        plank(4.24,-3,10.75+k*.46,1.81,1.82,.46,brass,(0,0,7*k))
    light(True)
    camera((0,2.5,19.7),-16,9,48,1120,1120)

players = ['warrior','ranger','mage','priest']
wanted = args[2:] or players + ['stall','battle_axe','sword_shield','short_bow','dagger','wand','staff','merchant','arbalest','swift_bow']
for name in wanted:
    if name in players:
        actor = champion(name)
        light()
        camera((1.1 if name=='ranger' else 0,0,19.5), -22 if name in ('warrior','ranger') else 22, 10, 44.4, 828, 828)
    elif name == 'stall':
        booth()
    elif name == 'merchant':
        actor = npc()
        light(True)
        camera((0,2,15), -21, 11, 38, 720, 880)
    else:
        model(name)
        light()
        camera((0,0,0), -24, 21, 36, 512, 512)
    render(name)
