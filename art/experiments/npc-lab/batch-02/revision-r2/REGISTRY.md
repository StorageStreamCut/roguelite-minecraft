# NPC Lab · Batch 02 Revision R2 — WAITING_FOR_APPROVAL

Owner returned all six existing NPC 003–008 for revision. Baseline `cb74fbb2bf882aacf470b30cb0db5177e9711648` is preserved, not approved. The prior 12 videos and original editable sources remain unchanged. No new NPCs, no integration into runtime or other branches. Approved walk-v2 remains `91bcc5b5068d68dcc6f052f53ed29697dda41a5c`; D references `a6ad1a79ca6c6b98931d3d6b762ab0d2af3475b4`.

## Team and sequential assignment
Exactly six actual GPT-6.2 Astra agents, Ultra effort, all six working on each existing NPC in sequence. Roles and exclusive files: art direction/silhouette; body/clothes/prop geometry; UV/texture/material; rig/pivots/slots; staging/animation; independent QA/video. Each role may read but not overwrite another role's output. No next NPC before all six internal review sign-offs for the current one. Owner approval is required only after the whole revised batch is delivered.

| Existing ID | Name | State | Current next step |
|---|---|---|---|
| LAB-003 | Рута | WAITING_FOR_APPROVAL · INTERNAL PASS 6/6 | 3 verified draft release videos; awaiting whole batch |
| LAB-004 | Марек | WAITING_FOR_APPROVAL · INTERNAL PASS 6/6 | 3 verified draft release videos; awaiting whole batch |
| LAB-005 | Весна | WAITING_FOR_APPROVAL · INTERNAL PASS 6/6 | 3 verified draft release videos; awaiting whole batch |
| LAB-006 | Ада | WAITING_FOR_APPROVAL · INTERNAL PASS 6/6 | 3 verified draft release videos; awaiting whole batch |
| LAB-007 | Мара | WAITING_FOR_APPROVAL · INTERNAL PASS 6/6 | 3 verified draft release videos; awaiting whole batch |
| LAB-008 | Иво | WAITING_FOR_APPROVAL · INTERNAL PASS 6/6 | 3 verified draft release videos; awaiting owner |

## Checkpoint · LAB-003 C

- Current [C source](npc-003-cobbler/) SHA-256 `.blend`: `f7ca7cce94e1692931b4e38c8c05da434ea8891879a15653b18058a0cbcdd59c`. Shape `596fc4c8`, UV `9f512864`, atlas `04f864e7`, motion `d662c3a8`. Seven revised local clips. [Six-role acceptance](npc-003-cobbler/review/acceptance.json). QA independently decoded both continuous chapters (456+492 real frames, 19.75 s) and viewed poses and prop/foot contacts. Technical and artistic internal gate PASS on one exact C SHA; all three final videos decoded and their draft assets verified.
- [Separate R2 draft release](https://github.com/StorageStreamCut/roguelite-minecraft/releases/tag/untagged-c73b414110e5e0376ebe) created; no public publication.
- Source and individual backups verified on PC. Actual motion review and six-role internal gate for 003 completed; 004 begins now with all six. Three final videos and Windows archive verified; no owner approval. [Recording hashes](npc-003-cobbler/review/recordings.json).

## Checkpoint · LAB-004 C

- [C source](npc-004-apothecary/), SHA-256 `.blend` `d0e3d0e7f84973eb6b431d7417085bb23ef6a999099fc87414729eb2bf8449d7`, `.bbmodel` `40062a0f657d73faafe7cd887c73a2790698af00b2785cdc2c1f6043bd2ad82a`, shape `f06e460d`, UV `9ff90de1`, atlas `ba069e76`, motion `eca6af48`. [Six-role acceptance](npc-004-apothecary/review/acceptance.json). QA independently decoded 484 continuous body frames at 24 fps and reviewed three consecutive cycles, start/stop/turn, loupe inspection and cork check. All six signed exact source; owner has not approved.
- Prior defects returned and closed: hair/beard tone, clipping hem, crouch in idle and palms assigned to forearms instead of grip. Final three 004 videos fully decoded and transferred to PC; draft release assets verified. All six advance to 005. [Recording hashes](npc-004-apothecary/review/recordings.json); [003/004 fixed-scale comparison](npc-004-apothecary/review/004-r2-height-comparison.webp).

## Checkpoint · LAB-005 C / V4

- [C source](npc-005-glassblower/), exact `.blend` `5d0da9ded1acba0762ebf4c1d3e996f89a710745e7893cced3c3d20af20f4033`, `.bbmodel` `260e79f246bc934ce07293a648708d625d93a5783a1c865fafcb9e2af26ed879`, shape `7b421a17`, UV `be323107`, atlas `06d46f40`, motion `8e8e9eb6`. [Six-role acceptance](npc-005-glassblower/review/acceptance.json). QA independently decoded all 468 continuous frames at 24 fps and reviewed 20 phases.
- Returned and corrected hand/forearm binding, glass bottle covering face, pole collisions and blowpipe visibility. Clear distinctive full-body and optical gestures in actual Blender; [fixed-scale 003–005 lineup](npc-005-glassblower/review/005-r2-lineup-003-005.webp). Source gate passed; 005 three MP4s fully decoded, transfer and draft assets verified. [Recording hashes](npc-005-glassblower/review/recordings.json). All six now advance to 006.

## Checkpoint · LAB-006 V6

- [Final V6 source](npc-006-beekeeper/), `.blend` `d26ff0607170a1337db5e76bff4ed1efb6fbcf39a3544e7a1b26f18686a9fe82`, `.bbmodel` `7166f0a2c260173d6ef298526149d992e42bd7ee7ea7b5d2845995c5e5764a63`, shape `ca749c20`, atlas `a6598122`, motion `0d0bc130`. [Six-role acceptance](npc-006-beekeeper/review/acceptance.json). QA independently decoded all 539 continuous frames at 24 fps and reviewed 22 motion phases plus 28 close angles.
- Returned real wrist/lever collisions, hard mesh appearance and spout direction. Corrected true thumb-actuated hinge, two different compressions, nozzle toward the comb. Corrected older R1 timeline camera markers in disposable QA copy and close-camera occlusion; original R1 untouched. [Real bellows motion proof](npc-006-beekeeper/review/real-bellows.webp). Full source internal PASS; all three videos fully decoded and PC/draft assets verified. [Recording hashes](npc-006-beekeeper/review/recordings.json). All six now on 007.

## Checkpoint · LAB-007 V6

- Candidate `.blend` `fcf78c3f09e3ba8686f3c788daaceb0e6cf5403801d3c5cd3a5f01fccd53ff3d`, `.bbmodel` `e6871c913ff4847bb8e34ea6af0cbcbe2f9952da0dd4f71ada81f9bbca32b6b3`, shape `3c4e2e7f`, atlas `fedc0653`, motion `cc6402ff`; all six role signoffs, [independent acceptance](npc-007-caretaker/review/acceptance.json). QA decoded all 531 continuous frames at 24 fps and reviewed 33 phases, four sides and 12 contact close views. [Source](npc-007-caretaker/). Actual source checkpoint archived on owner PC `NPC-LAB-02-R2-007-rig-1798871197097271000-52b04022d23a.zip`, SHA-256 `52b04022d23a0187d050fdce91bb9ce9e7375b38668e1c23034e011125efd955`.
- Three actual floor-clearing strokes with two true hand grips, body weight transfer, separate salute. Detail camera widened. [Actual floor contact](npc-007-caretaker/review/real-floor-contact.webp). Minor soft rag-only grazing by glove in three samples (~0.009 block) accepted by Art Director and documented. All three final videos decoded and PC/draft assets verified. [Recording hashes](npc-007-caretaker/review/recordings.json). All six now on last 008.

## Checkpoint · LAB-008 V6

- [Final V6 source](npc-008-chimney-sweep/), `.blend` `415432428a8822ce429b6f3931e0c0f235962562975395f6a4b7957f07b8f743`, `.bbmodel` `b6501cb44bbfcb78c6dda691040202052541abfe4bbfe36846a9304ee93aede8`, shape `a5bc19bd`, UV `4792af74`, atlas `4a476e47`, motion `9d7f890f`. [Six-role acceptance](npc-008-chimney-sweep/review/acceptance.json). QA decoded all 449 continuous frames at 24 fps and reviewed 34 movement phases, four sides and 28 other work/support views.
- Returned and corrected rod/hat interference, scarf visibility, grip and wire occlusion. Separate sight-up and inspection-down gestures, real anchored spring flex. Remaining brief soft sleeve graze .089u in three samples and wire tip/glove .1224u at release (<.008 block) disclosed and approved internally. No native Minecraft claim. All six NPCs have internal PASS; all three Ivo videos fully decoded and their PC/draft assets verified. [Recording hashes](npc-008-chimney-sweep/review/recordings.json).
- [Common-scale six NPC lineup](npc-008-chimney-sweep/review/NpcLab-Batch02-R2-Lineup.webp), [all four views](npc-008-chimney-sweep/review/NpcLab-Batch02-R2-AllViews.webp), [original R1 vs R2](npc-008-chimney-sweep/review/batch-R1-R2-six.webp), [measured headgear vs props](npc-008-chimney-sweep/review/NpcLab-Batch02-R2-HeadHeights.json). No new NPC authorised; do not begin another.

## LAB-003 media

- [NPC-003-Ruta-R2-1x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-003-Ruta-R2-1x.mp4) — asset `987927594`, 2,854,027 bytes, `sha256:e005fdcb8e7c9c5e0828c326f6410214f29e5c31d4d28a0c465cd51a2a7f850b`.
- [NPC-003-Ruta-R2-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-003-Ruta-R2-025x.mp4) — asset `987928134`, 5,617,001 bytes, `sha256:b8a69539de171a9292b0c0d0327c508d9f717efe1c447ce119c3dd809b46322a`.
- [NPC-003-Ruta-R2-Feet-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-003-Ruta-R2-Feet-025x.mp4) — asset `987928713`, 1,279,414 bytes, `sha256:1ba77e4e23666f10aa4dbcebe30bfe24b0fd274c3566d39e275032bb4d93edc5`.

Draft assets; access for the repository owner, not publicly published.

## LAB-004 media

- [NPC-004-Marek-R2-1x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-004-Marek-R2-1x.mp4) — asset `987953748`, 5,312,498 bytes, `sha256:b3000ec863080a5544f9a16b0f8e0f7a4dda4dbd5debed626788732e4f5cf37e`.
- [NPC-004-Marek-R2-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-004-Marek-R2-025x.mp4) — asset `987954984`, 10,619,864 bytes, `sha256:c3cfa38ebec4efeb272966b471359735c9799e6b15dbd07dd6efedeb6d4afe7b`.
- [NPC-004-Marek-R2-Feet-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-004-Marek-R2-Feet-025x.mp4) — asset `987955584`, 1,632,537 bytes, `sha256:0f798a322fbe400550480c9eb0d3dce4a3d525ea5068c088a1c8fffb919bd5a1`.

Draft assets; access for the repository owner, not publicly published.

[Per-clip exact source registry](CLIPS.json): duration, canonical per-clip digest and internal review state.

## LAB-005 media

- [NPC-005-Vesna-R2-1x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-005-Vesna-R2-1x.mp4) — asset `987978636`, 1,529,041 bytes, `sha256:0ef1d9ef679c3fe3d705569ccee2b039ba93ce3c0e5bc4952b6cced048e467a3`.
- [NPC-005-Vesna-R2-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-005-Vesna-R2-025x.mp4) — asset `987979225`, 3,028,921 bytes, `sha256:5fee7f5a408f8fbe95d1baf418cc49927e010428e1659bc9eef8c027a55b3b79`.
- [NPC-005-Vesna-R2-Feet-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-005-Vesna-R2-Feet-025x.mp4) — asset `987979835`, 476,175 bytes, `sha256:b2e9ab65b225e95b6c276044aa852c51e336e0765e63085ded524cbe538317fd`.

Draft assets; access for the repository owner, not publicly published.

## LAB-006 media

- [NPC-006-Ada-R2-1x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-006-Ada-R2-1x.mp4) — asset `988033103`, 2,234,647 bytes, `sha256:0b64459361f3bbbc841a9704ba52ce42bc76cce09734e2551f772c9c34c834d1`.
- [NPC-006-Ada-R2-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-006-Ada-R2-025x.mp4) — asset `988033585`, 4,204,214 bytes, `sha256:627e93298844b4d9279bb28e930d665983b3cd1b57a169ba713398060c3827eb`.
- [NPC-006-Ada-R2-Feet-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-006-Ada-R2-Feet-025x.mp4) — asset `988033959`, 562,232 bytes, `sha256:3ca4e75fb6bffd72e35555894c7b98a75912d23db985b23e1bd5922973dc104e`.

Draft assets; access for the repository owner, not publicly published.

## LAB-007 media

- [NPC-007-Mara-R2-1x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-007-Mara-R2-1x.mp4) — asset `988086495`, 1,820,993 bytes, `sha256:52384ba089fd4e3abe4f0df6c993b9979969cadd61358437f847ff0ed8aef814`.
- [NPC-007-Mara-R2-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-007-Mara-R2-025x.mp4) — asset `988086923`, 3,532,501 bytes, `sha256:3a6efb6ee2965c8a7538512e118401eea9f5f0033c71b09bb6c1dd780c153b03`.
- [NPC-007-Mara-R2-Feet-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-007-Mara-R2-Feet-025x.mp4) — asset `988087255`, 478,864 bytes, `sha256:e70a0c0edd9251cbef7e353db322149bf60d84aabacef53d1244154a450fb0af`.

Draft assets; access for the repository owner, not publicly published.

## LAB-008 media

- [NPC-008-Ivo-R2-1x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-008-Ivo-R2-1x.mp4) — asset `988133432`, 2,114,910 bytes, `sha256:4cf4198c3c9ec7fe609da33a413b78ac1fb5df06b212b869e5c6bac50bf0ad95`.
- [NPC-008-Ivo-R2-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-008-Ivo-R2-025x.mp4) — asset `988133813`, 3,844,059 bytes, `sha256:933ba7bb127c34af8fb8cad0f31a8c1071e0d0842b1b9df38b7959333b0a7afe`.
- [NPC-008-Ivo-R2-Feet-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-c73b414110e5e0376ebe/NPC-008-Ivo-R2-Feet-025x.mp4) — asset `988134312`, 533,656 bytes, `sha256:06d68242c93a021fd57e6ad3d185f20c877b03d0280e11570d3adfdbfe63f03c`.

Draft assets; access for the repository owner, not publicly published.

## Final handoff · WAITING_FOR_APPROVAL

- All six existing NPC 003–008 revised sequentially, exactly six Astra 6.2 Ultra roles, 36 internal PASS votes, 42 local clips, six editable Blender/Blockbench sets with atlas/UV/rig and source hashes. All six owner approval states remain NOT_GRANTED. 18 fully decoded, SHA-verified MP4 draft assets (normal, quarter-speed, feet close-up).
- Exact common-scale source checkpoint `16e040b0bfdf1dc569aab41cead51460ac593e11`; this registry records the delivery after the source commit. Current branch `feature/npc-lab-experiments`. [Per-clip source/hash registry](CLIPS.json), [draft review release](https://github.com/StorageStreamCut/roguelite-minecraft/releases/tag/untagged-c73b414110e5e0376ebe). All six media files sets verified on owner PC `D:\LastCitadel-NPC-Lab-GameTest\delivery\NPC-LAB-02-R2-release-media`.
- Quick review `NPC-LAB-02-R2-Six-NPCs-1x.mp4` (47.54 s, same owner PC folder), [exact excerpt source manifest](BATCH-SHOWCASE.json), SHA-256 `e913a2fae00d423b89f1bab848c66f1204d346ebd04cda924c1c63c54ca29d9e`. Optional zip `NPC-LAB-02-R2-008-qa-1798872280693842016-4beb2e2cbb02.zip`, SHA `4beb2e2cbb0276f1857e8c8720246aa07aa9a582dee238d40df20c52465bdde1`. [All six before/after](npc-008-chimney-sweep/review/batch-R1-R2-six.webp).
- Limitations: footage and contact checks are genuine Blender 4.3.2, not Minecraft or NeoForge client gameplay. Existing isolated lab has no compatible generic exhibit without changes to runtime; none made. Brief soft rag/left-sleeve/outer-wire contact exceptions documented per NPC 007/008, not hidden. No main modifications, no integration, no public release.
- **Exact next step:** STOP. The owner reviews the 18 videos and matched panels and either approves or returns specific NPC/clip defects. Do not start 009, a new batch, or integration without owner authorization. A successor fetches origin, checks current HEAD, dirty files, main and both registries; preserve previous approved NPC 001/002 and R1 archive. If returned, assign only the genuinely needed correction to current roles and re-review exact new source before changing approval status.

## Owner's quality gate
Each role examines actual D-R01–R04 .blend/.bbmodel/atlases, authentic 1×/0.25× D videos, approved walk-v2 actual source and playback, and prior Batch 02 footage before authoring. Differences in height and build must be visibly structural (not uniform scaled torsos); layered geometry and directional texture/materials, individual front/back/profile/three-quarter silhouettes. Every character's idle/start/walk/stop/turn and occupation actions revised with visible weight transfer, head/torso engagement, secured props, heel/toe contact, individual cadence, no masking by camera. Matched before/after, common light and scale, full body and close feet, normal and quarter speed. Clearly label Blender vs native Minecraft. Store source/compact images/hashes and verified release asset references; MP4 never in Git. Each NPC's handoff will record all six sign-offs and exact remaining limitations.
