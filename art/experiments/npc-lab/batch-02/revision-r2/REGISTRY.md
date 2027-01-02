# NPC Lab · Batch 02 Revision R2 — IN_PROGRESS

Owner returned all six existing NPC 003–008 for revision. Baseline `cb74fbb2bf882aacf470b30cb0db5177e9711648` is preserved, not approved. The prior 12 videos and original editable sources remain unchanged. No new NPCs, no integration into runtime or other branches. Approved walk-v2 remains `91bcc5b5068d68dcc6f052f53ed29697dda41a5c`; D references `a6ad1a79ca6c6b98931d3d6b762ab0d2af3475b4`.

## Team and sequential assignment
Exactly six actual GPT-6.2 Astra agents, Ultra effort, all six working on each existing NPC in sequence. Roles and exclusive files: art direction/silhouette; body/clothes/prop geometry; UV/texture/material; rig/pivots/slots; staging/animation; independent QA/video. Each role may read but not overwrite another role's output. No next NPC before all six internal review sign-offs for the current one. Owner approval is required only after the whole revised batch is delivered.

| Existing ID | Name | State | Current next step |
|---|---|---|---|
| LAB-003 | Рута | IN_PROGRESS | Real reference gate, design for short sturdy silhouette; geometry/material/rig/motion/QA in sequence |
| LAB-004 | Марек | IN_PROGRESS | Waiting for internal LAB-003 review |
| LAB-005 | Весна | IN_PROGRESS | Waiting for internal LAB-004 review |
| LAB-006 | Ада | IN_PROGRESS | Waiting for internal LAB-005 review |
| LAB-007 | Мара | IN_PROGRESS | Waiting for internal LAB-006 review |
| LAB-008 | Иво | IN_PROGRESS | Waiting for internal LAB-007 review |

## Owner's quality gate
Each role examines actual D-R01–R04 .blend/.bbmodel/atlases, authentic 1×/0.25× D videos, approved walk-v2 actual source and playback, and prior Batch 02 footage before authoring. Differences in height and build must be visibly structural (not uniform scaled torsos); layered geometry and directional texture/materials, individual front/back/profile/three-quarter silhouettes. Every character's idle/start/walk/stop/turn and occupation actions revised with visible weight transfer, head/torso engagement, secured props, heel/toe contact, individual cadence, no masking by camera. Matched before/after, common light and scale, full body and close feet, normal and quarter speed. Clearly label Blender vs native Minecraft. Store source/compact images/hashes and verified release asset references; MP4 never in Git. Each NPC's handoff will record all six sign-offs and exact remaining limitations.
