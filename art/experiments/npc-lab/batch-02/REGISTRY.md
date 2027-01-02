# NPC Lab · Batch 02 — IN_PROGRESS

Branch: `feature/npc-lab-experiments`. Previous owner-approved walk-v2: `91bcc5b5068d68dcc6f052f53ed29697dda41a5c`. Pinned approved D source: `a6ad1a79ca6c6b98931d3d6b762ab0d2af3475b4` (D-R01–D-R04); main at start: `0df3a7271aa236572f5843d63819e8f6a400a4a3`. PC checkout A at `f62d3066` was clean on inspection after fetch; not switched or modified. No runtime / A / B / D integration.

## Registry and exclusive ownership

| ID | Profession | Directory | Status | Clips (actual IDs to verify) |
|---|---|---|---|---|
| LAB-001 | Фонарщик Прилива | `../walk-v2` | APPROVED | V2 walk, preserved |
| LAB-002 | Промерщица гавани | `../walk-v2` | APPROVED | V2 walk, preserved |
| LAB-003 | Сапожница | `npc-003-cobbler` | IN_PROGRESS | Pending |
| LAB-004 | Травник-аптекарь | `npc-004-apothecary` | IN_PROGRESS | Pending |
| LAB-005 | Стеклодув | `npc-005-glassblower` | IN_PROGRESS | Pending |
| LAB-006 | Пасечница | `npc-006-beekeeper` | IN_PROGRESS | Pending |
| LAB-007 | Смотритель кладбища | `npc-007-undertaker` | IN_PROGRESS | Pending |
| LAB-008 | Трубочист | `npc-008-sweep` | IN_PROGRESS | Pending |

Six independently launched GPT-6.2 Astra agents, Ultra effort, one exclusive directory each; coordinator owns only the registry/acceptance/handoff. Each agent must examine the actual D source art, model and rig, actual D 1×/0.25× motion and the approved walk-v2 references before making new art. Context Mode doctor on PC: PASS; isolated cloud Context Mode instances for each worker. No paid assets or other modifications to the owner's computer.

Next step: complete the mandatory reference gate, then deliver individual editable models and pixel atlas, walk/idle/action clips, views and normal/slow demonstration, followed by review and corrections. Report Blender preview as Blender, not Minecraft. Videos are Release assets (not committed). Batch approval requires the owner; do not integrate.

## Recovery checkpoint · IN_PROGRESS

The shared cloud executor restarted during early production and its former local volume was unavailable. The 91bcc5b approved pair and pushed assignment registry 83b7b17 were not lost. The same six agents restored their own designs and generated sources from their original working context; no approved NPC was rebuilt or changed. Individual source archives are independently backed up on the owner's project-only staging area before final animation rendering. Committed files at this checkpoint are work in progress, not an accepted art batch. Rendering is staggered, one thread per task. The next coordinator must retain these sources, use later per-NPC checksums when available, and only finish missing video, review, and release links.

## Review checkpoint · IN_PROGRESS

All six distinct editable NPC source sets are now present, and each embedded BB texture is identical to its external PNG. The 32 actual `.bbmodel` clip names are recorded below. All sources were backed up independently; video completion and Release Asset verification remain mandatory before the owner can approve the batch.

| ID | Name | Actual local clip IDs |
|---|---|---|
| LAB-003 | Рута | idle, walk, start_to_walk, walk_to_rest, inspect_welt, buff_heel |
| LAB-004 | Марек | idle, walk, assess_specimen, arrival |
| LAB-005 | Весна | idle, walk, start, stop, inspect_glass |
| LAB-006 | Ада | idle, walk, start_walk, stop_walk, inspect_comb, work_bellows |
| LAB-007 | Мара | idle, walk, start_walk, stop_walk, inspect_reeds, silent_salute |
| LAB-008 | Иво | idle, walk, sight_flue, test_brush, passage |

[Six-NPC review gallery](batch02-review.webp) is a montage assembled by the 004 agent from actual agent captures, not a game screenshot. Visual cross-check: distinct professions and props; Ada and Ivo have the strongest distant silhouettes. Ruta and Mara are closer to the D family of shapes, and Marek's small bottles may be difficult to read at distance. D has stronger contrast on trim and woven patterns; the new garments use more subdued decoration. Different Blender lighting and pose prohibit definitive in-game size/readability judgments. No duplicates identified within the batch. Final native Minecraft testing has not occurred.
