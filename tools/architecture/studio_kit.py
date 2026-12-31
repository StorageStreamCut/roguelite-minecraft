"""Blender 4.3+. Photograph actual assembled Minecraft block models without game files."""

from argparse import ArgumentParser
from pathlib import Path
import json
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/props"))
from studio import geometry, object_at, lighting, render


def portrait(plan, scene, args, meshes, folder, views):
    objs = []
    w, h, d = plan["size"]
    scale = 1.6 / max(plan["size"])
    for part in plan["parts"]:
        x, y, z = part["pos"]
        key = part["id"]
        if key not in meshes:
            meshes[key] = geometry(key, folder)
        obj = object_at(
            key, meshes[key], ((x + 0.5 - w / 2) * scale, (-z - 0.5 + d / 2) * scale, (y - h / 2) * scale + 0.56)
        )
        obj.scale = (scale * (-1 if part.get("hinge") == "right" else 1), scale, scale)
        objs.append(obj)
    bpy.context.view_layer.update()
    angles = dict(
        doors=(-1.5, 6.1, 1.3),
        wall=(-2.99, 5.9, 1.74),
        columns=(-2.45, 5.4, 1.49),
        windows=(-1.55, 5.95, 0.94),
        gates=(-2.48, 6.1, 1.48),
        arches=(-2.6, 6.3, 1.65),
    )
    name = plan["template"].split("/")[-1]
    if views:
        angles.update(views)
    vec = Vector(angles.get(name) or angles[plan["group"]])
    if args.rear:
        vec.y *= -1
    rot = (-vec).to_track_quat("-Z", "Y")
    pts = []
    for o in objs:
        transform = rot.inverted().to_matrix().to_4x4() @ o.matrix_world
        pts.extend(transform @ v.co for v in o.data.vertices)
    limits = [(min(p[i] for p in pts), max(p[i] for p in pts)) for i in range(3)]
    scene.camera.location = (rot @ Vector([(a + b) / 2 for a, b in limits])) + vec
    scene.camera.rotation_euler = rot.to_euler()
    scene.camera.data.ortho_scale = max(b - a for a, b in limits[:2]) * 1.115
    render(scene, name + ("_rear" if args.rear else ""), args.out)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)


def main(folder="architecture", views=None):
    parser = ArgumentParser()
    parser.add_argument("--size", type=int, default=760)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--out", type=Path, default=ROOT / "build" / folder / "portraits")
    parser.add_argument("--rear", action="store_true")
    parser.add_argument("names", nargs="*")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    args.out.mkdir(exist_ok=True, parents=True)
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
    scene.view_settings.exposure = -0.71
    scene.world = bpy.data.worlds.new("Silvered card")
    scene.world.color = (0.38, 0.43, 0.57)
    cam = bpy.data.cameras.new("Assembly")
    cam.type = "ORTHO"
    scene.camera = object_at("Assembly", cam, (4, 6, 3))
    lighting()
    plans = json.loads((ROOT / "art" / folder / "catalog.json").read_text("utf8"))["assemblies"]
    meshes = {}
    for plan in plans:
        if not args.names or plan["template"].split("/")[-1] in args.names:
            portrait(plan, scene, args, meshes, folder, views)


if __name__ == "__main__":
    main()
