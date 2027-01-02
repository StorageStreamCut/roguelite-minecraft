# NPC Lab · Batch 02 Revision R3 — IN_PROGRESS

Owner returned R2 without approval. Exact immutable R2 baseline `3f6e48d31a78221a6c4a96b60d4c76775ac5e0aa`. Approved D references `a6ad1a79ca6c6b98931d3d6b762ab0d2af3475b4` and LAB-001/002 walk-v2 `91bcc5b5068d68dcc6f052f53ed29697dda41a5c` remain protected. Fetched origin and verified clean owner checkout and cloud checkout; main `0df3a7271aa236572f5843d63819e8f6a400a4a3`. No new NPC IDs and no integration with A/B/D, AI, map or production build.

Six role handles requested as GPT-6.2 Astra / Ultra (actual runtime model not confirmed by interface), all through each NPC: art direction, geometry, material, rig/slots, motion, independent native QA. Separate per-role work directories and handoffs, ContextMode 2.2.26 mandatory. The coordinator handles audit, scheduling, integration and receipts only. All roles review actual approved sources and recordings plus R2 acceptance before authoring; R2 recordings were Blender Workbench, not Minecraft.

| ID | Name | State | Next step |
|---|---|---|---|
| LAB-007 | Mara, caretaker | INTERNAL_PASS 6/6 / E | Exact native proof and draft assets verified; owner NOT_GRANTED. |
| LAB-003 | Ruta, cobbler | IN_PROGRESS / gated | Wait for Mara native proof; retain 1.67 block height and individual character. |
| LAB-004 | Marek, apothecary | IN_PROGRESS / gated | Wait for Mara native proof; retain 2.11 block height; cautious gait. |
| LAB-005 | Vesna, glassblower | IN_PROGRESS / gated | Wait for Mara native proof; heavy gloves and real glass inspection. |
| LAB-006 | Ada, beekeeper | IN_PROGRESS / gated | Wait for Mara native proof; calm stride, careful bellows. |
| LAB-008 | Ivo, chimney sweep | IN_PROGRESS / gated | Wait for Mara native proof; loaded stride, spring-brush mechanics. |

## Gate

The isolated Minecraft Java 1.21.1 / NeoForge 21.1.269 test stand is available on owner PC. Mara E passed all six internal roles and independent real native movement (start/stop/turn, marked distance, floor contact, comparative export verification); exact native media verified in a separate R3 draft. The five other NPCs remain gated pending coordinator scheduling. If blocked, record exact technical blocker; Blender footage must never be treated as game evidence. Owner approval is NOT_GRANTED. No new batch or production integration.

## Next step

Mara E source and verified draft assets are complete internally. Wait for coordinator to advance LAB-003, then iterate through remaining five sequentially, all six roles on each. Checkpoint each candidate and place media only in release assets, with hashes and links; do not overwrite R2 or publish as a public release. Final candidate remains WAITING_FOR_APPROVAL only after completing the requested scope.

## LAB-007 Mara E - native internal checkpoint - 02.01.2027

- Source commit [2253beeb12c574c18d1f0204dd2590105fad939f](https://github.com/StorageStreamCut/roguelite-minecraft/commit/2253beeb12c574c18d1f0204dd2590105fad939f); [editable source and proof](npc-007-caretaker/README.md), [six-role acceptance](npc-007-caretaker/review/acceptance.json), [SHA256SUMS](npc-007-caretaker/SHA256SUMS). E source SHA ec79efb8d6d26751c724dde7a3e1f7e086406cd119f0cdd5c2e0cc3d753902aa, pose SHA 0bf708c9980f417d501261f6078d88d46bd3ea0a81367c9d4c41535e069a76c8; exact B geometry-only reference preserved, full B not claimed. C/D returned, no owner approval.
- Actual MC 1.21.1 / NeoForge 21.1.269: 25 takes, 8425 verified native PNGs, 10 MP4/8404 independently decoded VFR frames. Actual marked 4-block path both turns and contact, capture gaps disclosed.
- [Separate R3 draft, owner login required](https://github.com/StorageStreamCut/roguelite-minecraft/releases/tag/untagged-283407b8f5670363e659) (ID 507515710, draft=true, prerelease=true; no public publication). [Verified asset manifest](007-E-draft-assets.json), SHA256 af79d2b53e2c1cc0e025717addce48738e3f82faaf1f797153a6a936332c7458; each asset state uploaded, name/size/digest exact.

- [E-ec79efb8-body-main-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-283407b8f5670363e659/E-ec79efb8-body-main-025x.mp4) - asset 989160067, 12635343 bytes, sha256:ff6c35f9d203638d8a41374cf68b26a98a45d2d414d7ff51a6903e414c0ec85e.
- [E-ec79efb8-body-main-1x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-283407b8f5670363e659/E-ec79efb8-body-main-1x.mp4) - asset 989161266, 4467664 bytes, sha256:4c0d1f461aa49fa6e5b5e307e9d43d70138874f97f2cf99119745bd7e1f38513.
- [E-ec79efb8-feet-stop-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-283407b8f5670363e659/E-ec79efb8-feet-stop-025x.mp4) - asset 989161469, 234933 bytes, sha256:4826a8b81d2a00207883acd335219cc1bae56a89cccc8f965c0d085da0e9d0f4.
- [E-ec79efb8-feet-walk-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-283407b8f5670363e659/E-ec79efb8-feet-walk-025x.mp4) - asset 989161593, 1264314 bytes, sha256:b934e2195c343910c9b08faf7352352c5d2c61234ad5adb33524fc71f6ecce04.
- [E-ec79efb8-path-main-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-283407b8f5670363e659/E-ec79efb8-path-main-025x.mp4) - asset 989161726, 2524732 bytes, sha256:051aeb96240ea8592415543b140784f9999af626cc4d6d59c1ea9fd777408a85.
- [E-ec79efb8-path-main-1x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-283407b8f5670363e659/E-ec79efb8-path-main-1x.mp4) - asset 989161915, 859033 bytes, sha256:a3924d3f1225d541b78a0cc971fb4a15830e953a406dda4c247de0ba5c58cffd.
- [E-ec79efb8-path-right-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-283407b8f5670363e659/E-ec79efb8-path-right-025x.mp4) - asset 989162097, 2441540 bytes, sha256:38d87a7d0b243edfa326f51f4e33fbb533999c0864d2e8e0ee26d65491d35435.
- [E-ec79efb8-path-right-1x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-283407b8f5670363e659/E-ec79efb8-path-right-1x.mp4) - asset 989162459, 853977 bytes, sha256:ab843b7e3a0d87403d8eee51d3323a15d4d5204f3e60ac2c272c256baf38deca.
- [E-ec79efb8-work-salute-front-025x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-283407b8f5670363e659/E-ec79efb8-work-salute-front-025x.mp4) - asset 989162693, 2569916 bytes, sha256:028b8189ebd179a3d5421e1730ed1d64c03fdd40085501cbbf0d844cb84f01f5.
- [E-ec79efb8-work-salute-front-1x.mp4](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-283407b8f5670363e659/E-ec79efb8-work-salute-front-1x.mp4) - asset 989162819, 879043 bytes, sha256:a2dfaa2376792d2631ce6037cf1ee9ae951027e1e0e2a1b48a797e778ac1747a.
- [NPC-007-Mara-R3-E-ec79efb8-native-evidence.zip](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/untagged-283407b8f5670363e659/NPC-007-Mara-R3-E-ec79efb8-native-evidence.zip) - asset 989163118, 6372646 bytes, sha256:8a7e9c2a60c45adf56ad2cff7516d964ad7df6062d5caa05119eb4f199ef269d.
