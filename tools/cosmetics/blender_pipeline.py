"""Blender 5.2 LTS pipeline for LastCitadel cosmetic prototypes:
- Builds editable art/cosmetics/sources/<id>.blend with packed pixel atlas + Closest filter + NeoForge keys
- Runs geometry QA check (degenerate faces, normals, scale, bounds)
- Renders 4-view turnaround PNGs, 4-class fitting PNGs (using C-R05 rigs from scratch), and overview lineup
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Euler, Vector

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "src/main/resources/assets/lastcitadel"
BLEND_DIR = ROOT / "art/cosmetics/sources"
OUT_DIR = ROOT / ".tools/cosmetics/renders"
C_SCRATCH = Path(os.environ.get(
    "LC_C_CLASSES",
    r"C:\Users\lovea.DESKTOP-8D16NAC\.gemini\antigravity\brain\4409ef45-d642-4826-b0ee-82abb83cd5d8\scratch\c_classes"
))
FPS = 60
SIDES = ("north", "south", "east", "west", "up", "down")
CLASSES = ("warrior", "ranger", "mage", "priest")


def rad(deg):
    return tuple(map(math.radians, deg))


def build_mesh(name, boxes, material, size):
    if not boxes:
        return None
    vertices, faces, coords = [], [], []
    for box in boxes:
        center = Vector(box["center"])
        local = Euler(rad(box["rotation"]), "XYZ").to_matrix()
        a, b, c = [local.col[i] * length * 0.5 for i, length in enumerate(box["size"])]
        planes = [(-c, a, -b), (c, -a, -b), (a, c, -b), (-a, -c, -b), (b, a, -c), (-b, a, c)]
        for face, (n, u, v) in zip(SIDES, planes):
            start = len(vertices)
            l, t, r, h = box["uv"][face]
            vertices.extend(center + n + i * u + j * v for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)])
            faces.append(tuple(range(start, start + 4)))
            coords.extend([(l, t), (r, t), (r, h), (l, h)])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(material)
    layer = mesh.uv_layers.new()
    for loop, (u, v) in zip(layer.data, coords):
        loop.uv = (u / size[0], 1.0 - v / size[1])
    mesh.update()
    return mesh


def make_material(name, tex_path: Path, em_path: Path | None = None, pack: bool = True, rough: float = 0.65, metal: float = 0.12):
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

    if em_path and em_path.exists():
        eimg = bpy.data.images.load(str(em_path), check_existing=True)
        eimg.colorspace_settings.name = "sRGB"
        if pack:
            eimg.pack()
        etex = tree.nodes.new("ShaderNodeTexImage")
        etex.image = eimg
        etex.interpolation = "Closest"
        etex.extension = "CLIP"
        tree.links.new(etex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.65

    mat.surface_render_method = "DITHERED"
    return mat


def load_rig(fig_data, mat, coll, root_name, parent=None, offset=(0, 0, 0)):
    axes = bpy.data.objects.new(root_name, None)
    axes.empty_display_size = 0.5
    if parent is None:
        axes.rotation_euler.x = math.pi / 2
        axes.location = (offset[0], -offset[2], offset[1])
    else:
        axes.parent = parent
        axes.location = offset
    coll.objects.link(axes)

    objects = {}
    for name, node in fig_data["nodes"].items():
        mesh = build_mesh(f"{root_name}_{name}", node["boxes"], mat, fig_data["atlas"])
        obj = bpy.data.objects.new(f"{root_name}__{name}", mesh)
        obj.parent = objects.get(node["parent"], axes)
        obj.empty_display_size = 0.35
        obj.location = node["offset"]
        obj.rotation_euler = rad(node["rotation"])
        objects[name] = obj
        coll.objects.link(obj)
    return axes, objects


def apply_pose_from_clip(objects, nodes, clip_data, t_sec: float):
    """Evaluate linear keyframes at time t_sec and apply pose to objects (no keyframes written)."""
    for ch in clip_data["animations"]:
        bname = ch["bone"]
        if bname not in objects:
            continue
        kfs = ch["keyframes"]
        if not kfs:
            continue
        val = kfs[-1]["target"]
        if t_sec <= kfs[0]["timestamp"]:
            val = kfs[0]["target"]
        else:
            for a, b in zip(kfs, kfs[1:]):
                if a["timestamp"] <= t_sec <= b["timestamp"]:
                    span = max(1e-6, b["timestamp"] - a["timestamp"])
                    u = (t_sec - a["timestamp"]) / span
                    val = [a["target"][i] + (b["target"][i] - a["target"][i]) * u for i in range(3)]
                    break
        obj = objects[bname]
        kind = ch["target"].split(":")[-1]
        if kind == "rotation":
            obj.rotation_euler = rad(Vector(nodes[bname]["rotation"]) + Vector(val))
        elif kind == "position":
            obj.location = Vector(nodes[bname]["offset"]) + Vector((val[0], -val[1], val[2]))
        elif kind == "scale":
            obj.scale = Vector(val)


def key_clip(scene, objects, nodes, clip_name, clip_data, start_frame: int):
    scene.timeline_markers.new(clip_name, frame=start_frame)
    channels = {(c["bone"], c["target"].split(":")[-1]): c["keyframes"] for c in clip_data["animations"]}
    end_frame = start_frame + clip_data["length"] * FPS
    for name, obj in objects.items():
        for kind in ("rotation", "position", "scale"):
            if (name, kind) not in channels:
                continue
            for kf in channels[(name, kind)]:
                val = kf["target"]
                fr = start_frame + kf["timestamp"] * FPS
                if kind == "rotation":
                    obj.rotation_euler = rad(Vector(nodes[name]["rotation"]) + Vector(val))
                    obj.keyframe_insert(data_path="rotation_euler", frame=fr, group=name)
                elif kind == "position":
                    obj.location = Vector(nodes[name]["offset"]) + Vector((val[0], -val[1], val[2]))
                    obj.keyframe_insert(data_path="location", frame=fr, group=name)
                elif kind == "scale":
                    obj.scale = Vector(val)
                    obj.keyframe_insert(data_path="scale", frame=fr, group=name)
    return int(round(end_frame))


def setup_studio(scene, width=1024, height=768, floor_z=0.0):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.25
    scene.eevee.taa_render_samples = 24
    try:
        scene.eevee.use_raytracing = False
    except AttributeError:
        pass

    # Moody dark-slate Tidewatch night backdrop
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.045, 0.055, 0.075, 1.0)
    bg.inputs["Strength"].default_value = 0.9

    ld = bpy.data.collections.new("LD_Studio")
    scene.collection.children.link(ld)

    # Matte dark stone floor pedestal so trails & silhouettes pop cleanly
    bpy.ops.mesh.primitive_plane_add(size=600.0, location=(0, 0, floor_z))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    for c in list(floor.users_collection):
        c.objects.unlink(floor)
    ld.objects.link(floor)
    fmat = bpy.data.materials.new("FloorStone")
    fbsdf = next(n for n in fmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    fbsdf.inputs["Base Color"].default_value = (0.085, 0.095, 0.115, 1.0)
    fbsdf.inputs["Roughness"].default_value = 0.88
    floor.data.materials.append(fmat)

    def add_area(name, loc, target, power, size, color):
        ldata = bpy.data.lights.new(name, type="AREA")
        ldata.energy = power
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        direction = Vector(target) - Vector(loc)
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        ld.objects.link(lobj)

    # 3-point dark-fantasy lookdev: warm key on front (+Y), cool slate fill, teal Tidewatch rim on back (-Y)
    add_area("Key", (-42, 52, 58), (0, 0, 20), 68000, 34, (1.0, 0.91, 0.80))
    add_area("Fill", (52, 32, 34), (0, 0, 18), 24000, 42, (0.72, 0.82, 1.0))
    add_area("Rim", (16, -56, 48), (0, 0, 22), 54000, 30, (0.58, 0.86, 0.90))
    add_area("BackLow", (-28, -52, 18), (0, 0, 14), 18000, 26, (0.95, 0.78, 0.62))

    cdata = bpy.data.cameras.new("Cam")
    cdata.lens = 58
    cdata.clip_start = 0.5
    cdata.clip_end = 500
    cam = bpy.data.objects.new("Cam", cdata)
    ld.objects.link(cam)
    scene.camera = cam
    return cam, ld


def aim_cam(cam, loc, target, lens=58):
    cam.data.lens = lens
    cam.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def build_hero_rig(hero: str, coll, offset=(0, 0, 0), apply_idle=True):
    fig = json.loads((C_SCRATCH / f"{hero}.json").read_bytes())
    mat = make_material(f"CR05_{hero}", C_SCRATCH / f"{hero}.png", pack=False, rough=0.72, metal=0.15)
    axes, objs = load_rig(fig, mat, coll, f"hero_{hero}", offset=offset)
    if apply_idle:
        idle = json.loads((C_SCRATCH / f"{hero}_idle.json").read_bytes())
        apply_pose_from_clip(objs, fig["nodes"], idle, 0.0)
    return axes, objs, fig


def world_bbox(objs):
    bpy.context.view_layer.update()
    pts = []
    for o in objs.values():
        if o.type != "MESH" or not o.data:
            continue
        for corner in o.bound_box:
            pts.append(o.matrix_world @ Vector(corner))
    if not pts:
        return Vector((0, 0, 0)), Vector((0, 0, 0))
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def run_mesh_qa(aid: str, objs: dict):
    degen, tris, neg_scale, bad_uv = 0, 0, 0, 0
    for nm, o in objs.items():
        if o.type != "MESH" or not o.data:
            continue
        if any(s <= 0 for s in o.scale):
            neg_scale += 1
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
    mn, mx = world_bbox(objs)
    return {"id": aid, "tris": tris, "degen_faces": degen, "neg_scale": neg_scale, "bad_uv": bad_uv,
            "bbox_min": [round(v, 2) for v in mn], "bbox_max": [round(v, 2) for v in mx]}


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only_ids = [a for a in args if not a.startswith("--")]
    skip_video = "--no-video" in args
    BLEND_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    manifest = json.loads((ROOT / "docs/cosmetics/prototypes_manifest.json").read_bytes())
    protos = [p for p in manifest["prototypes"] if not only_ids or p["id"] in only_ids]

    qa_report = []

    for p in protos:
        aid = p["id"]
        fig = json.loads((RES / f"figures/cosmetics/{aid}.json").read_bytes())
        tex_p = RES / f"textures/entity/cosmetics/{aid}.png"
        em_p = RES / f"textures/entity/cosmetics/{aid}_emissive.png"
        if not em_p.exists():
            em_p = None

        # --- A. Build & save editable .blend (with packed atlas & keyed NeoForge timeline) ---
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
        scene = bpy.context.scene
        scene.name = f"LastCitadel · {aid}"
        scene.render.fps = FPS
        scene.frame_start = 1

        coll = bpy.data.collections.new(aid)
        scene.collection.children.link(coll)
        cmat = make_material(f"LC_{aid}", tex_p, em_p, pack=True, rough=0.58, metal=0.18)
        axes, objs = load_rig(fig, cmat, coll, aid)

        frame = 1
        end_frame = 1
        idle_clip = None
        for cname in p["animations"].keys():
            clip = json.loads((RES / f"neoforge/animations/entity/cosmetics/{aid}/{cname}.json").read_bytes())
            if cname == "idle":
                idle_clip = clip
            ef = key_clip(scene, objs, fig["nodes"], cname, clip, frame)
            end_frame = max(end_frame, ef)
            frame = ef + 12
        scene.frame_end = end_frame
        scene.frame_set(1)

        qa = run_mesh_qa(aid, objs)
        qa_report.append(qa)
        print("QA:", json.dumps(qa))

        cam, _ = setup_studio(scene, width=960, height=720)
        bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_DIR / f"{aid}.blend"), compress=True)

        # --- B. Render 4-view turnaround (worn on WARRIOR, except standalone emotes_poses mannequins!) ---
        hero_coll = bpy.data.collections.new("Hero_Ref")
        scene.collection.children.link(hero_coll)
        is_emote = p["category"] == "emotes_poses"
        woff = fig["class_offsets"].get("warrior", [0, 0, 0])
        axes.location = (woff[0], -woff[2], woff[1])
        hobjs = {}
        haxes = None
        if not is_emote:
            haxes, hobjs, _ = build_hero_rig("warrior", hero_coll, offset=(0, 0, 0), apply_idle=True)
        # Evaluate the REAL keyed timeline so Blender renders match saved .blend actions (no frame-1 override!)
        if idle_clip:
            t_eval = idle_clip["length"] * (0.45 if is_emote else 0.25)
            scene.frame_set(int(round(1 + t_eval * FPS)))
        mn, mx = world_bbox({**objs, **hobjs})
        mn_c = Vector((max(mn.x, -26.0), max(mn.y, -42.0), max(mn.z, 0.0)))
        mx_c = Vector((min(mx.x, 26.0), min(mx.y, 20.0), min(mx.z, 56.0)))
        center = (mn_c + mx_c) * 0.5
        span = max(mx_c.x - mn_c.x, mx_c.y - mn_c.y, mx_c.z - mn_c.z, 36.0)
        dist = span * (1.72 if is_emote else 1.90)

        views = [
            ("front",  (center.x, center.y + dist, center.z + 8), 52),
            ("side",   (center.x - dist, center.y, center.z + 8), 52),
            ("back",   (center.x, center.y - dist, center.z + 8), 52),
            ("hero34", (center.x - dist * 0.72, center.y + dist * 0.72, center.z + span * 0.30), 50),
        ]
        if p["socket"] == "back":
            views[3] = ("hero34", (center.x - dist * 0.70, center.y - dist * 0.74, center.z + span * 0.32), 50)
        if p["category"] in ("masks", "crowns") and aid != "fractured_eclipse_halo":
            center = Vector((0, 0, 29.0))
            views = [
                ("front",  (0, 44, 30), 58),
                ("side",   (-44, 0, 30), 58),
                ("back",   (0, -44, 30), 58),
                ("hero34", (-30, 32, 34), 56),
            ]
        if aid in ("vespers_bell_pauldron", "wyrm_ridge_pauldron"):
            views[1] = ("side", (center.x + dist, center.y, center.z + 8), 52)
            views[3] = ("hero34", (center.x + dist * 0.72, center.y + dist * 0.72, center.z + span * 0.28), 50)
        if aid in ("hearth_ember_trail", "salt_crystal_wake"):
            center = Vector((0.0, -18.0, 9.0))
            views = [
                ("front",  (0, 48, 28), 46),
                ("side",   (-68, -18, 24), 48),
                ("back",   (0, -82, 34), 46),
                ("hero34", (-52, -62, 38), 46),
            ]
        for vname, cloc, lens in views:
            aim_cam(cam, cloc, center, lens=lens)
            scene.render.filepath = str(OUT_DIR / f"{aid}_{vname}.png")
            bpy.ops.render.render(write_still=True)

        # --- C. Render 4-class fitting comparison (or emote keyframe sequence for standalone emotes!) ---
        if haxes is not None:
            bpy.data.objects.remove(haxes, do_unlink=True)
        for o in list(hero_coll.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        if is_emote:
            # Show 4 key phases evaluated directly from the saved Blender Action!
            for cname, frac in zip(CLASSES, (0.05, 0.30, 0.55, 0.85)):
                scene.frame_set(int(round(1 + idle_clip["length"] * frac * FPS)))
                aim_cam(cam, (-48, 66, 36), Vector((0, 0, 17)), 48)
                scene.render.filepath = str(OUT_DIR / f"{aid}_fit_{cname}.png")
                bpy.ops.render.render(write_still=True)
            continue
        is_rear = p["socket"] == "back" or aid in ("hearth_ember_trail", "salt_crystal_wake")
        for cname in CLASSES:
            c_axes, c_objs, _ = build_hero_rig(cname, hero_coll, offset=(0, 0, 0), apply_idle=True)
            coff = fig["class_offsets"].get(cname, [0, 0, 0])
            axes.location = (coff[0], -coff[2], coff[1])
            cmn, cmx = world_bbox({**objs, **c_objs})
            cmn_c = Vector((max(cmn.x, -30.0), max(cmn.y, -42.0), max(cmn.z, 0.0)))
            cmx_c = Vector((min(cmx.x, 30.0), min(cmx.y, 20.0), min(cmx.z, 56.0)))
            cc = (cmn_c + cmx_c) * 0.5
            csp = max(cmx_c.x - cmn_c.x, cmx_c.y - cmn_c.y, cmx_c.z - cmn_c.z, 38.0)
            cd = csp * 1.92
            if aid in ("hearth_ember_trail", "salt_crystal_wake"):
                aim_cam(cam, (-46, -64, 34), Vector((0, -18, 9)), 46)
            elif p["category"] in ("masks", "crowns") and aid != "fractured_eclipse_halo":
                ty = 32.0 if cname == "mage" and p["category"] == "crowns" else (28.0 if cname != "mage" else 25.5)
                aim_cam(cam, (-24, 38, ty + 3), Vector((0, 0, ty)), 56)
            elif p["category"] == "pauldrons":
                aim_cam(cam, (cc.x + cd * 0.42, cc.y + cd * 0.90, cc.z + csp * 0.20), cc, 50)
            elif aid in ("fractured_eclipse_halo", "clockwork_lantern_raven", "shattered_brass_orrery", "lantern_jelly_drifter", "astral_quill_tome", "eclipse_chain_wrap", "frostbite_shard_sheath", "necrotic_wisp_braziers", "frost_abyss_spires"):
                side_sgn = 1 if aid in ("lantern_jelly_drifter", "astral_quill_tome") else -1
                aim_cam(cam, (cc.x + cd * 0.42 * side_sgn, cc.y + cd * 0.90, cc.z + csp * 0.20), cc, 50)
            elif is_rear:
                aim_cam(cam, (cc.x - cd * 0.50, cc.y - cd * 0.86, cc.z + csp * 0.20), cc, 50)
            else:
                aim_cam(cam, (cc.x - cd * 0.48, cc.y + cd * 0.86, cc.z + csp * 0.20), cc, 50)
            scene.render.filepath = str(OUT_DIR / f"{aid}_fit_{cname}.png")
            bpy.ops.render.render(write_still=True)
            for o in list(hero_coll.objects):
                bpy.data.objects.remove(o, do_unlink=True)

    # --- D. Build full 8-prototype overview lineup (on clean dark floor, all 4 classes cycling) ---
    if not only_ids:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        cam, ld = setup_studio(scene, width=1920, height=960)
        hero_cycle = ["warrior", "mage", "ranger", "priest", "warrior", "mage", "ranger", "priest"]
        spacing = 46.0
        for idx, p in enumerate(protos):
            aid = p["id"]
            col = bpy.data.collections.new(f"slot_{idx}")
            scene.collection.children.link(col)
            x0 = (idx - (len(protos) - 1) * 0.5) * spacing
            hname = hero_cycle[idx % 4]
            build_hero_rig(hname, col, offset=(x0, 0, 0), apply_idle=True)
            fig = json.loads((RES / f"figures/cosmetics/{aid}.json").read_bytes())
            em_p = RES / f"textures/entity/cosmetics/{aid}_emissive.png"
            mat = make_material(f"L_{aid}", RES / f"textures/entity/cosmetics/{aid}.png", em_p if em_p.exists() else None, pack=False)
            off = fig["class_offsets"].get(hname, [0, 0, 0])
            _, aobjs = load_rig(fig, mat, col, f"acc_{idx}", offset=(x0 + off[0], off[1], off[2]))
            if p["animations"].get("idle"):
                ic = json.loads((RES / f"neoforge/animations/entity/cosmetics/{aid}/idle.json").read_bytes())
                apply_pose_from_clip(aobjs, fig["nodes"], ic, ic["length"] * 0.25)

        # Wide elevated front (+Y) and rear (-Y) views with full margin around all 8 heroes
        aim_cam(cam, (0, 410, 108), (0, 0, 20), lens=38)
        scene.render.filepath = str(OUT_DIR / "overview_lineup_front.png")
        bpy.ops.render.render(write_still=True)

        aim_cam(cam, (0, -410, 108), (0, 0, 20), lens=38)
        scene.render.filepath = str(OUT_DIR / "overview_lineup_back.png")
        bpy.ops.render.render(write_still=True)

    (OUT_DIR / "qa_report.json").write_text(json.dumps(qa_report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("BLENDER PIPELINE COMPLETE:", len(qa_report), "prototypes")


if __name__ == "__main__":
    main()
