# Mara R3 · D native return / E compact core

D geometry visual RETURN. E SOURCE_PATCH_NOT_GAME_PASS. No other NPC or R2 changes. Model: unconfirmed by execution interface.

D identity source 7b73dc26ab8ed30ce27f7727512e60e312fc4ce1c6ed6087f1fe14df36c39934, pose 2735e604b14176e7814bab0b6a8b7e1557fe9ec03fb0cf0c32ece95da2d5edb2. Actual D target captures inspected: warmup f1, body-c221/223/230, elbow-side-a/b, elbow-back-a, sweep-outer-front/back and salute-outer-back. D enlarges elbow at idle; near right elbow visibly has a fan of angular navy plates in f221/223/230 even though numerical inner gap is zero. D is returned, not accepted; no full D or other NPC run.

Projected geometric diagnosis on exact C witness poses and actual C/D exported rest quads: f221 2px grid area x500..610,y330..405, D hinge underlap r replaces 393 nearest arm-part hits (187 formerly lower_r cuffed forearm); enlarged gusset r another 84 formerly upper sleeve. f230 right D hinge 418 and left 124 nearest hits; 59 left samples previously had no arm intersection. D broad underlap slab intersects visible sleeve, not merely fills interior. Don't repeat this volume strategy.

C original right dark wedge at f221/230 identified via approximate FOV45 camera rays in visible triangle: f221 upper_r sleeve DOWN face (578,335),(582,335),(586,337),(582,339), normal approx [.59,-.74,.31]; neighboring sleeve side at (570,335),(574,335),(578,332), side-normal approx [.22,.53,.82]. f230 DOWN face (563,341),(567,341),(571,343),(575,345), normal [.72,-.65,.25]. Near gusset f221 (580,342), side (570,342); f230 side (563,347). This dark region is largely a lower-facing cloth facet, not background. C also has genuine and independent bounded inner gap particularly in far left sweep/salute. E separates local shading correction from physical interior continuity.

E source based on C exact 6abdd99c9500c381f5e6d017efbb9abd1df7625f9b44b6a5fe88acc2c549539c, all 172 cuboids and 19 N bind rows exact; adds only two compact lower-bone internal cores:
r lower_r center [-4.38,16.8,.15], size [1.0,1.3,1.2]
l lower_l center [4.38,16.9,0], size [1.5,1.6,1.5]
Both rotation zero, coat/sleeve. Removed none, changed none relative C. No D slabs or enlarged D gussets retained. Materials imports four D-approved toe tiles independently and adjusts only upper_r sleeve DOWN tone to reduce visible notch contrast, not global lighting.

Projected E comparison: seven C poses (170,181,196,206,221,223,230), four synthesized camera azimuths 0,46,90,180, 1280×720 FOV45, 2px-step rays against arm geometry. Right tiny core max7 new nearest hits and max1 sample outside prior arm projection, left max161 (rear extreme), max18 outside prior arm projection; body azimuth46 left max13/8. This does not model torso occlusion or actual E lighting. Major D right fan projected 393–418 near hits; E has one short compact per elbow, not long cross-joint slabs. No promise of final appearance.
Synthetic E source on unchanged C exported motion across all eight clips (preview_e_inner.py) exit0: right inner max 0 each; left gait/start/stop/turn/idle inner 0, sweep .000055085 b, salute .003453944 b (~.055 source unit), dramatically below C .048346902/.041326788. This predicts tight continuity, not zero contour rays or actual E export. No new oversized geometry to zero extreme contour corners, which are outside inner cross-section. Verify actual E export and exact native targets including C f221/223/230, left sweep clip 4.5, salute1.0, front/side/rear.
shape.json SHA b4e3cd9a8205d07b3451f0d8e093dc9deb9e652ea2024e3577bd4d9d1ee46986
shape-delta.json SHA eb2382b9bf3f4b6ff7b87d88243c59279814d9dba3c85066ae8ed1f736b90b01
derive_e_geometry.py SHA cc1ecd5da3c83462e0ea875fad6327bd2ea033e0f6128f278b481e6ed2b492b2
e-shape-prediction.json SHA 91e169677cbb00aac6f9e3cf26538f61990ab01f98248014ea0b5a3dc5c9a33b

Environment disconnected; after reconnect PC Test-Path E false, then derived E fresh exit0. No uncertain duplicate writes. D original preserved. No game launch by geometry role.

D native witness PNG hashes (relative R3/evidence; some are hashed only, not personally viewed):
```
ddb9ea446e4a042c53a5b6b4c0cbf24d84133c8fea70aae967b24f275e126f54 D-7b73dc26-warmup/00001.png
68fac1341ee0a8cde31818e8ccef45f9c7692d821bc746ee39a5fa3d74832161 D-7b73dc26-body-c221/00001.png
839b06e896aee33c300612ace04f119102bf9617246269b26d1628354f47d8cd D-7b73dc26-body-c223/00001.png
97dbcce408e477a8e1f933d7f2a7b9a1fc504184a7edb404a87887402d80bec5 D-7b73dc26-body-c223/00002.png
3bdb6960e273af42f659fa1d7392c3a2bfca40ccfb556f8be1c3449c828c8cd6 D-7b73dc26-body-c230/00001.png
25fc3ed1cfb187e5b428238fd249fdd7b74ac793cbca11562e635c8d6b8fd914 D-7b73dc26-elbow-side-a/00001.png
8a1cb8ea16b9e28b05c40bc359d00f07557ee7d34189cd6d6a6e90e9da749bdd D-7b73dc26-elbow-side-b/00001.png
980936b91ec732609caee0f900d2392f6460f97e641e50bd27b6f5876b656d95 D-7b73dc26-elbow-back-a/00001.png
1488112525f2bad6deb0ba535cbcad244623e439febdb1a2da73bfe5f2e823f1 D-7b73dc26-elbow-back-b/00001.png
bb87721d6f84a5c5dad407bea2e60eb1da154ef5489b04f10192d455e119dde5 D-7b73dc26-sweep-outer-front/00001.png
204c02267ea403e0d238765dc5df66b3292ce69d5acdd035a66125365a2d9fa8 D-7b73dc26-sweep-outer-side/00001.png
4599c2c25f1d2a6fc2546187c634c2d3c2f8db97dd7bdd8a67b1d6cb862f1997 D-7b73dc26-sweep-outer-back/00001.png
6532daa6a2c66a1dead629a86eea1c2cc65f619eb345f732b7891c85756593e5 D-7b73dc26-salute-outer-front/00001.png
29a8e65ae0651dcae59c238a5d1ff6d7a60fd28788b731b447bd56217bfaa25b D-7b73dc26-salute-outer-side/00001.png
b5fbd7311f33ddee93a2a216ff58fe1dfecd9736fbbf6c9132a1edd7ce60b661 D-7b73dc26-salute-outer-back/00001.png
```
