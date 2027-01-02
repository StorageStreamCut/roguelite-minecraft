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
