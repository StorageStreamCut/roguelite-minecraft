# LastCitadel · NPC Lab · Batch 02 — WAITING_FOR_APPROVAL (R2 delivered)

**Owner did not approve this archived candidate.** The revised six-NPC package is now WAITING_FOR_APPROVAL with all internal gates passed; follow the separate [R2 revision registry](revision-r2/REGISTRY.md); prior models and media are preserved without changes. This document below records the previous review candidate, not an accepted batch.

**Exact source / draft target SHA:** `d91a63a3f4c803dd68231d2c87a046d3d5f179ba`. [Draft release: 12 verified videos (owner login required)](https://github.com/StorageStreamCut/roguelite-minecraft/releases/tag/untagged-33c0ff0211ce0444f2bb) · [Gallery](batch02-review.webp) · [Manifest](BATCH02-MANIFEST.json).

**Previous approved:** LAB-001/002, `91bcc5b5068d68dcc6f052f53ed29697dda41a5c`, unchanged. D reference: `a6ad1a79ca6c6b98931d3d6b762ab0d2af3475b4`. Main checked at `0df3a7271aa236572f5843d63819e8f6a400a4a3`; runtime and A/B/D untouched.

Exactly six separately launched Astra 6.2 agents (Ultra effort). Each held a distinct exclusive source directory; the 004 agent assembled the gallery, and the coordinator assembled the release after review, without authoring the individual NPC models. Context Mode 2.2.26 was used by all six; PC doctor passed. All compared actual D-R01–R04 sources/models/atlases/rigs and authentic D-R03/R04 videos at 1× and 0.25× before creating art. Original walk-v2 MP4s were not found; all agents inspected the actual accepted walk-v2 source and its newly rendered 1×/0.25× playback, not a purported historical/game recording.

## NPC and clip registry

| ID | Name / profession | Status | Editable sources | Normal / slow |
|---|---|---|---|---|
| LAB-003 | Рута, Сапожница | WAITING_FOR_APPROVAL | [npc-003-cobbler](npc-003-cobbler/README.md) | [1×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-003-Cobbler-1x.mp4) / [0.25×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-003-Cobbler-025x.mp4) |
| LAB-004 | Марек, Полевой аптекарь | WAITING_FOR_APPROVAL | [npc-004-apothecary](npc-004-apothecary/README.md) | [1×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-004-Apothecary-1x.mp4) / [0.25×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-004-Apothecary-025x.mp4) |
| LAB-005 | Весна, Стеклодув | WAITING_FOR_APPROVAL | [npc-005-glassblower](npc-005-glassblower/README.md) | [1×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-005-Glassblower-1x.mp4) / [0.25×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-005-Glassblower-025x.mp4) |
| LAB-006 | Ада, Пасечница | WAITING_FOR_APPROVAL | [npc-006-beekeeper](npc-006-beekeeper/README.md) | [1×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-006-Wax-Stair-1x.mp4) / [0.25×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-006-Wax-Stair-025x.mp4) |
| LAB-007 | Мара, Смотрительница Тисовых ступеней | WAITING_FOR_APPROVAL | [npc-007-undertaker](npc-007-undertaker/README.md) | [1×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-007-Mara-1x.mp4) / [0.25×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-007-Mara-025x.mp4) |
| LAB-008 | Иво, Трубочист | WAITING_FOR_APPROVAL | [npc-008-sweep](npc-008-sweep/README.md) | [1×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-008-Sweep-1x.mp4) / [0.25×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-33c0ff0211ce0444f2bb/NPC-008-Sweep-025x.mp4) |

### Clip IDs and durations
- **LAB-003**: `idle` (3 s), `walk` (1.12 s), `inspect_welt` (3.7 s), `buff_heel` (3.6 s), `start_to_walk` (0.75 s), `walk_to_rest` (0.78 s).
- **LAB-004**: `idle` (3.2 s), `walk` (1.28 s), `assess_specimen` (3.4 s), `arrival` (3.92 s).
- **LAB-005**: `idle` (2 s), `walk` (1.25 s), `start` (1.12 s), `stop` (1.12 s), `inspect_glass` (4 s).
- **LAB-006**: `idle` (4 s), `walk` (1.25 s), `start_walk` (1.25 s), `stop_walk` (1.25 s), `inspect_comb` (4.25 s), `work_bellows` (3.58 s).
- **LAB-007**: `idle` (3.2 s), `start_walk` (2.6 s), `walk` (1.3 s), `stop_walk` (2.6 s), `inspect_reeds` (3.8 s), `silent_salute` (4.3 s).
- **LAB-008**: `idle` (3 s), `walk` (1.08 s), `sight_flue` (3.33 s), `test_brush` (3.42 s), `passage` (5 s).

## Review and handoff

Completed: six editable .blend/.bbmodel sets, six original nearest pixel atlases, embedded/external PNG identity check, 32 actual named clips, individual front/side/back views, normal and quarter-speed Blender demonstrations (12 H.264 MP4s), gallery and source checksums. Per-NPC READMEs and validation files specify tested contact windows, props, animation limitations and tool workflows. Videos were fully decoded before release; GitHub draft Release Assets: all 12 uploaded names, sizes and SHA-256 digests verified. Public publication is not performed; the owner can inspect the draft while signed into GitHub. No MP4 is committed into Git.

Visual review: six distinct professions. Ada and Ivo have the strongest distant silhouettes. Ruta and Mara are more similar in shape, and small details such as Marek’s bottles may be difficult to identify from afar. D has stronger contrast on decorative seams and textile patterns; the current batch is more subdued. Different Blender lighting and pose prohibit definitive in-game size/readability judgments. No duplicate appearance was identified within this batch. Iterations addressed hair, apron contrast, prop/head and prop/thigh intersections; see each agent’s validation. These are experimental candidates, not an accepted or production-ready batch.

**Not tested:** native Minecraft/NeoForge integration, in-game locomotion/AI, actual Blockbench GUI import (JSON/rig structure was inspected instead). Blender recordings do not establish native animation or rendering quality. No core/feature A/B/D changes and no JAR rebuild because this branch contains art-only experiments.

**Exact next step:** stop. Owner reviews the gallery and 12 release assets; mark each NPC and its clips APPROVED only after explicit acceptance or return named items for correction. A successor must fetch origin, inspect the current HEAD/dirty files/main and this registry; keep accepted art unchanged, resume only genuinely pending changes, and use the exact source SHA above. Do not start a new NPC batch or integrate into the main mod until owner authorizes it. Public release publication also requires explicit owner authorization; the draft remains unpublished.

### Continuity checkpoints
- `83b7b174c79c62227b67495c71df3fafce09cd74`: initial exclusive assignments.
- `b373dc464a782ed5780352aa7307075997922832`: recovered authoring sets after shared cloud executor reset.
- `a6a698f9988b01f9c4b9f67ddad8395da89f1ec1`: revised six sources and gallery; IN_PROGRESS.
- The exact source commit at the top contains finished agent sources and manifests. The succeeding registry commit records the verified draft release and owner-review gate.
