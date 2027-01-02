"""Persistent headless Blender 5.2 LTS batch builder & 4-view EEVEE renderer for FASHION-R02.

Builds compressed editable art/fashion/sources/<id>.blend with packed 128x128 Closest pixel atlas,
runs real bmesh QA (degen faces, neg scale, UV bounds), and renders 4 crisp views (front/side/back/3-4)
plus optional 4-class C-R05 fitting views for the 24 priority items.
"""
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
BLEND_DIR = ROOT / "art/fashion/sources"
TMP_OUT = ROOT / ".tools/fashion/tmp_renders"
IDX_PATH = ROOT / "docs/fashion/draft_index.json"
QA_OUT = ROOT / ".tools/fashion/qa_batch.json"
C_REF = Path(r"C:\Users\lovea.DESKTOP-8D16NAC\.gemini\antigravity\scratch\roguelite-minecraft-cosmetics\.tools\cosmetics\c_ref")

SIDES = ("north", "south", "east", "west", "up", "down")
CLASSES = ("warrior", "ranger", "mage", "priest")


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


def make_tex_mat(name, tex_path: Path, pack: bool = True, rough: float = 0.72, metal: float = 0.08):
    mat = bpy.data.materials.new(name)
    tree = mat.node_tree
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    img = bpy.data.images.load(str(tex_path), check_existing=True)
    img.colorspace_settings.name = "sRGB"
    if pack:
        img.pack()
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    tex.extension = "CLIP"
    tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    tree.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    mat.surface_render_method = "DITHERED"
    return mat


def make_solid_mat(name, rgba, rough=0.85):
    mat = bpy.data.materials.new(name)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    return mat


def load_rig(fig_data, mat, coll, root_name, offset=(0, 0, 0)):
    axes = bpy.data.objects.new(root_name, None)
    axes.rotation_euler.x = math.pi / 2
    axes.location = (offset[0], -offset[2], offset[1])
    coll.objects.link(axes)
    objs = {}
    for name, node in fig_data["nodes"].items():
        mesh = build_mesh(f"{root_name}_{name}", node["boxes"], mat, fig_data["atlas"])
        obj = bpy.data.objects.new(f"{root_name}__{name}", mesh)
        obj.parent = objs.get(node["parent"], axes)
        obj.location = node["offset"]
        obj.rotation_euler = rad(node["rotation"])
        objs[name] = obj
        coll.objects.link(obj)
    return axes, objs


def add_mannequin(coll, root_name="REF_Mannequin_Root", tint=(0.42, 0.44, 0.48), width_scale=1.0, height_scale=1.0):
    head_mat = make_solid_mat(f"{root_name}_Head", (min(1.0, tint[0] + 0.08), min(1.0, tint[1] + 0.08), min(1.0, tint[2] + 0.08), 1.0), rough=0.88)
    torso_mat = make_solid_mat(f"{root_name}_Torso", (tint[0], tint[1], tint[2], 1.0), rough=0.88)
    limb_mat = make_solid_mat(f"{root_name}_Limb", (tint[0] + 0.04, tint[1] + 0.04, tint[2] + 0.04, 1.0), rough=0.88)
    eye = make_solid_mat(f"{root_name}_Eye", (0.10, 0.12, 0.15, 1.0), rough=0.9)
    ws, hs = width_scale, height_scale
    parts = [
        ("head", (0, 0, 28 * hs), (8, 8, 8), head_mat),
        ("torso", (0, 0, 18 * hs), (8 * ws, 4, 12 * hs), torso_mat),
        ("arm_r", (-6 * ws, 0, 18 * hs), (4 * ws, 4, 12 * hs), limb_mat),
        ("arm_l", (6 * ws, 0, 18 * hs), (4 * ws, 4, 12 * hs), limb_mat),
        ("leg_r", (-2 * ws, 0, 6 * hs), (4 * ws, 4, 12 * hs), limb_mat),
        ("leg_l", (2 * ws, 0, 6 * hs), (4 * ws, 4, 12 * hs), limb_mat),
        # Subtle eye dots on front (Blender +Y = MC -Z) so orientation reads instantly
        ("eye_r", (-1.7, 4.08, 28.4 * hs), (1.3, 0.2, 0.7), eye),
        ("eye_l", (1.7, 4.08, 28.4 * hs), (1.3, 0.2, 0.7), eye),
    ]
    root = bpy.data.objects.new(root_name, None)
    coll.objects.link(root)
    for nm, loc, sz, mt in parts:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        o = bpy.context.active_object
        o.name = f"{root_name}_{nm}"
        o.scale = sz
        bpy.ops.object.transform_apply(scale=True)
        o.data.materials.append(mt)
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
        o.parent = root
    return root


def setup_studio(scene, width=320, height=360):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "None"
    except TypeError:
        pass
    scene.view_settings.exposure = 0.35
    scene.eevee.taa_render_samples = 8
    try:
        scene.eevee.use_raytracing = False
    except AttributeError:
        pass

    world = bpy.data.worlds.new("FashionStudio")
    scene.world = world
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.14, 0.16, 0.20, 1.0)
    bg.inputs["Strength"].default_value = 1.0

    ld = bpy.data.collections.new("LD_Studio")
    scene.collection.children.link(ld)
    bpy.ops.mesh.primitive_plane_add(size=400.0, location=(0, 0, 0))
    fl = bpy.context.active_object
    fl.name = "StudioFloor"
    for c in list(fl.users_collection):
        c.objects.unlink(fl)
    ld.objects.link(fl)
    fl.data.materials.append(make_solid_mat("FloorMat", (0.18, 0.20, 0.24, 1.0), rough=0.92))

    def add_area(name, loc, target, power, size, col):
        ldata = bpy.data.lights.new(name, type="AREA")
        ldata.energy = power
        ldata.size = size
        ldata.color = col
        lo = bpy.data.objects.new(name, ldata)
        lo.location = loc
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        ld.objects.link(lo)

    # Balanced bright fashion studio (front is Blender +Y!)
    add_area("Key", (-40, 56, 56), (0, 0, 18), 76000, 38, (1.0, 0.96, 0.90))
    add_area("Fill", (52, 40, 32), (0, 0, 16), 34000, 44, (0.86, 0.92, 1.0))
    add_area("Rim", (14, -56, 46), (0, 0, 20), 62000, 34, (0.82, 0.94, 1.0))
    add_area("BackFill", (-28, -50, 20), (0, 0, 12), 26000, 32, (0.98, 0.92, 0.86))

    cdata = bpy.data.cameras.new("Cam")
    cdata.lens = 52
    cam = bpy.data.objects.new("Cam", cdata)
    ld.objects.link(cam)
    scene.camera = cam
    return cam


def aim(cam, loc, target, lens=52):
    cam.data.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def run_qa(objs):
    degen, tris, neg, bad_uv = 0, 0, 0, 0
    for o in objs.values():
        if o.type != "MESH" or not o.data:
            continue
        if any(s <= 0 for s in o.scale):
            neg += 1
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            if f.calc_area() < 1e-6:
                degen += 1
            tris += len(f.verts) - 2
        bm.free()
        uv = o.data.uv_layers.active
        if uv:
            for d in uv.data:
                if not (-0.001 <= d.uv.x <= 1.001 and -0.001 <= d.uv.y <= 1.001):
                    bad_uv += 1
    return {"tris": tris, "degen_faces": degen, "neg_scale": neg, "bad_uv": bad_uv}


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    batch = "priority"
    do_classes = "--classes" in args
    if "--batch" in args:
        batch = args[args.index("--batch") + 1]

    idx = json.loads(IDX_PATH.read_bytes())
    models = list(idx["models"].values())
    if batch == "priority":
        sel = [m for m in models if m["priority_3d"]]
    elif batch == "all":
        sel = models
    else:
        sel = [m for m in models if m["code"].startswith(batch + "-")]

    BLEND_DIR.mkdir(parents=True, exist_ok=True)
    TMP_OUT.mkdir(parents=True, exist_ok=True)
    qa_res = json.loads(QA_OUT.read_bytes()) if QA_OUT.exists() else {}

    for m in sel:
        aid = m["id"]
        if "--skip-existing" in args and (BLEND_DIR / f"{aid}.blend").exists() and (ROOT / "docs/handoff/fashion/renders" / f"{aid}.webp").exists():
            continue
        cat = m["category"]
        fig = json.loads((RES / f"figures/fashion/{aid}.json").read_bytes())
        tex_p = RES / f"textures/entity/fashion/{aid}.png"

        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.filepaths.save_version = 0
        scene = bpy.context.scene
        cam = setup_studio(scene, 320, 360)

        col_gar = bpy.data.collections.new(f"SM_{aid}")
        col_ref = bpy.data.collections.new("REF_Mannequin")
        scene.collection.children.link(col_gar)
        scene.collection.children.link(col_ref)

        gmat = make_tex_mat(f"M_{aid}", tex_p, pack=True, rough=0.68, metal=0.10)
        g_axes, g_objs = load_rig(fig, gmat, col_gar, aid)
        ref_root = add_mannequin(col_ref)

        qa = run_qa(g_objs)
        qa_res[aid] = qa

        # Camera framing tuned per category (front is +Y!)
        if cat == "footwear":
            tgt = Vector((0, 0, 7.5))
            dist = 42.0
            zcam = 14.0
        elif cat in ("headwear", "face_neck"):
            tgt = Vector((0, 0, 26.5))
            dist = 40.0
            zcam = 29.0
        else:
            tgt = Vector((0, 0, 16.5))
            dist = 72.0
            zcam = 24.0

        aim(cam, (dist * 0.56, dist * 0.82, zcam), tgt, lens=52)
        bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_DIR / f"{aid}.blend"), compress=True)

        views = [
            ("f", (0.0, dist, zcam)),
            ("s", (dist, 0.0, zcam)),
            ("b", (0.0, -dist, zcam)),
            ("q", (-dist * 0.58, dist * 0.80, zcam + 3.0)),
        ]
        for suf, loc in views:
            aim(cam, loc, tgt, lens=52)
            scene.render.filepath = str(TMP_OUT / f"{aid}_{suf}.png")
            bpy.ops.render.render(write_still=True)

        # Optional 4 blank class-proportion mannequin fitting renders (NO armor, weapons, hats, or robes!)
        if do_classes and m["priority_3d"]:
            col_ref.hide_render = True
            archetypes = [
                ("warrior", (0.44, 0.47, 0.52), 1.06, 1.02),
                ("ranger",  (0.41, 0.46, 0.42), 0.96, 1.00),
                ("mage",    (0.44, 0.42, 0.49), 0.93, 1.03),
                ("priest",  (0.50, 0.48, 0.43), 1.00, 1.01),
            ]
            for ci, (hero, tint, ws, hs) in enumerate(archetypes):
                col_h = bpy.data.collections.new(f"BLANK_{hero}")
                scene.collection.children.link(col_h)
                add_mannequin(col_h, f"BLANK_{hero}_Root", tint=tint, width_scale=ws, height_scale=hs)
                off = fig["class_offsets"].get(hero, [0, 0, 0])
                g_axes.location = (off[0], -off[2], off[1])
                aim(cam, (-dist * 0.55, dist * 0.84, zcam + 3.0), tgt, lens=50)
                scene.render.filepath = str(TMP_OUT / f"{aid}_cls_{ci}.png")
                bpy.ops.render.render(write_still=True)
                for ob in list(col_h.objects):
                    bpy.data.objects.remove(ob, do_unlink=True)
                bpy.data.collections.remove(col_h)
            col_ref.hide_render = False
            g_axes.location = (0, 0, 0)

        print(f"BLENDER DONE {aid:28s} tris={qa['tris']:4d} degen={qa['degen_faces']} bad_uv={qa['bad_uv']}")

    QA_OUT.write_text(json.dumps(qa_res, indent=2) + "\n", encoding="utf-8")
    print(f"BATCH {batch} COMPLETE: {len(sel)} models saved & rendered")


if __name__ == "__main__":
    main()
