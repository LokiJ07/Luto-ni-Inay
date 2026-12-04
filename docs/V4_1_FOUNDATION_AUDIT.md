# v4.1 — Persistent Game Foundation: implementation audit and completion gates

Scope: M1 in docs/V5_MASTER_DEVELOPMENT_PLAN.md. All 68 approved decisions remain authoritative. This document refines implementation acceptance criteria; it is not a new feature approval or a completed release report.

## Baseline evidence (Alpha 1)
- Based on merged v4.0 RC2 plus master plan, not v3.
- PR #42, audited head 9e0acc39074221f74e4a8bc46624e240ccd47ac4, Android workflow 46551755658: new foundation browser test passed; legacy test stopped at outdated nine-shortcut count (new entry makes ten). iOS 46551755789 passed. Android native build and remaining 19-dish regression were not reached on that run. Navigation assertion corrected in 1146f13b15a06d913d0bcd5d72b368e41d812c99 to check exact ten IDs, including all nine legacy shortcuts; revalidation required.
- Alpha 1 implements separate life preview entry, three crop plots, adjustable active-only clock, sleep, raw legacy-key backup, validated basic schema, previous-good recovery and persistent harvest counts. It does not yet implement the complete unified profile, stock-based cooking, freshness or full world.
- Current monolithic inline HTML/SVG is retained to protect v4; a reusable core boundary is required before adding world renderer. No visual/device acceptance inferred from CI.

## Completion register (ordered implementation)
Status: Partial = prototype exists but exit requirements unmet; Missing = not implemented; Regression = existing legacy feature to preserve and revalidate.

| ID | Scope | Alpha 1 status | Required v4.1 exit evidence |
|---|---|---|---|
| F01 | Baseline/legacy compatibility | Regression | Exact Android/iOS green, 19 detailed recipes and classic modes, all six chapters, daily challenges, family memories, decorations, sound and navigation unchanged except intended additions |
| F02 | Dual entry and navigation | Partial | Direct title access, optional onboarding, clear distinction between teaching mode and persistent mode, back/return paths without lost state; post-story handoff hook now, full story continuation in v4.7 |
| F03 | Shared profile and migration | Partial | Inventory all legacy keys including luto-best* / quality, detailed-best, challenge, daily, family, celebrations, legacy-stage, household, utensils, theme, garden, home decor and prefs; preserve compatible values, report unsupported fields; idempotent migration and no duplicated household stock or balances |
| F04 | Save envelope and recovery | Partial | Versioned schema/profile ID/revision/timestamp/checksum, validated bounds and IDs, atomic commit/journal, prior-good recovery, backup before modifying legacy values, no overwrite of future-version data; recovery/rollback tested |
| F05 | Save slots and backup/import | Missing | Safe autosave, manual slots and local export/import interface or explicit gated deferral of full UI to later milestone; underlying slot isolation and validated import/export must exist before declaring shared save foundation complete |
| F06 | Canonical game clock | Partial | One life-mode clock, 12/24/48 min settings, 336-day calendar, midnight rollover and 06:00 sleep boundaries exactly once; pauses in menus, cooking, dialogue/background; persist on lifecycle and prevent wall-clock catchup |
| F07 | Clock performance | Partial | In-memory tick with bounded checkpoint writes, flush on action/exit/background, no DOM rebuild of unchanged crop art every second, no lost fractional time at transitions; deterministic tests including throttling |
| F08 | Item catalog and inventory | Missing | Stable IDs, quantity and unit, type, storage, freshness, provenance/batch; no negative or duplicate balances; inventory UI, clear capacity; explicit mapping from legacy grouped pantry packs to new stock without inventing quantities |
| F09 | Acquisition and currency bridge | Missing | Harvest, purchase, collect egg and prepared poultry pathways; integer centavo ledger and stable transaction IDs, legacy balance reconciled exactly once; tutorial allowance separate from life stock |
| F10 | Cooking recipe definitions | Missing | Data-driven ingredient requirements/yields/tools/stations/quality/steps and reserve outputs for all existing 19 recipes, distinguish grouped/prepared ingredients; inspect recipe-specific artwork and count continuity |
| F11 | Cooking transaction bridge | Missing | Reserve at start only after stock checks; atomic consumption and meal outputs; cancellation releases unused stock but not ingredients already transformed; interrupted run recover/resume or deterministic rollback; replay requires new inputs; no duplicate rewards |
| F12 | Meat/egg reserve | Missing | Dressed chicken portions (breast/wing/thigh/drumstick/back), pork portions and separated egg whites persist by recipe-specific use; future recipe can select compatible stored cuts rather than require another whole chicken; no graphic prep |
| F13 | Storage/freshness foundation | Missing | Pantry/refrigerator categories, batch age, in-game freshness decline, consume oldest suitable stock, warn/block expired food, no harsh loss; full furniture upgrades/preservation expansion in v4.4 |
| F14 | Farm data | Partial | Stable plot/crop IDs, planted day, growth, daily watering state, harvest count and yield; dry/wet/seed/sprout/mature/ready artwork reflects state; avoid repeated harvest, distinguish real-world teaching farm |
| F15 | Livestock bridge | Missing | Persistent egg packs and feed/care records integrated with life inventory; initial chicken coop interactions for v4.2, expanded species in v4.4 |
| F16 | Optional offline farm growth | Missing | Off by default, explicit opt-in, cap proposed at one growth day, no clock/income/NPC/event advancement, elapsed time validation, no repeated grant on reload or backward clock |
| F17 | Core module boundaries | Partial | Separate testable save/clock/inventory/farm/recipe adapter interfaces (bundled offline in Android/iOS/browser); avoid replacing established renderer; documented data schema and future module extension points |
| F18 | Renderer readiness | Missing | Canvas2D/WebGL comparison using representative sprite/lighting scene; log frame time/memory/touch/battery as measurable on device; choose based on evidence before v4.2, no production world claimed yet |
| F19 | Visual/HUD QA | Partial | Consistent palette and crop/ingredient icons, readable screens at small landscape sizes, accessible focus/touch, no overlapping title controls, clear status/recovery messages; compare actual captures, no invented screenshots |
| F20 | Release validation | Missing | Full green exact-head CI, deterministic tests, actual screenshots, offline and update-install test, physical-device review and signed release requirements where applicable; no premature merge |

## Source-level risks found during review
1. The life profile currently contains only minute, speed, plots and three stock counters. Legacy household money, pantry, achievements and story remain separate; raw backup alone is not a unified migration. Preserve legacy keys and introduce explicit compatibility adapter before changing authoritative storage.
2. Legacy homeEpoch and legacy garden use wall clock. Life preview clock uses active time. Do not claim a single clock across both until the life-mode route is isolated/bridged and legacy teaching behavior documented.
3. Existing consumeReserved deducts legacy pantry packs immediately at recipe start; no life transaction journal, no checkpoint/refund and no reserve output integration. Existing prepState is session-local. Implement reservation/consumption/output contract before connecting persistent stock to gestures. Never grant a full chicken's leftover cuts when the recipe only consumed pre-cut meat.
4. Current recovery can overwrite a parseable newer schema with older recovery data. Detect unsupported schema first, preserve raw data and block writes. Test storage failures and partial recovery; do not call initial backup a complete migration.
5. Current clock saves and refreshes full crop SVGs about once per second; avoid unnecessary storage writes/DOM churn. Current cap on elapsed time can lose time under throttling. Document active-time semantics and test suspend/resume.
6. Current farm has fixed plot-to-crop mapping and no planted-day/harvest-count metadata. Free starter seeds and growth durations 3/4/5 watered days are game-balancing placeholders, not agricultural facts. No season/weather dependency until later, but schema must allow it.
7. Direct entry exists, but current story epilogue only returns to recipe map; add explicit life preview handoff while retaining Continue cooking. Life mode currently returns to teaching recipe map, not stock-consuming cooking. Do not label as completed mode.
8. Original v4.0 production signing and physical-device acceptance remain outstanding; iOS simulator success is not real device proof. Existing app identity/signing key must be retained. No v5 runtime release yet.

## Suggested engineering passes (not additional major versions)
- Alpha 1 correction: navigation regression, safe unsupported-save handling, baseline tests and plan audit.
- Alpha 2: canonical save/profile compatibility adapter, version guards, clock lifecycle, item catalog and atomic inventory/currency ledger.
- Alpha 3: inventory UI, acquisition/storage/farm connection, freshness, offline growth and backup/import.
- Beta 1: recipe adapter and transactional stock cooking; all 19 recipes, portion/egg reserve, cancel/retry/reload and reward conservation.
- Beta 2: end-to-end integration, entry/epilogue, artwork/HUD refinements, renderer benchmark and platform validation.
- RC: complete exact-head regression, real visual review and physical-device acceptance; merge only when gates satisfied. Pass count flexible; all required gates must pass.

## Required adversarial tests
- Migrate populated v4 save twice; verify exact old progress/stock/balance and stable IDs; blank and damaged saves; future schema must remain byte-identical and read-only; failed writes; restore backup; slot isolation and malformed import.
- Reserve when insufficient stock; double tap; cancel before and after transformation; app kill during reserve/commit; retry/replay; switch modes; confirm input/output/portion conservation and no duplicate currency.
- Advance through midnight, 06:00, month 28 and year 336; change speed; sleep; pause cook/dialogue/menu and background; clock rollback; reload; offline grant once and default disabled.
- Plant/water/grow/harvest/reload all starter crops; mature crop cannot be harvested twice; unwatered day does not advance; batch freshness/storage and expired ingredient blocked; egg collection persists.
- All original 19 recipes in detailed mode plus classic/challenge/story regressions; verify actual screenshots of original and new modes at phone-sized viewport, input responsiveness, no JS errors and no runtime network.
- Benchmark world renderer before v4.2; verify physical-device install/update with save backup, performance and production signature separately.

## Explicit later milestones (do not scope-creep v4.1)
v4.2: full walkable isometric home/backyard, character customization, authored sprites and material textures, joystick/camera/collision, animated farm/coop and NPC schedule vertical slice.
v4.3: connected barangay, weather, world streaming and complete schedules.
v4.4: expanded livestock, relationships, economy, home customization and full storage/preservation upgrades.
v4.5: celebrations and album. v4.6: carinderia, mastery/batch, regional recipes/recreation. v4.7: additional story and regional progression. v4.8–4.9: whole-game polish and optimization. v5.0: verified official release.

No final release date or completion percentage assumed. All new visuals and data values require review; the 68 approvals are unchanged.
