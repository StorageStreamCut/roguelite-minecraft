# LAB-006 Ada R3 candidate A — material-stage freeze
Date: 2027-01-02. Signed role: materials / npc_materials.
Status: SOURCE_STAGE_FROZEN_NOT_GAME_PASS. No independent material repaint justified by actual baseline. Await new exact-loaded native evidence.

## Source and preserved inputs
- Original R2 shape raw SHA-256 957eda282c5b71ed8fbb8ef080b7086d3f2bbb9cd3ba25fd90c61e610f7350ab.
- Original R2 shape-uv SHA-256 a81fdb71053b196756a2f461ecc5d827617a566ba9c900a2144e5f8630f9ef82.
- Original R2 atlas SHA-256 a6598122c6feb9043e3331cb12ef3d779d3f7e6f7050038c0e7efad3b70e7eae; 512x512 RGB.
- Geometric A-shape SHA-256 9a03b8674d03c909d82f7edf3a9801c67a9799121f1ef27c7101008cfc9095da; geometry delta SHA 56340441466adcc93ca0a026ba055b86907c660c8639d239a3e2bb9b53a1a62c (geometry role supplied).
- Parent approved geometry only two proximal waxed_sleeve cuboids. c=(+-5.1,15.45,.02)->(+-5.1,15.375,.11), s=(2.62,3.68,2.73)->(2.62,3.53,2.55). All other 190 geometric parts and 23 joints unchanged, distal binding/cuff independent pieces intact. Side wax cloth weave has no fixed-size motif needing remap. All six faces per part retained original face rects.

## Output and direct byte/readback audit (exit 0)
- shape-uv.json SHA-256 a6ae54ee86e01dca44e7092f7ade6494f6be920640cfe0bfee15751bf858f134
- ada-r3-atlas.png SHA-256 a6598122c6feb9043e3331cb12ef3d779d3f7e6f7050038c0e7efad3b70e7eae (byte-exact original PNG)
- atlas-diff.png SHA-256 1707efe457307d0a5e2f5a1ec1cff55b2a44286f3c4d8dda32bf394be8963b8b (blank black pixel difference). 
- 192 indexed parts, 23 joints, 1152 original UV rects are exactly equal by index and part name. All 133686 padded positions in range, disjoint, and nearest edge texel gutters exactly equal. No new islands, moved rectangles or painted pixels. Readback of all geometry/UV structure equals expected merged copy; original shape/UV/atlas hash recheck exact.
- Baseline native review 2027-01-02-R2-native-baseline-review.md SHA 3684444c76f5bea0d77790aab466f082bb3a78635eb836cc224294d286ece290 established geometry/motion return rather than paint defect. Preserve plum quilting/sage waxed clothing, beige glove/cuffs, straw hat/olive veil, olive gaiters, walnut/honeycomb and separate graphite/copper smoker/leather bellows. Full native motion/material gate still pending. No game launch, no active runtime change, no R2 modification by this role.
