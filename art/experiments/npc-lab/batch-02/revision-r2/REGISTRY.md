# NPC Lab · Batch 02 Revision R2 — IN_PROGRESS

Owner returned all six existing NPC 003–008 for revision. Baseline `cb74fbb2bf882aacf470b30cb0db5177e9711648` is preserved, not approved. The prior 12 videos and original editable sources remain unchanged. No new NPCs, no integration into runtime or other branches. Approved walk-v2 remains `91bcc5b5068d68dcc6f052f53ed29697dda41a5c`; D references `a6ad1a79ca6c6b98931d3d6b762ab0d2af3475b4`.

## Team and sequential assignment
Exactly six actual GPT-6.2 Astra agents, Ultra effort, all six working on each existing NPC in sequence. Roles and exclusive files: art direction/silhouette; body/clothes/prop geometry; UV/texture/material; rig/pivots/slots; staging/animation; independent QA/video. Each role may read but not overwrite another role's output. No next NPC before all six internal review sign-offs for the current one. Owner approval is required only after the whole revised batch is delivered.

| Existing ID | Name | State | Current next step |
|---|---|---|---|
| LAB-003 | Рута | IN_PROGRESS · INTERNAL PASS 6/6 | Internal motion and art accepted; final media encode/decode and draft upload pending |
| LAB-004 | Марек | IN_PROGRESS | All six now working on tall/slender redesign, pack, and gestures |
| LAB-005 | Весна | IN_PROGRESS | Waiting for internal LAB-004 review |
| LAB-006 | Ада | IN_PROGRESS | Waiting for internal LAB-005 review |
| LAB-007 | Мара | IN_PROGRESS | Waiting for internal LAB-006 review |
| LAB-008 | Иво | IN_PROGRESS | Waiting for internal LAB-007 review |

## Checkpoint · LAB-003 C

- Current [C source](npc-003-cobbler/) SHA-256 `.blend`: `f7ca7cce94e1692931b4e38c8c05da434ea8891879a15653b18058a0cbcdd59c`. Shape `596fc4c8`, UV `9f512864`, atlas `04f864e7`, motion `d662c3a8`. Seven revised local clips. [Six-role acceptance](npc-003-cobbler/review/acceptance.json). QA independently decoded both continuous chapters (456+492 real frames, 19.75 s) and viewed poses and prop/foot contacts. Technical and artistic internal gate PASS on one exact C SHA; finished MP4 packaging still pending.
- [Separate R2 draft release](https://github.com/StorageStreamCut/roguelite-minecraft/releases/tag/untagged-c73b414110e5e0376ebe) created; no public publication.
- Source and individual backups verified on PC. Actual motion review and six-role internal gate for 003 completed; 004 begins now with all six. Remaining for 003: final video package decode/transfer and draft links. No owner approval.

## Owner's quality gate
Each role examines actual D-R01–R04 .blend/.bbmodel/atlases, authentic 1×/0.25× D videos, approved walk-v2 actual source and playback, and prior Batch 02 footage before authoring. Differences in height and build must be visibly structural (not uniform scaled torsos); layered geometry and directional texture/materials, individual front/back/profile/three-quarter silhouettes. Every character's idle/start/walk/stop/turn and occupation actions revised with visible weight transfer, head/torso engagement, secured props, heel/toe contact, individual cadence, no masking by camera. Matched before/after, common light and scale, full body and close feet, normal and quarter speed. Clearly label Blender vs native Minecraft. Store source/compact images/hashes and verified release asset references; MP4 never in Git. Each NPC's handoff will record all six sign-offs and exact remaining limitations.
