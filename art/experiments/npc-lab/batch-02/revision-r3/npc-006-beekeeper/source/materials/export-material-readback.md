# LAB-006 Ada R3 candidate A — exported material readback
Date 2027-01-02. Signed role: materials / npc_materials.
Status: SOURCE_EXPORT_AUDITED_NOT_GAME_PASS. No A native frames were present at first read. Runtime render review pending.

Confirmed actual read exit 0 from scratch/ada-R3-recovery-20270102/stage-ada-r3-A-b52, no writes to the stage:
- Blend c2ed94b4183a11ad79448b71a523e50b594b819984aca56c0094be26348306d6
- Runtime pose 78ab8bed4b304ab843643965d31fedc5dae64c265d1790aa4c9d99bd2ddeb419
- Motion 675aba1bdd640c2e6525e2c31ff6e3f8b05d3915ec808e96d7f83ed28e34d35b
- Atlas a6598122c6feb9043e3331cb12ef3d779d3f7e6f7050038c0e7efad3b70e7eae
- Stage input shape-uv a6ae54ee86e01dca44e7092f7ade6494f6be920640cfe0bfee15751bf858f134
- BB f5943b1598d233c4f053e76deb836bc134d8b9476e8d976783115f64c32cf5eb
- Baseline runtime pose 3d66bb25f471ca7d5c28ab4277dfcb65be5952d9536cd8fb9a8210e2c68f1425
- 192 part names by index match stage input / runtime A / baseline runtime / BB, 23 bones. Every oriented per-vertex UV array (not just unordered face corners) in A runtime equals R2 baseline; 1152/1152. Stage rects match 512x512 normalized exported pixel corners. BB 1152/1152 face UV orientation and texture slot correct. Embedded BB PNG decoded bytes equal A runtime PNG equal R2 runtime PNG.
- Reopened Blender log SHA b2ccffa97bb8c5dd5b1383ac62a77dd456bc136f8f6bae062b33c4a2c6b12b8c: native per-face checks 1152, packed atlas byte-identical true. This is source/export evidence only, not Minecraft evidence.
- Planned native pairing with same source-time, angle and camera: neutral-front/back/three, elbow-gait-r, elbow-inspect-l in comb/back/front, elbow-work-r/l in smoker/alt/back/front, wrist/gauntlet, contact/2x pump maxima and reopening, comb both faces, ankle/knee and both corrected turn directions. Confirm no material-induced defect; possible genuine opening belongs geometry QA. Preserve original palette; no pixel changes.
