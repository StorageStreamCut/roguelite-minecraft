# Mara LAB-007 — Revision R3, candidate E: native geometry role receipt
Date: 2027-01-02. Decision: INTERNAL GEOMETRY PASS, exact E only. Native Minecraft 1.21.1 NeoForge 21.1.269; no Blender or render preview as play evidence. Model: not confirmed by interface. No other NPC or R2 edited. User approval remains separate.

## Frozen identity
- source blend SHA256 ec79efb8d6d26751c724dde7a3e1f7e086406cd119f0cdd5c2e0cc3d753902aa
- export pose SHA256 0bf708c9980f417d501261f6078d88d46bd3ea0a81367c9d4c41535e069a76c8
- motion SHA256 01fa60032102595910977865bebd5375b070b8b5ae8b0832fc5a1be5eb9036d0
- atlas SHA256 4b54fc1805beced3ffc00eac62421816731a5f5ac19e017640fcb18c74afdd40
- shape SHA256 b4e3cd9a8205d07b3451f0d8e093dc9deb9e652ea2024e3577bd4d9d1ee46986
E derives from exact C, all 172 original cuboids unchanged and 19 joint rows unchanged, only two compact inset lower-arm cores. C was recovered archived post-B; complete original B was not recovered. D was a rejected inflated diagnostic probe and is not final. Exact shape/role calculations are in shape-delta.json SHA eb2382b9bf3f4b6ff7b87d88243c59279814d9dba3c85066ae8ed1f736b90b01, e-export-elbow-audit.json SHA 0c155b8521c0f4533b21b1507776f5d34913c9d0ba9d90b871d549f1e2526aa6, native-target-geometry-review.md SHA e86f5ea4b420924ea320052428e28244e39c649a92d79fb7646d15025310f55b. Targeted review compares C/D/E same-time native frames (body f221/f223/f230, side/back a,b, extreme outer sweep 4.5s, salute 1s, feet front). D fan absent in E. C dark near elbow cutout resolved to restrained seam.

## Native sources and geometry review
All following takes have matching source/pose/motion/atlas identity.json and complete status. Actual numbered frames were inspected from these takes; slow speed is a separate native take, not slowed postprocess. Evidence paths relative to Revision-R3/evidence/E-ec79efb8-<take>/NNNNN.png. Frames selected from actual frames.csv by clip/time and extreme heel/toe lift, rotation and gesture phase. Counts below are entire takes, not a claim that every image was individually inspected.

- body-main-1x: 755 frames; f76,129,153,267,233,282,311,319,346,427,482,537,561,577,626,659,691 visual sampling. Actual opposite-foot heel lift ~.159/.140 blocks and toe lift ~.105/.090; covered knee bends, connected shoulders/elbows, natural braking and planted support, all three sweep arcs, salute without outer blue fan.
- body-main-025x: 2183 frames; f187,340,276,1066,1238,1323,1491,1604,1717,1894,1958; separate slow take, same pose identity and sampled extremal gait/sweep/salute configurations. No sky-through knee gap, displaced shoulder or widened elbow fan.
- path-main-1x: 394 frames; f71,239,360; path-right-1x: 454 frames; f379,407,453. Path-main-025x: 1615 frames; f285,942,673,1204,1372,1463; path-right-025x: 1561 frames; f1328,1430,1560. Actual marked route, start/stop, opposite pivot directions. QA independently measured displacement +3.9999997 blocks and yaw -67/+67 degrees, fixed camera. Native silhouette remains connected at rotation extremes and changes of support foot; no geometric slip visible.
- feet-walk-025x 198 frames f39,169,181,52; feet-stop-025x 30 frames f19,29; feet-right-front single f1: distinct toe and sole edge, visible heel/toe lift and flat support; no collapsed flat-boot silhouette, no through-background knee seam. Toe finish preserves D material correction, not D elbow volume.
- work-salute-front-025x: 998 frames f51,142,296,423,677; work-salute-front-1x: 216 frames f177. Visible paired brush grasp on all sampled sweep arcs, natural release and front salute, cap band and shoulder mantle stable, no intrusive blue triangles or fan. No extra geometry added to grip, prop, shoulder or cap at E stage.

## Independent cross-checks and residual
Rig native support audit rig-native-review-e/native-support-e.json SHA da978fcdd7d7808fa7e39e21892153d6e91cca83e184eacc4a12d4eb2994f805: heel 235 windows 6881 samples max drift .00011386b/height .00071491b; derived midsole (mean heel/toe on flat) 150 windows 5909 samples max drift .00006911b/height .00033875b; toe 267 windows7254 samples .00012918b/.00093134b. 580/580 sampled native brush floor contacts both gloves on shaft; three arcs main1x .22495/.21442/.13998b, body .25x .23053/.21743/.14309b. QA independent four path slow checks found 94 heel/toe/derived-mid anchors each; floor peak .000853b/.000808b, drift .000114b/.000109b; all authored active periods sampled. Body bristle tolerance .0125b all 88 direct1x samples, 179/181 .25x samples; two slight edge lifts ~.0136/.0137b, no meaningful penetration. These numerical bounds are rig/QA evidence, not visual claims of exact zero contact.

The E exported elbow bounded-ray audit retains a small numerical left inner residual .003453944b maximum in salute and .000055194b sweep; right inner maximum zero. Outer contour measurements are not a physical sky-through-hole finding. Attempting to force every contour ray to zero created the rejected D plates. Native E matched body/side/back extreme poses and slow capture show no unacceptable opening; natural cloth overlap and outer silhouette retained. This is a geometry PASS on native E, not a claim of mathematically zero gaps at all rays, not a blanket final user approval. Existing E source frozen; no further changes recommended.

## File integrity witnesses
Columns: take, exact representative native PNG filename, SHA256 PNG, SHA256 frames.csv, SHA256 identity.json. Hashes read from actual Windows files.
```

body-main-025x 01894.png 81EF12353CE8F0B7C7106B80031458284CBA6EBFD69ECFAC33E2924545F4C989 4D101B38ACE053E96366963947A6B724734924C111DC32FFF6EB060C5FB609BC 974DFA264DAC6DF5F978CA985E556ED20FA2BC43DA607AAF708045C819248A88
body-main-1x 00129.png 688E96207FD3A33AC5747AB9A2C88E4A07B146EB42DCF48561556A0D445A6443 AC16F8032CDC55449DC43379677410CF867068E03D9AED3554EADF2CF3367A40 35B4E378C01C3D79ACFF0A18A803FB054A006FCAC62E2939C29FA2448078865D
feet-right-front 00001.png 307D5E7D4F81B1AC548F9523B607369EE2703AC7B57286A0FA68D96D3A8BD600 EA77B260D6D0781C789FDEF360AA7D78DA420F7C4D276923DD3170933FE40DC1 89155D3EC982817BED32E1F54EF2ACDB1E7341EFFE66E0B01F793AF174B0EBDF
feet-stop-025x 00019.png BA7E7BED7DA17152E0507EC761BBCFAB0D930E8D6D7E49B7D64B82A116F5A947 EF8068F0A1008DCB401E930C3775B2AD7FC35AE8B3D885320DA28B48344C8B07 C89764740B5A6A8C6A6CFB5FC2EEAC67D04A46B475AB2AD0FCAAFC9B898BF95D
feet-walk-025x 00169.png 4B5D0F92631A5303906C2276E60A3153B28AA9E6820D7643CCC02EEA24330792 54DF62FEF325242835CDDA924E0146145C6D82DE8AA583C44C8D2E0EC6320A05 3023C55E490FE3C99E90241DA38AC5203094CF5F5465433A8B21016156886818

path-main-025x 01463.png 53324468647322DCAE1BF91C783A02630534E954BD8E692412944B1F65A8314E F0BF6DF86E5BDC49BE6BA21F5E1ECAAEF58B85E97D8F6A28C4B1D082EC9C1C61 BC085E0BF7682D6B2C4F51FCC2B58478157234947C3C7D479F4AB7432797E4D2
path-main-1x 00360.png 14BF9B420B7F93F65BC43BD2D4B59E1C6FD1B82D2294DBC9D142A41C1CC19357 75A21EF287547F99C3187248861545CF3E1A9642AF322EEB58F80DCDCDE229D8 5BCBD3B665D4BCB2EA2AD579C73522AFE4C0608048BBF57E28554A37C6B400B2
path-right-025x 01430.png 0AC4FBA6E83C65231364514703ECF5B88F75D1E8CB41DD9A4D9AC3C0A768E8AE 4B75D38BBFB62607CAA8F3FFB3785EB72C702586B601C814FD150C1E9C82B9F5 ED49361637CBBE037A263012809A23C38744DB36D5B15CD45AF62E3E9D287867
path-right-1x 00407.png 4D64830274891928C4D74BADE47B9C8E3598557103C84BE277F1D9E7B987F581 5857167E00542C41173DD4791AFB5216C86C518CFBF5DC70285C48F4A1ACFD1C 3E22D03F1AA4D35F4755D88095E4CEAB1594146D74BCCC4E886061313765FD70
work-salute-front-025x 00677.png C0371542E351AFEF6C21165C1CDE2F580B3906861AD092439DB738EB589A9F34 A20F940ECE3C08E284931D0DFCEA40EB03FA465CEC3B9CBCFEEA33584C2F59D0 5C888FA4125EF42FF136D8CD41F2BF44847BBE609CFE2F34419D060631812DF3
work-salute-front-1x 00177.png 79E99B556A14C0ADF41954AC401ED2A2644A11C9E1408754AB81EEE50A60CEAD 916069A90247786276B18B5DF76FB57C3C272B2AF09BF85CC37FF394F2AE74DD 3701269A4CEA1238E0A15170529521BCAEED08DF6BA1B2A05FE81802874C7949
```

