"""Import C-R05 rigs and NeoForge keys into editable Blender 5.2 timelines. Run from the repo root."""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Vector

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "art/motion"
RES = ROOT / "src/main/resources/assets/lastcitadel"
FPS = 60
CATALOG = json.loads((ART / "clips.json").read_bytes())
SIDES = ("north", "south", "east", "west", "up", "down")


def rad(degrees):
    return tuple(map(math.radians, degrees))


def build_mesh(name, boxes, material, size):
    if not boxes:
        return None
    vertices, faces, coords = [], [], []
    for box in boxes:
        center = Vector(box["center"])
        local = Euler(rad(box["rotation"]), "XYZ").to_matrix()
        a, b, c = [local.col[i] * length * .5 for i, length in enumerate(box["size"])]
        planes = [(-c, a, -b), (c, -a, -b), (a, c, -b), (-a, -c, -b), (b, a, -c), (-b, a, c)]
        for face, (n, u, v) in zip(SIDES, planes):
            start = len(vertices)
            l, t, r, h = box["uv"][face]
            vertices.extend(center + n + i*u + j*v for i, j in [(-1,-1), (1,-1), (1,1), (-1,1)])
            faces.append(tuple(range(start, start + 4)))
            coords.extend([(l, t), (r, t), (r, h), (l, h)])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(material)
    layer = mesh.uv_layers.new()
    for loop, (u, v) in zip(layer.data, coords):
        loop.uv = (u / size[0], 1 - v / size[1])
    return mesh


def atlas(hero):
    image = bpy.data.images.load(str(RES / f"textures/entity/classes/{hero}.png"))
    image.pack()
    image.filepath = "//" + hero + ".png"
    mat = bpy.data.materials.new("C-R04 · " + hero)
    mat.use_nodes = True
    tree = mat.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Closest"
    tree.links.new(tex.outputs["Color"], tree.nodes.get("Principled BSDF").inputs["Base Color"])
    return mat


def insert(obj, node, kind, value, frame):
    if kind == "rotation":
        prop = "rotation_euler"
        obj.rotation_euler = rad(Vector(node["rotation"]) + Vector(value))
    elif kind == "position":
        prop = "location"
        x, y, z = value
        obj.location = Vector(node["offset"]) + Vector((x, -y, z))
    else:
        prop = "scale"
        obj.scale = value
    obj.keyframe_insert(data_path=prop, frame=frame, group=obj.name)


def studio(hero):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    scene = bpy.context.scene
    scene.name = "LastCitadel · " + hero
    scene.render.fps = FPS
    scene.frame_start = 1
    model = json.loads((RES / f"figures/motion/{hero}.json").read_bytes())
    material = atlas(hero)
    coll = bpy.data.collections.new(hero + "  ·  C-R05")
    scene.collection.children.link(coll)
    axes = bpy.data.objects.new("Minecraft Y up", None)
    axes.rotation_euler.x = math.pi / 2
    coll.objects.link(axes)
    nodes = model["nodes"]
    objects = {}
    for name, node in nodes.items():
        mesh = build_mesh(name, node["boxes"], material, model["atlas"])
        obj = bpy.data.objects.new(name, mesh)
        obj.parent = objects.get(node["parent"], axes)
        obj.empty_display_size = .47
        obj.location = node["offset"]
        obj.rotation_euler = rad(node["rotation"])
        objects[name] = obj
        coll.objects.link(obj)
    frame = 1
    focus = None
    for clip, note in CATALOG[hero].items():
        data = json.loads((RES / f"neoforge/animations/entity/classes/{hero}/{clip}.json").read_bytes())
        scene.timeline_markers.new(clip + ("  +" if note["additive"] else ""), frame=round(frame))
        end = frame + data["length"] * FPS
        if clip == "sweep":
            focus = frame, end, frame + .56 * (end - frame)
        if clip == "draw":
            start_draw = frame
        if clip == "loose":
            focus = start_draw, end, frame
        channels = {(c["bone"], c["target"].split(":")[-1]): c["keyframes"] for c in data["animations"]}
        for name, obj in objects.items():
            for kind in ("rotation", "position", "scale"):
                if (name, kind) in channels:
                    for k in channels[name, kind]:
                        # Preserve the exporter’s sub-frame timing, including the draw → loose seam.
                        insert(obj, nodes[name], kind, k["target"], frame + k["timestamp"] * FPS)
                else:
                    value = [(.001 if name == "arrow" else 1) if kind == "scale" else 0] * 3
                    for t in (frame, end):
                        insert(obj, nodes[name], kind, value, t)
        # A shot is one continuous performance. No separator at the nock.
        frame = end if clip == "draw" else round(end) + 12
    scene.frame_end = math.ceil(end)
    if focus:
        start, stop, key = focus
        scene.use_preview_range = True
        scene.frame_preview_start = round(start)
        scene.frame_preview_end = math.floor(stop)
        scene.frame_set(math.floor(key), subframe=key - math.floor(key))
    else:
        scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.shading.color_type = "TEXTURE"
                space.overlay.show_overlays = False
                view = space.region_3d
                view.view_location = (0, 8 if focus else 0, 19 if hero == "warrior" else 18)
                view.view_distance = 95 if hero == "warrior" else 61
                orbit = {"warrior": 204, "ranger": 119}.get(hero, 166)
                view.view_rotation = Euler((math.radians(84), 0, math.radians(orbit))).to_quaternion()
                view.view_perspective = "ORTHO"
    bpy.ops.wm.save_as_mainfile(filepath=str(ART / f"{hero}.blend"), compress=True)
    print("C05", hero, len(objects), "pivots", len(scene.timeline_markers), "takes", end, "frames")


for key in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else CATALOG):
    studio(key)
