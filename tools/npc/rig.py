"""Blender 4.3+, background. Save an editable, bone-parented D-R01 triptych."""

import json
from math import radians
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "src/main/resources/assets/lastcitadel"
ORDER = ["guard", "innkeeper", "weaver"]
FACES = dict(
    north=(-3, 1, -2), south=(3, -1, -2), east=(1, 3, -2), west=(-1, -3, -2), up=(2, 1, -3), down=(-2, 1, 3)
)
C = Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0)))


def rotation(degrees):
    return Euler(tuple(map(radians, degrees)), "XYZ").to_matrix()


def mesh(part, node, atlas):
    verts, faces, coords = [], [], []
    for b in node["boxes"]:
        r = rotation(b["rotation"])
        indices = {}

        def axis(code, dims=b["size"]):
            v = Vector()
            v[abs(code) - 1] = (1 if code > 0 else -1) * dims[abs(code) - 1] / 2
            return v

        for side, axes in FACES.items():
            n, u, v = map(axis, axes)
            x, y, a, h = b["uv"][side]
            corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            if (C @ u).cross(C @ v).dot(C @ n) < 0:
                corners.reverse()
            quad = []
            for i, j in corners:
                local = n + i * u + j * v
                key = tuple(v > 0 for v in local)
                if key not in indices:
                    indices[key] = len(verts)
                    verts.append(C @ (Vector(b["center"]) + r @ local) / 16)
                quad.append(indices[key])
                coords.append(((a if i > 0 else x) / atlas[0], 1 - (h if j > 0 else y) / atlas[1]))
            faces.append(quad)
    data = bpy.data.meshes.new(part)
    data.from_pydata(verts, [], faces)
    data.update()
    uv = data.uv_layers.new(name="Tidewatch")
    for loop in data.loops:
        uv.data[loop.index].uv = coords[loop.vertex_index]
    return data


def build(key, position, material, model=None):
    if model is None:
        model = json.loads((RES / "figures/npc" / (key + ".json")).read_text())
    collection = bpy.data.collections.new(key)
    bpy.context.scene.collection.children.link(collection)
    arm = bpy.data.armatures.new(key)
    rig = bpy.data.objects.new(key, arm)
    collection.objects.link(rig)
    rig.location.x = position
    rig["resource"] = model["id"]
    arm.display_type = "STICK"
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, node in model["nodes"].items():
        bone = arm.edit_bones.new(name)
        parent = node["parent"]
        if parent:
            bone.parent = arm.edit_bones[parent]
        origin = bone.parent.head.copy() if parent else Vector()
        bone.head = origin + C @ Vector(node["offset"]) / 16
        bone.tail = bone.head + Vector((0, 0, 0.14 if name in ("head", "torso") else 0.065))
    bpy.ops.object.mode_set(mode="OBJECT")
    for name, node in model["nodes"].items():
        if not node["boxes"]:
            continue
        data = mesh(name, node, model["atlas"])
        data.materials.append(material)
        obj = bpy.data.objects.new(key + "." + name, data)
        collection.objects.link(obj)
        obj.parent, obj.parent_type, obj.parent_bone = rig, "BONE", name
        bind = arm.bones[name]
        obj.matrix_parent_inverse = (
            Matrix.Translation((0, -bind.length, 0))
            @ bind.matrix_local.inverted()
            @ Matrix.Translation(bind.head_local)
        )
    for name, angles in model["poses"]["presentation"].items():
        bone = rig.pose.bones[name]
        axes = bone.bone.matrix_local.to_3x3()
        bone.rotation_mode = "XYZ"
        bone.rotation_euler = (axes.inverted() @ C @ rotation(angles) @ C @ axes).to_euler()
    rig.hide_set(False)
    bpy.context.view_layer.update()


def studio(order, texture, file_name, distance, load=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = bpy.data.materials.new("Tidewatch | nearest")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(RES / "textures/entity/npc" / texture))
    tex.image.pack()
    tex.image.filepath = "//../../src/main/resources/assets/lastcitadel/textures/entity/npc/" + texture
    tex.interpolation = "Closest"
    tex.location = (-450, 300)
    mat.node_tree.links.new(tex.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    for i, key in enumerate(order):
        build(key, (i - (len(order) - 1) / 2) * 1.61, mat, load(key) if load else None)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.type = "SOLID"
            space.shading.color_type = "TEXTURE"
            space.shading.light = "FLAT"
            space.overlay.show_overlays = False
            view = space.region_3d
            view.view_perspective = "ORTHO"
            view.view_location = (0, 0, 1.14)
            view.view_rotation = Euler((radians(87), 0, 0)).to_quaternion()
            view.view_distance = distance
    bpy.context.scene.view_settings.view_transform = "Standard"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "art/npc" / file_name), compress=True)


if __name__ == "__main__":
    studio(ORDER, "tidewatch.png", "tidewatch.blend", 4.6)
