# v5.2.0-dev9 release gate

## v5.1 development gates
- Build 56 baseline 999af2a passed Android 47600899241 and iOS 47600899205; preserve its branch. Build 57 development preview requires exact-head CI, screenshot review and physical-device acceptance.
- Verify touch and keyboard movement, bed collision, no duplicate harvesting, basket recipe selection, responsive HUD and navigation cleanup.

- Build 57 (d44129e) passed Android 47605712116 and iOS 47605712059. Build 58 adds source-specific shopping and notebook filters; verify all acquisition routes, basket totals, sticky actions and responsive rendering.

- Build 58 (6a1206c) passed Android 47609779284 and iOS 47609779268. Build 59 adds garden art, crop maturity, selective harvest effects, avatar motion and saved joystick preference integration. Verify visual acceptance separately.

- Build 59 iOS passed; Android failed because Playwright inner_text cannot read an SVG group. Assertion corrected to SVG textContent in 185d9db. Build 60 includes shared HUD styling and screen-context transitions; exact-head Android and iOS CI required.

- Build 60 (2983c25) passed Android 47617368345 and iOS 47617368336. Actual screenshots showed unused portrait garden space, close markers, menu-heavy home and oversized portrait cooking panels. Build 61 corrects these layouts. Require fresh screenshot review, device acceptance and exact-head CI.

- Build 61 (119bf34) passed Android 47638196658 and iOS 47638196737. Preserve v5.1. Build 62 begins material rendering; verify all recipe modes, visual stages, checkpoint compatibility and physical device behavior.

- Build 62 (a0ddfda) passed both CI workflows. Build 63 adds guided knife contact and cut-piece feedback. Verify gesture playthroughs, cut geometry, reduced motion and screenshots.

- Build 63 (5a4428f) passed both platform CI workflows. Build 64 improves measured pouring and transfer effects; check all ingredient types, optional seasoning and mixing, then visually review actual outputs.

- Build 64 (a1b9c60) passed both platform CI workflows. Build 65 adds eight timed cooking material profiles, preserving legacy quick-practice rendering. Require exact-head CI and visual review.

## Verified baseline
- v4.9 commit b1baa01ad63e50a4b6c8c1709520657828f1f61e: Android 46612086324 and iOS 46612086339 succeeded.
- Candidate Android 5.0.0-rc5 / code 56; iOS 5.0.0 / build 56 (numeric native marketing version). Preserve package/bundle ID ph.lutonii.inay and save keys.

## RC5 candidate progression
- RC2–RC4 Android and iOS CI passed on their respective heads. RC5 optimization head 1748965 passed Android 47530473497 and iOS 47530473504.
- Build 54 (4c2648a) passed Android 47535635624 and iOS 47535635551, including economy and historical ledger compatibility. Build 55 corrects in-game title and credits metadata and requires exact-head green CI. No visual or physical-device acceptance is implied.
- RC5 native metadata and artifact naming must agree; both workflows run the metadata regression.

## Build 56 gameplay acceptance
- Build 55 passed Android 47539134634 and iOS 47539134685. Build 56 addresses player feedback: complete recipes in timed modes, random garden discoveries routed into the measured recipe basket, 15 seasonal plots with old 3/9 plot saves accepted, category-separated recipe selection, shopping scroll restoration.
- Discovery lessons are separate from persistent stock and can sample any matching dish; ordinary map unlock rules remain in place. Physical-device and user acceptance still required.

## Automated candidate gates
- Fullscreen baseline 6a8d426: Android 46801117887 and iOS 46801117983 passed. Mobile immersion 5ab9e21: Android 46803285382 and iOS 46803285391 passed. Visual refinement includes extended decorative terrain, material shading, cached palm crowns, window details, raw pork correction and local browser render comparison. Exact-head CI and real-device acceptance remain required. Procedural art is not yet final.
- Exact-head Android and iOS CI green; debug signature, package asset integrity and offline manifest.
- All 19 cooking recipes / 25 transaction variants, legacy modes, life save migration, backup slots, malformed saves, farming, inventory conservation, business and story gates, collision, input and screenshots.
- Native iOS simulator launch and persistence. Unsigned device archive is not a production IPA.

## Required real-device acceptance (not verified)
- Backup life progress before installation; retain existing installation if signer differs. Uninstalling can erase local progress.
- Upgrade from v4 with matching signer, clean install, airplane mode, lifecycle, sound, all regions, both cooking modes, long sessions and HUD on target Android; signed iOS update and landscape checks separately.
- Review real screenshots and gameplay, procedural sprites, cooking animations, cinematic scenes and audio. No measured FPS claim without device measurements.
- Resolve remaining plan gaps: shared legacy/life save and economy, genuine seamless streaming, new regional recipes, richer NPC schedules, completed art benchmark and physical QA.

## Signing and distribution
- Production Android signing requires original owner-controlled keystore and matching certificate. Credential availability unverified; no replacement key authorized. Debug APK is a test package only.
- iOS production signing requires owner Apple team and provisioning.
- Merge only after exact-head CI, accepted QA and release decisions. No stable tag or official production release until release gates are resolved.

## Living Province implementation
- Visual baseline eb134df: Android 46821648399 and iOS 46821648460 passed. Visual acceptance remains open.
- New outdoor gathering and fishing stations, finite per-day catches, chilled fish inventory, sale ledger and optional carinderia closure. Additional work on expanded livestock, NPC stories, dynamic economy and business automation remains required. New revision needs exact-head CI and device review.

## Botanical artwork refinement
- Living Province correction 4ff0145: Android 46832962200 and iOS 46832962189 passed.
- Distinct procedural foliage silhouettes for 19 crop types; shared garden and gathering artwork, recognizable produce and botanical atlas regression. Stylized approximations, not a field identification guide. Reference: https://plants.ces.ncsu.edu/plants/solanum-lycopersicum/ ; https://gardeningsolutions.ifas.ufl.edu/mastergardener/resources/plantid/vegetables/eggplant/ ; https://plants.ces.ncsu.edu/plants/cucurbita-maxima/ ; https://gardeningsolutions.ifas.ufl.edu/plants/edibles/fruits/papaya/ ; https://ati2.da.gov.ph/ati-4b/content/sites/default/files/2022-12/calamansi_final.pdf ; https://hvcdp.da.gov.ph/wp-content/uploads/2022/05/Indigenous-Vegetables-Guide.pdf . Exact-head CI and visual review pending.

## Shared progression bridge (schema 14)
- Baseline 887a815: Android 46896579343 and iOS 46896579450 passed before the bridge.
- Schema 14 preserves schema 13 raw backup and migrates the shared recipe journal without retroactive cash grants. Historical legacy score/quality keys seed one known completion, not an invented historical meal count.
- Both modes contribute to recipe completion/mastery; the shared journal is included in life backups. A first newly completed teaching recipe grants up to 1,000 centavos to the persistent wallet once, with no reward for migrated completions, life-cooked recipes, or replay. Teaching supplies and legacy household savings remain separate. No wholesale currency or stock conversion.
- Remaining dual-mode work: legacy family/occasion/story achievements and all settings in a single profile; unified legitimate household economy migration; replay/restore UX and full device upgrade QA. Exact-head CI required for this bridge.

## Permanent legacy achievement bridge (schema 15)
- Schema 14 baseline 9ece75c: Android 46902009965 and iOS 46902009708 passed.
- Schema 15 adds validated family meal memories, legacy celebration dish records and completed legacy chapter count to profile backups. Existing local legacy keys are retained and mirrored. Restoring an older life slot retains already earned legacy achievements; dated life calendar events remain separate. No money or stock granted for importing achievements.
- Regression covers migration backup, invalid keys, idempotence, reload and slot restore. Exact-head CI and actual device upgrade acceptance pending. Full legacy household economy and settings reconciliation remain open.

## Persistent kitchen heat and pause update
- Baseline 8ec3508 passed Android 47031493624 and iOS 47031493635. New candidate implements four accessible heat presets for timed thermal stages, low heat at half game progress, off without progress, bounded quality loss for overheating, and explicit save & exit preserving reservations and checkpoints. Cold assembly, soaking, marinade and cooling are not penalized. Heat settings are simulated, not real temperatures.
- Regression adds viewport bounds at 873×393, 393×873 and 800×360; actual control clicks, world-time/progress conservation, pause/resume and high/ideal heat screen captures. Exact candidate CI and physical-device acceptance remain required.

## Living world and family overhaul
- Baseline badbcb4 passed Android 47033916118 and iOS 47033916078. New candidate uses collision-checked, cached visibility routes, bounded catch-up movement and movement-facing for NPCs. Six family members follow exclusive indoor/outdoor rosters with time and weather, indoor depth sorting and activity animations. Nearby family conversation adds a once-per-day persistent family bond; optional field remains compatible with schema 17. Existing cooking requests and household economy are unchanged.
- Tests cover all six residents across seven weather days, path around a blocked building, actual night interior conversation, daily reward cap, and reload. Region changes still use scheduled placement and existing focus transitions; no genuine seamless streaming claimed. Exact-head CI and phone review remain open.

## Material, cast and cookware visual pass
- Baseline 82b363e passed Android 47040420938 and iOS 47040421152. New candidate adds distinct authored SVG stockpot, wok, llanera, ceramic mixing bowls, glass toppings and liquid surfaces. Cooked whole-chicken portions preserve prepared part silhouettes; blanching effects respect the live heat control. Region palettes and baked ground texture, attached roof fascia/gutters and differentiated family garments/hair/age details enhance the existing Canvas2D renderer without changing collision geometry.
- Regression verifies nine distinct cookware profiles, serving glass topping art, and the world visual pass marker, while existing thermal and world capture tests remain. Actual screenshot inspection, device performance and exact-head CI are still required; these are procedural authored graphics, not a fully hand-painted asset replacement.

## Province expansion
- Baseline b379dfe passed Android 47043820978 and iOS 47043821092. Added three reusable optional garden plots with six crop types, fictional dry/rainy seasons, rain-assisted growth, seasonal harvest bonus, and limited offline growth. New optional daily animal care tasks can grant one extra egg or milk after existing care. Added two reachable gathering stations for roots and greens, with ordinary daily collection limits and inventory/ledger integration. Existing three starter plots and legacy save schema 17 remain unchanged. Balancing is provisional; no real-world agronomy claims.
- Regression exercises seasonal planting/watering/harvest, bonus duplication prevention, persisted reload, and actual garden and livestock controls with capture. Physical-device and exact-head CI remain open.

## Gameplay expansion and long-term goals
- Baseline 11593bd passed Android 47048872491 and iOS 47048872478. Added four selectable carinderia menu sets, configurable opening/closing hours, current service menu persistence, customer preference labels and a business settings screen. Existing saved orders retain their original offer validation and fixed payouts. New orders cannot start outside service hours; reserved orders can finish.
- Added authentic-only regional mastery for three existing dishes (two completions and 80% best quality), eight optional non-monetary lifetime keepsakes, and three optional annual celebration preparation tasks. Expanded plots count toward the story harvest gate. Authentic completion counters start with this version, not inferred from old saves. No new recipes, dynamic pricing, automated staff, or physical celebration decoration changes claimed.
- Added regression for invalid hours, menu persistence across service days, out-of-hours order gate, optional preparation and reload, plus real menu/settings interaction captures. Exact-head CI and physical-device checks remain open.

## Final QA candidate and verified build handoff
- Exact baseline da944b82ca3b55ea8db7f08ccf6b3f246feb0926: Android 47051960798 (foundation, game, detailed prep, gameplay captures, Gradle, debug APK v1/v2 signature and offline manifest passed); iOS 47051960829 (unsigned device compile, native iPhone 17 Pro simulator offline launch and persistence passed). Android debug artifact 15694620190, gameplay preview 15693522090; iOS development artifact 15694121954. These artifacts belong to the baseline, not the new QA commit.
- Final QA patch: new management screens use fixed header/back and footer with bounded internal content scrolling; expanded plot illustrations represent seed/watered/sprout/growing/ready stages instead of displaying mature produce immediately. NPC movement considers still-unprocessed prior actors and reports pairwise foot collision status. Regression covers four small mobile viewport sizes, all six expanded crop stage profiles, and NPC-to-NPC separation. No new schema or gameplay economy changes.
- Release status: pending exact-head CI and actual screenshot inspection plus physical-device acceptance. Prior debug signer verified by CI, not confirmed to match installed v4; Android production key and iOS signing remain unverified. Do not merge or label stable yet. CI reports Node 20 action deprecation warnings, and Android JAR metadata signature warning; neither failed baseline build. Existing wider plan gaps remain (hand-painted assets, real streaming, new regional dishes, unified economy, automation, dynamic prices).

## Cooking accuracy correction after player feedback
- Exact QA baseline 3c8927e passed both platforms, but user acceptance identified inaccurate cooking. Tortang Talong is now a single mandatory whole-eggplant workflow in quick, detailed, challenge and persistent modes: grill whole, cool, peel charred skin, flatten with stem intact, crack/whisk eggs, add salt and pepper, coat, heat oil, individually load and fry, individually flip and finish, serve. Persistent simulated waits total 23 minutes. Distinct whole raw/charred/peeled art and first/second side frying visuals replace generic cut shapes. References: https://www.kawalingpinoy.com/tortang-talong/ and https://panlasangpinoy.com/filipino-vegetable-food-eggplant-omelet-tortang-talong-recipe/ .
- Final authentic simmer for measured pan/soup recipes uses the actual accumulated ingredients rather than replacing them with a generic dish. Legacy quick and classic contracts remain explicitly labeled; all 19 dishes still require culinary acceptance and full-flow review. The older checkpoint plan hash intentionally restarts incompatible torta prep with reservation intact. New actual gesture tests in quick and detailed paths and cross-mode order assertion; exact-head CI and visual inspection pending. No merge or production release.

## Default measured recipe journey and inasal correction
- Complete ingredients now defaults on for relaxed detailed Cooking Journey, independent of persistent inventory. Every recipe gathers its measured ingredient contract through teaching shopping, then runs the same measured preparation plan used in the persistent kitchen. Legacy detailed and quick practice remain explicitly selectable; existing teaching balances and pantry packs are not converted. Teaching mode does not advance the persistent day clock. New test launches actual Adobo shopping and verifies measured stage plan; legacy detailed tests explicitly select legacy practice.
- Chicken inasal detailed and authentic flows now split grilling into first and second sides (15+15 game minutes), with annatto basting between them and intermediate partial-grill art. Reference: https://www.kawalingpinoy.com/chicken-inasal/ . Other recipe-specific process and continuity issues remain under review; no assertion of culinary validation of all 19. Latest exact-head tests pending.

## All-recipe culinary audit
- See docs/RECIPE_CULINARY_AUDIT.md for 19 recipe sources and household-variant acceptance criteria. New measured stock catalog and chronological stages; schema 18 migration preserves older raw saves and returns changed pending authentic reservations. Android 47064545811 failed the generic torta replay test; corrected the missing test handlers. Exact-head CI pending; no merge or production APK claimed.


Build 66 introduces optional tasting-spoon interaction for eight savory recipes, measured salt/pepper recommendations, feedback on over- or under-seasoning, and a bounded quality penalty when tasting is used. Legacy practice, inventory reservation and cooking-plan fingerprints are retained. Build 65 passed Android 47800017964 and iOS 47800018217. Require exact-head CI and visual/device review; sourness and sweetness adjustments are not yet implemented.


Build 67 gives all nineteen dishes recipe-specific serving profiles with twelve dishware categories, single-portion transfers, ladle/spatula art, finished sauce surface details and four-tier family/customer feedback. Build 66 passed Android 48053203415 and iOS 48053203322. Existing recipe quantities, swipe targets and saves are unchanged; adjustable sourness and sweetness remain pending. Require exact-head CI and actual visual/device review.


Build 68 adds reversible 50/75/100% dose selection before adding reserved vinegar (adobo), tamarind (sinigang) or brown sugar (binignit), checkpoint validation, a bounded mild-flavor quality penalty and seven recipe-specific sauce reduction profiles. Whole inventory units remain reserved and consumed when opened; no fractional refunds or extra portions. Heat cues and excessive-heat surface effects are gameplay approximations. Build 67 passed Android 48058639117 and iOS 48058638890. Require exact-head CI and actual visual/device review. Post-addition correction and other sweet recipes remain pending.


Build 69 adds procedural grip illustrations aligned to knife, stirrer, whisk and ingredient transfer handles; tongs and turner during hot-food gestures; staggered ingredient paths and liquid impact ripples; and separate synthetic action sounds for liquid, granules, leaves, paste and solids. Gesture validation, recipe contracts, save schema and inventory are unchanged. Build 68 passed Android 48080990891 and iOS 48080990840. Post-addition flavor correction remains pending. Require exact-head CI and rendered/device review.


Build 70 consolidates cooking realism with optional remaining-dose correction before a timed stir, recovery of needed set-aside salt/pepper before serving, finite pointer-coordinate validation and UI gesture isolation. Corrections use reserved units only, do not add score or duplicate ingredients, and preserve the cooking plan and checkpoint schema. Added gesture and regression checks in the existing 19-recipe legacy/full playthrough suite. Build 69 passed Android 48094203306 and iOS 48094203204. Require exact-head CI, rendered review and physical-device testing. Excess seasoning cannot yet be removed/diluted; correction availability depends on recipe timing.
