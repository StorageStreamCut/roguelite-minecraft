# NPC-LAB-003-R2 — editable rig
Local lab assets only; no main-mod integration or claim of Minecraft runtime validation. R1 and approved D/walk-v2 references stay untouched.

- `npc-003-r2.blend`: one rigid-mesh armature; 7 in-place Actions. The separate active `PREVIEW | 003 | full sequence` includes trajectory once, at 24 fps and 16 units/block. Select the armature to edit poses.
- `npc-003-r2.bbmodel`: Free/4.10 format, local 40 Hz rotation/position samplers and embedded pixel atlas. Runtime signs from Blockbench v4.10.4’s BoneAnimator: [-rx,-ry,+rz], [-px,+py,+pz]; D-R01 workshop U reversal retained for every face. The BB file was structurally checked, not reported as opened in desktop Blockbench.
- `npc-003-r2.geo.json` follows LastCitadel D-style geometry (parent-relative bind offsets and box centres, six intentional UV faces); unregistered experimental output.
- `rig-contract.json` gives measured contact points on both soles, heel cap, welt and brush; the left and right hand tools have separate slots. There are no shape keys, drivers requiring external files, hidden published assets or scripts run on opening.
- Blender 4.3.2 and ordinary Python 3; `src/stage.sh shape-uv.json atlas.png motion.json NEW_STAGING_DIR 003` re-exports and reopens the source for analytical FK, packed image, links/vertex weights, UV and track conversion tests. Inputs must use matching geometry/materials and frozen motion. Do not copy a source-preview trajectory onto a gameplay root a second time.
