"""Blender 4.3+, background only. Render the *exported* Java quads, atlas and pivots.

blender --background --factory-startup --python tools/props/studio.py -- [--size 720] [id ...]
"""
from argparse import ArgumentParser
import json
from math import radians
from pathlib import Path
import sys
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/lastcitadel"
ORDER = {
    "north": ("110","100","000","010"), "south": ("011","001","101","111"),
    "east": ("111","101","100","110"), "west": ("010","000","001","011"),
    "up": ("010","011","111","110"), "down": ("001","000","100","101")
}


def geometry(key, folder="props"):
    data = json.loads((ASSETS/"models/block"/folder/(key+".json")).read_text())
    points, quads, uv, slots = [], [], [], []
    for cube in data["elements"]:
        start, end = cube["from"], cube["to"]
        r = cube.get("rotation")
        if r:
            pivot = Vector(r["origin"])
            turn = Matrix.Rotation(radians(r["angle"]), 3, r["axis"].upper())
        for face, entry in cube["faces"].items():
            quads.append(tuple(range(len(points), len(points)+4)))
            for bits in ORDER[face]:
                v = Vector([(end if c == "1" else start)[i] for i,c in enumerate(bits)])
                if r:
                    v = pivot + turn @ (v-pivot)
                points.append(((v.x-8)/16, (8-v.z)/16, v.y/16))
            x1,y1,x2,y2 = (n/16 for n in entry["uv"])
            mapping = [(x1,1-y1),(x1,1-y2),(x2,1-y2),(x2,1-y1)]
            k = entry.get("rotation",0)//90
            uv.extend(mapping[k:]+mapping[:k])
            slots.append(int("neoforge_data" in cube))
    mesh = bpy.data.meshes.new(key)
    mesh.from_pydata(points,[],quads)
    mesh.update()
    layer = mesh.uv_layers.new()
    for loop, coords in zip(layer.data,uv):
        loop.uv = coords
    image = bpy.data.images.load(str(ASSETS/"textures/block"/folder/(key+".png")))
    for lit in range(1+max(slots)):
        mat = bpy.data.materials.new(key+("_lit" if lit else ""))
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes,mat.node_tree.links
        tex = nodes.new("ShaderNodeTexImage")
        tex.image, tex.interpolation = image, "Closest"
        shader = nodes.get("Principled BSDF")
        shader.inputs["Roughness"].default_value = .86
        shader.inputs["Specular IOR Level"].default_value = .10
        links.new(tex.outputs["Color"],shader.inputs["Base Color"])
        if data.get("render_type") == "minecraft:translucent":
            links.new(tex.outputs["Alpha"],shader.inputs["Alpha"])
            links.new(tex.outputs["Color"],shader.inputs["Emission Color"])
            shader.inputs["Emission Strength"].default_value = .35
        if lit:
            links.new(tex.outputs["Color"],shader.inputs["Emission Color"])
            shader.inputs["Emission Strength"].default_value = 1.68
        mesh.materials.append(mat)
    for face,slot in zip(mesh.polygons,slots):
        face.material_index = slot
    return mesh


def object_at(name,data,xyz,look=None):
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = xyz
    if look:
        obj.rotation_euler = (Vector(look)-obj.location).to_track_quat("-Z","Y").to_euler()
    return obj


def lighting():
    for name,power,color,where,width in (
            ("Skylight",330,(1,.85,.68),(2.3,3.8,4.2),3.7),
            ("Fill",180,(.65,.79,1),(-3.2,1.9,2),3.0),
            ("Edge",360,(1,.75,.49),(-.86,-2.61,3.77),2.29)):
        data = bpy.data.lights.new(name,"AREA")
        data.color,data.energy,data.shape,data.size = color,power,"DISK",width
        object_at(name,data,where,(0,0,.53))


def render(scene,label,folder):
    scene.render.filepath = str(folder / (label+".png"))
    bpy.ops.render.render(write_still=True)


def portrait(scene,key,args):
    obj = object_at(key,geometry(key),(0,0,0))
    camera = scene.camera
    angle = {"tavern_sign":(-4.3,1.8,1.2), "armory_sign":(-4.3,1.8,1.2),
             "wall_lantern":(-3.7,2.7,1.67), "sword_rack":(-2,5,1.92),
             "polearm_rack":(-2.2,5,1.73), "crown_chandelier":(-2.55,5,2.31),
             "cross_chandelier":(-2.45,5,2.47), "bar_corner":(3,4,2.25),
             "supper_setting":(-2.6,4.4,5.75), "bar_stool":(-2.76,4,2.9),
             "gothic_chair":(-3.4,4.3,2.57), "wine_service":(-2.4,4,3.39)}.get(key,(-3,4.9,2.73))
    rot = (-Vector(angle)).to_track_quat("-Z","Y")
    pts = [rot.inverted() @ v.co for v in obj.data.vertices]
    bounds = [(min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3)]
    centre = rot @ Vector([(a+b)/2 for a,b in bounds])
    camera.location = centre + Vector(angle)
    camera.rotation_euler = rot.to_euler()
    camera.data.ortho_scale = max(b-a for a,b in bounds[:2])*1.14
    render(scene,key,args.out)
    bpy.data.objects.remove(obj,do_unlink=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("--out",type=Path,default=ROOT / "build/props")
    parser.add_argument("--size",type=int,default=720)
    parser.add_argument("--samples",type=int,default=16)
    parser.add_argument("keys",nargs="*")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    args.out.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.sample_clamp_indirect = 4
    scene.render.film_transparent = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = scene.render.resolution_y = args.size
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -.88
    scene.world = bpy.data.worlds.new("Soft box")
    scene.world.color = (.39,.45,.57)
    data = bpy.data.cameras.new("Product")
    data.type = "ORTHO"
    scene.camera = object_at("Product",data,(4,6,3))
    lighting()
    for key in args.keys or [e["id"].split(":")[1] for e in json.loads((ROOT/"art/props/catalog.json").read_text())]:
        portrait(scene,key,args)


if __name__ == "__main__":
    main()
