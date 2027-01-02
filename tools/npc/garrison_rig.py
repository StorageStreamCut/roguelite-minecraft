"""Blender 4.3+, background. Bind the exported garrison, including the three hand props."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rig

order = ["garrison_captain", "garrison_recruit", "garrison_instructor"]
rig.studio(order, "garrison.png", "garrison.blend", 4.8)
for key in order:
    meshes = [obj for obj in bpy.data.collections[key].objects if obj.type == "MESH"]
    bounds = {obj.parent_bone: [(obj.matrix_world @ v.co).z for v in obj.data.vertices] for obj in meshes}
    for bone in ("shoe_r", "shoe_l", "cane"):
        if bone in bounds:
            assert abs(min(bounds[bone])) < 0.00001, (key, bone, min(bounds[bone]))
    print(key, "height", max(map(max, bounds.values())), "floor", min(map(min, bounds.values())))
