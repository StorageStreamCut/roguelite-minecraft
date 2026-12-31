"""Blender --background --factory-startup --python tools/classes/studio.py"""

import bpy, json, math
from mathutils import Vector, Euler
from pathlib import Path

root = Path(__file__).resolve().parents[2]
assets = root / "src/main/resources/assets/lastcitadel"


def radians(a):
    return tuple(map(math.radians, a))


for src in sorted((assets / "figures/classes").glob("*.json")):
    import sys

    if "--" in sys.argv and src.stem not in sys.argv[sys.argv.index("--") + 1 :]:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    data = json.loads(src.read_text())
    scene = bpy.context.scene
    image = bpy.data.images.load(str(assets / "textures/entity/classes" / f"{src.stem}.png"))
    image.pack()
    image.filepath = "//" + src.stem + ".png"
    mat = bpy.data.materials.new("Atlas")
    mat.use_nodes = True
    tree = mat.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Closest"
    tree.links.new(tex.outputs[0], tree.nodes.get("Principled BSDF").inputs["Base Color"])
    for pose in (
        ["presentation", "neutral", "stowed"] if src.stem == "warrior" else ["presentation", "neutral"]
    ):
        coll = bpy.data.collections.new(pose)
        scene.collection.children.link(coll)
        objects = {}
        coll.hide_render = coll.hide_viewport = pose != "presentation"
        for name, node in data["nodes"].items():
            verts = []
            faces = []
            coords = []
            for box in node["boxes"]:
                center = Vector(box["center"])
                matr = Euler(radians(box["rotation"])).to_matrix()
                a, b, c = [matr.col[i] * size / 2 for i, size in enumerate(box["size"])]
                for face, (n, u, v) in zip(
                    ("north", "south", "east", "west", "up", "down"),
                    [(-c, a, -b), (c, -a, -b), (a, c, -b), (-a, -c, -b), (b, a, -c), (-b, a, c)],
                ):
                    start = len(verts)
                    l, t, r, h = box["uv"][face]
                    verts.extend(
                        [center + n + u * i + v * j for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
                    )
                    faces.append(tuple(range(start, start + 4)))
                    coords.extend([(l, t), (r, t), (r, h), (l, h)])
            mesh = None
            if verts:
                mesh = bpy.data.meshes.new(name)
                mesh.from_pydata(verts, [], faces)
                mesh.materials.append(mat)
                layer = mesh.uv_layers.new()
                for loop, (u, v) in zip(layer.data, coords):
                    loop.uv = (u / data["atlas"][0], 1 - v / data["atlas"][1])
            obj = bpy.data.objects.new(name, mesh)
            objects[name] = obj
            coll.objects.link(obj)
            mount = data.get("mounts", {}).get(pose, {}).get(name, {})
            obj.parent = objects.get(mount.get("parent", node["parent"]))
            obj.location = mount.get("offset", node["offset"])
            obj.rotation_euler = radians(
                mount.get("rotation", data["poses"].get(pose, data["poses"]["neutral"])[name])
            )
            obj.empty_display_size = 0.5
            if name == "root":
                obj.rotation_euler = (
                    Euler((math.pi / 2, 0, 0)).to_matrix() @ obj.rotation_euler.to_matrix()
                ).to_euler()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.shading.color_type = "TEXTURE"
                space.overlay.show_overlays = False
                view = space.region_3d
                view.view_location = (0, 0, 17)
                view.view_distance = 53
                view.view_rotation = Euler((math.radians(84), 0, math.radians(166))).to_quaternion()
                view.view_perspective = "ORTHO"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(root / "art/classes" / f"{src.stem}.blend"), compress=True)
