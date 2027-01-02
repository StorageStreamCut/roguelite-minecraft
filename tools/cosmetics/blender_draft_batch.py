"""Persistent Blender 5.2 LTS batch builder & 4-view EEVEE renderer for COSMETICS-3D-DRAFT (46 assets)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Euler, Vector

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "src/main/resources/assets/lastcitadel"
BLEND_DIR = ROOT / "art/cosmetics/drafts"
TMP_OUT = ROOT / ".tools/cosmetics_drafts/tmp"
MAN_PATH = ROOT / "docs/cosmetics/draft_manifest.json"
SIDES = ("north", "south", "east", "west", "up", "down")


def rad(deg):
    return tuple(map(math.radians, deg))


def build_mesh(name, boxes, material, size):
    if not boxes:
        return None
    verts, faces, uvs = [], [], []
    for box in boxes:
        center = Vector(box["center"])
        local = Euler(rad(box["rotation"]), "XYZ").to_matrix()
        a, b, c = [local.col[i] * length * 0.5 for i, length in enumerate(box["size"])]
        planes = [(-c, a, -b), (c, -a, -b), (a, c, -b), (-a, -c, -b), (b, a, -c), (-b, a, c)]
        for face, (n, u, v) in zip(SIDES, planes):
            st = len(verts)
            l, t, r, h = box["uv"][face]
            verts.extend(center + n + i * u + j * v for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)])
            faces.append(tuple(range(st, st + 4)))
            uvs.extend([(l, t), (r, t), (r, h), (l, h)])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    layer = mesh.uv_layers.new()
    for loop, (u, v) in zip(layer.data, uvs):
        loop.uv = (u / size[0], 1.0 - v / size[1])
    mesh.update()
    return mesh


def make_mat(name, tex_p: Path, em_p: Path | None = None, alpha_clip: bool = False):
    mat = bpy.data.materials.new(name)
    tree = mat.node_tree
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.65
    img = bpy.data.images.load(str(tex_p), check_existing=True)
    img.colorspace_settings.name = "sRGB"
    img.pack()
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    tex.extension = "CLIP"
    tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    tree.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if em_p and em_p.exists():
        ei = bpy.data.images.load(str(em_p), check_existing=True)
        ei.colorspace_settings.name = "sRGB"
        ei.pack()
        et = tree.nodes.new("ShaderNodeTexImage")
        et.image = ei
        et.interpolation = "Closest"
        tree.links.new(et.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.6
    mat.surface_render_method = "DITHERED"
    return mat


def make_solid(name, rgba):
    mat = bpy.data.materials.new(name)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.9
    return mat


def add_mannequin(coll):
    head_mat = make_solid("REF_Head", (0.48, 0.50, 0.55, 1.0))
    torso_mat = make_solid("REF_Torso", (0.40, 0.42, 0.47, 1.0))
    limb_mat = make_solid("REF_Limb", (0.44, 0.46, 0.51, 1.0))
    eye_mat = make_solid("REF_Eye", (0.10, 0.12, 0.15, 1.0))
    root = bpy.data.objects.new("REF_Mannequin", None)
    coll.objects.link(root)
    for nm, loc, sz, mt in [
        ("head", (0, 0, 28), (8, 8, 8), head_mat), ("torso", (0, 0, 18), (8, 4, 12), torso_mat),
        ("arm_r", (-6, 0, 18), (4, 4, 12), limb_mat), ("arm_l", (6, 0, 18), (4, 4, 12), limb_mat),
        ("leg_r", (-2, 0, 6), (4, 4, 12), limb_mat), ("leg_l", (2, 0, 6), (4, 4, 12), limb_mat),
        ("eye_r", (-1.7, 4.08, 28.4), (1.3, 0.2, 0.7), eye_mat), ("eye_l", (1.7, 4.08, 28.4), (1.3, 0.2, 0.7), eye_mat),
    ]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        o = bpy.context.active_object
        o.name = f"REF_{nm}"
        o.scale = sz
        bpy.ops.object.transform_apply(scale=True)
        o.data.materials.append(mt)
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
        o.parent = root


def setup_studio(scene):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 320
    scene.render.resolution_y = 360
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.35
    scene.eevee.taa_render_samples = 8
    try:
        scene.eevee.use_raytracing = False
    except AttributeError:
        pass
    w = bpy.data.worlds.new("W")
    scene.world = w
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.09, 0.11, 0.14, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    ld = bpy.data.collections.new("LD")
    scene.collection.children.link(ld)
    bpy.ops.mesh.primitive_plane_add(size=400.0, location=(0, 0, 0))
    fl = bpy.context.active_object
    for c in list(fl.users_collection):
        c.objects.unlink(fl)
    ld.objects.link(fl)
    fl.data.materials.append(make_solid("Floor", (0.14, 0.16, 0.20, 1.0)))
    for nm, loc, tgt, pwr, col in [
        ("Key", (-40, 56, 56), (0, 0, 18), 72000, (1.0, 0.94, 0.86)),
        ("Fill", (52, 36, 30), (0, 0, 16), 32000, (0.78, 0.88, 1.0)),
        ("Rim", (14, -56, 48), (0, 0, 20), 60000, (0.64, 0.90, 0.94)),
    ]:
        l = bpy.data.lights.new(nm, type="AREA")
        l.energy, l.size, l.color = pwr, 36, col
        lo = bpy.data.objects.new(nm, l)
        lo.location = loc
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        ld.objects.link(lo)
    cd = bpy.data.cameras.new("Cam")
    cd.lens = 52
    cam = bpy.data.objects.new("Cam", cd)
    ld.objects.link(cam)
    scene.camera = cam
    return cam


def aim(cam, loc, tgt):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    batch = args[args.index("--batch") + 1] if "--batch" in args else "all"
    man = json.loads(MAN_PATH.read_bytes())
    BLEND_DIR.mkdir(parents=True, exist_ok=True)
    TMP_OUT.mkdir(parents=True, exist_ok=True)
    sel = [a for a in man["assets"].values() if batch == "all" or a["batch"] == batch]

    for a in sel:
        aid = a["id"]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.filepaths.save_version = 0
        scene = bpy.context.scene
        cam = setup_studio(scene)
        cg = bpy.data.collections.new(f"SM_{aid}")
        cr = bpy.data.collections.new("REF")
        scene.collection.children.link(cg)
        scene.collection.children.link(cr)
        add_mannequin(cr)
        # Hide standing mannequin for standalone crouching pose figurine & elevate view for ground trails!
        if aid == "lost_seal_stamp":
            cr.hide_render = True
            cr.hide_viewport = True

        if "figure_json" in a["files"]:
            fig = json.loads((ROOT / a["files"]["figure_json"]).read_bytes())
            tex_p = ROOT / a["files"]["texture"]
            em_p = tex_p.with_name(f"{aid}_emissive.png")
            mat = make_mat(f"M_{aid}", tex_p, em_p if em_p.exists() else None)
            axes = bpy.data.objects.new(aid, None)
            axes.rotation_euler.x = math.pi / 2
            cg.objects.link(axes)
            objs = {}
            for nm, nd in fig["nodes"].items():
                mesh = build_mesh(f"{aid}_{nm}", nd["boxes"], mat, fig["atlas"])
                o = bpy.data.objects.new(f"{aid}__{nm}", mesh)
                o.parent = objs.get(nd["parent"], axes)
                o.location = nd["offset"]
                o.rotation_euler = rad(nd["rotation"])
                objs[nm] = o
                cg.objects.link(o)
            dist = 46 if a["category"] in ("masks",) else (48 if a["category"] == "trails" else 74)
            zcam = 28 if a["category"] in ("masks", "trails") else 26
            tgt = Vector((0, 0, 27)) if a["category"] == "masks" else (Vector((0, -6, 2)) if a["category"] == "trails" else Vector((0, 0, 18)))
            if aid == "lost_seal_stamp":
                dist, zcam, tgt = 62, 24, Vector((0, 0, 14))
        else:
            # Ground decal quad or particle billboard cards!
            tex_p = ROOT / a["files"]["texture"]
            mat = make_mat(f"M_{aid}", tex_p)
            if a["medium"] == "decal_draft":
                bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0, -10.0, 0.25))
                o = bpy.context.active_object
                o.name = f"{aid}_decal"
                o.data.materials.append(mat)
                for c in list(o.users_collection):
                    c.objects.unlink(o)
                cg.objects.link(o)
                dist, zcam, tgt = 40, 34, Vector((0, -10, 0.5))
            else:
                for k, (lx, ly, lz) in enumerate([(-6, -12, 8), (4, -18, 13), (0, -24, 10)]):
                    bpy.ops.mesh.primitive_plane_add(size=7.0, location=(lx, ly, lz), rotation=(math.pi / 2, 0, 0))
                    o = bpy.context.active_object
                    o.name = f"{aid}_sprite_{k}"
                    # map UV to sprite quadrant
                    uvl = o.data.uv_layers.active
                    u0, v0 = (k % 2) * 0.5, (k // 2) * 0.5
                    for loop, (du, dv) in zip(uvl.data, [(0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5)]):
                        loop.uv = (u0 + du, 1.0 - (v0 + dv))
                    o.data.materials.append(mat)
                    for c in list(o.users_collection):
                        c.objects.unlink(o)
                    cg.objects.link(o)
                dist, zcam, tgt = 50, 26, Vector((0, -14, 9))

        bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_DIR / f"{aid}.blend"), compress=True)
        if a["medium"] == "particle_draft":
            shots = [("f", (-24, -46, 20)), ("s", (36, -16, 20)), ("b", (0, -54, 22)), ("q", (28, -36, 32))]
        elif a["category"] == "trails":
            shots = [
                ("f", (0, -dist, zcam + 4)),   # rear-high view unobstructed!
                ("s", (dist, -8, zcam)),
                ("b", (-dist, -8, zcam)),
                ("q", (0, -10, 42)),           # top-down!
            ]
        elif a["category"] in ("cloaks", "wings_back"):
            shots = [("f", (0, dist, zcam)), ("s", (dist, 0, zcam)), ("b", (0, -dist, zcam)), ("q", (-dist * 0.58, -dist * 0.80, zcam + 4))]
        else:
            shots = [("f", (0, dist, zcam)), ("s", (dist, 0, zcam)), ("b", (0, -dist, zcam)), ("q", (-dist * 0.58, dist * 0.80, zcam + 2))]
        for suf, loc in shots:
            aim(cam, loc, tgt)
            scene.render.filepath = str(TMP_OUT / f"{aid}_{suf}.png")
            bpy.ops.render.render(write_still=True)
        print(f"COSMETIC BLENDER DONE {aid} ({a['medium']})")


if __name__ == "__main__":
    main()
