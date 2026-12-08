# Luto ni Inay — v5.2.0-dev9 (development preview)

Original offline Filipino cooking and family-life game by LokiJ07. Cooking Journey retains 19 recipes and the legacy family story. Buhay Probinsya adds a persistent garden and inventory, walkable home, barangay and upland sitio, livestock, relationships, annual occasions, carinderia, mastery and a seven-chapter family story.

## Play and test

- Browser: open `app/src/main/assets/index.html` locally.
- Android 6.0+: download the debug APK from a successful candidate Actions run. Package ID remains `ph.lutonii.inay`; version code 65. Debug and production signing certificates are not interchangeable.
- iOS 16+: native WKWebView shell; CI produces an unsigned device archive and simulator app, not an installable signed IPA.
- Fully offline, local saves, no real-money purchases. Export life backups before changing builds; those backups do not include all legacy Cooking Journey data.
- Game quantities and recipes are simplified, not real-world instructions.

## v5.1 development preview

Build 57 adds a walkable garden lesson with collision-checked paths, joystick and keyboard input, tap-to-walk harvesting, a compact HUD and a separate harvest-basket recipe picker. The Build 56 RC5 branch is preserved. Existing persistent garden and recipe systems remain separate.

Build 58 adds source-specific illustrated shopping shelves, a persistent basket summary, checklist dialog and category filters for the recipe catalog and notebook. Build 57 passed both platform CI workflows; Build 58 requires fresh validation.

Build 59 adds mature crop silhouettes, selective harvesting visuals, textured paths and soil, avatar colors and hat, arm swing, harvesting pose, safer path entry and shared joystick preferences. Build 58 passed both platform CI workflows; Build 59 requires fresh validation.

Build 60 adds consistent contextual HUD styling, active recipe title, home wallet and reduced-motion-aware screen transitions. Build 59 Android had an SVG assertion error; the assertion is corrected and the full regression suite must pass again.

Build 61 follows the actual Build 60 screenshot review: portrait garden camera follows the player, overview toggle shows all patches, interaction markers are separated, home gains illustrated welcome scene, and portrait cooking HUD uses less vertical space. Build 60 passed both CI workflows; Build 61 requires exact-head validation and fresh visual acceptance.

## v5.2 cooking realism

Build 62 preserves the green Build 61 v5.1 branch and begins continuous thermal material rendering: stable meat silhouettes, changing surface colors and glaze, vegetable shrinkage, visible heat stress on meat and heated liquid sheen. Existing recipe contracts and save schema remain unchanged. Simulated visuals are not food-safety indicators.

Build 63 improves guided blade orientation and contact, independent settling of final cut pieces, wider partial-cut gaps and ingredient-specific diced colors. Gesture acceptance, quantities and checkpoint structure are unchanged. Build 62 passed Android 47648004615 and iOS 47648004627.

Build 64 adds measured pouring cups, liquid fill feedback, ingredient-specific transfer effects and progressively blended egg and marinade surfaces. Retains exact recipe quantities, optional seasoning behavior and swipe contracts. Build 63 passed Android 47763834976 and iOS 47763834978.

Build 65 gives timed frying, roasting, grilling, steaming and caramelization distinct material progression: roll crust, eggplant char, fritter browning, two-sided torta and inasal, melting sugar, rising puto and setting flan. Recipe timing and save contracts unchanged. Build 64 passed Android 47784854234 and iOS 47784854257.

## Candidate status

This is a test candidate, not a certified v5.0 release. RC5 includes the stacked cooking, world art, character motion, optimization and economy changes. The optimization baseline 1748965 passed Android and iOS CI; the economy and metadata baseline 4c2648a passed Android 47535635624 and iOS 47535635551. Build 56 adds full-recipe challenge parity, a garden discovery lesson, fifteen seasonal plots, grouped recipe cards and shopping scroll retention; exact-head validation is required. Exact candidate CI, production signing, upgrade tests, physical-device performance and visual acceptance remain separate gates. See [release checklist](docs/RELEASE_CHECKLIST.md) and [v5 plan](docs/V5_MASTER_DEVELOPMENT_PLAN.md). Procedural artwork, legacy/life save reconciliation, cinematic scenes and further planned gameplay remain incomplete.

The changelog below preserves earlier development history.

## Local tests
Install Python Playwright and Chromium: `pip install playwright`, `python -m playwright install chromium`, then `python tests/test_game.py`.

## v0.4.0
Illustrated recipe map with sequential unlocks (existing completion records retained), optional swipe rake, crop labels, garden and kitchen vector refinements, expressive mentor feedback, and persistent sound/tutorial preferences. Raking is optional and has no scoring or waiting penalty. No new recipes or character movement. Visuals are still programmatic SVG illustrations, not hand-painted production assets.

## v0.5.0
Swipe heat slider with recipe-specific target zones, recoverable overheating, ingredient-by-ingredient pan rendering, liquid pouring feedback, vegetable washing basin, stove flame animations, improved plated dish and collectible recipe cards. Existing completion records and preferences remain compatible. Heat is a simplified game control, not a real-world cooking temperature or safety guide. Visual/audio assets remain procedural.

## v0.6.0
Ten recipes, including turon, lumpia, pancit, monggo and leche flan. New wrapping, frying, egg cracking, custard mixing, caramel, filling and steaming interactions. Mastery unlocks cosmetic utensils; older saves remain compatible. Art, audio and recipe processes are simplified procedural game assets.

## v0.7.0
Relaxed mode remains untimed with optional guidance. Challenge and daily modes use a 120-second target and 90% accuracy; missed targets do not prevent recipe completion. Daily selection is based on the device's local date and unlocked recipes; one win per date, repeatable for practice. Cosmetic kitchen and garden themes unlock at 3 and 7 mastered recipes. Previous recipe progress is preserved. Illustrations and audio remain procedural; no real-device performance benchmark is claimed.

## v0.8.0
Polished illustrated HUD, improved mentor portrait, richer SVG food and environment shading, compact landscape layout, frame-coalesced gesture redraws and scene transitions. CI records real Adobong Manok browser gameplay: screenshots, a silent WebM recording, a contact sheet, and the playable HTML file. The preview is browser gameplay, not a physical Android recording. Art is still original procedural vector illustration.

## v0.9.0
Shared layered 2D food illustrations for all ten dishes, distinct meat cuts, tomato wedges, okra cross sections, vegetable chunks, noodles and plated presentations. Improved chopping visuals, raw ingredient feedback, steam, serving, and Inay's idle/approval/proud animation. The automated suite captures all ten completed dishes; the preview retains real Adobo gameplay video and HTML. Art remains procedural SVG rather than hand-painted raster assets. No change to gesture rules or save keys.

## v1.0.0-rc1
Release candidate: refined scenery and generated Foley, launcher icon, offline network blocking, immersive Android lifecycle and Back handling. CI checks ten recipes and preview captures, compiles debug and unsigned release APKs, verifies debug signature, checks manifest for no INTERNET permission and compares packaged game HTML with preview. Physical-device QA remains required. Optional manual Sign Android release workflow requires repository secrets LUTO_KEYSTORE_BASE64, LUTO_KEYSTORE_PASSWORD, LUTO_KEY_ALIAS, LUTO_KEY_PASSWORD. Keep the release key securely backed up; never commit it. Debug and production signatures differ; upgrading may require uninstalling the debug app, losing local saves. No production release is published by this workflow.

## v1.0.0-rc2
Twelve playable dishes, including simplified Bicol Express and Binignit. Recipe-specific weather, sky/soil, kitchen palettes, background ingredients, animated rain/banderitas/leaves/birds and quiet procedural ambience (follows sound setting). Fixed gesture layout and previous save keys retained. All recipe and environment screenshots captured by regression tests. Bounded retries for Maven rate limits. Recipe research: https://www.kawalingpinoy.com/bicol-express/ and https://ati2.da.gov.ph/ati-12/content/agrihain-binignit ; game versions are simplified, not cooking directions. Future design research: optional family requests, regional recipe collections, rotating celebrations. Not yet production signed or physically device tested.

## v1.0.0-rc3
Individual planting beds begin with seeds/planting material. Watering starts a 1.4-second sprout-to-grown progression per bed, with no extra action or long waiting timer. Harvesting begins after all three are ready. This is a stylized accelerated game animation, not a literal crop-growing timeline. Added garden plants, flower pots, fruit tree/trellis, moving hen, butterflies, background neighbors, sheltered rainy-day details, curtains and recipe-specific kitchen props; no change to gesture hit zones or saved recipe scores. Actual growth-stage screenshots and gameplay video added to CI. All art/audio remains procedural.

### RC3 stabilization
Growth updates only affected plant groups and always commits the ready frame. Cancelled or unrelated pointers cannot corrupt the active gesture; pending motion frames and growth are cleaned up when leaving a recipe or backgrounding. Mute suspends sound; recipe-specific mixing bowls and pre-cook heat previews correct misleading visuals. Caramel instructions match the existing gesture. Regression covers interruption, replay reset, and vessels. Growth-stage stills use a controlled browser clock, separate from the real-time gameplay video.

## v1.1.0-dev1
Adds Halo-Halo and Chicken Inasal, with eight new swipe interaction types: shave, layer, milk pour, topping placement, citrus squeeze, marinade coating, grill turn and annatto basting. Cold dessert skips heat. New summer merienda and sunset grill profiles, distinct glass, ice shaver and charcoal grill illustrations. Existing twelve recipes and saved scores retained. Regression plays all fourteen recipes and captures eight new action screenshots. Simplified cultural recipe adaptations, not real-world food-safety instructions. This is a development build, not production signed.

## v1.1.0-dev2
Five more dishes: Sisig, Kare-Kare, Cheese Puto, Ukoy and Chicken Pastil, expanding to 19 recipes. Adds minced pork, peanut mortar, steaming cups, fritter shaping and turning, chicken shredding, banana leaf filling and folding. Each has an individual environment and finished dish illustration. The same swipe-only model and sequential unlocks are retained, with new save keys for new dishes. Full regression and screenshot gallery extended to nineteen recipes. Simplified game recipes, not real-world food preparation or safety instructions.

## v1.2.0-dev1 — Family table
Optional requests from Inay, Tatay, Lola, Lolo, Ate and Bunso. All 19 dishes are assigned as character favorites; only unlocked recipes can be requested. Requests are always relaxed, and completing a requested meal records one persistent memory per character/dish, independent of score; replay cannot duplicate memories. Animated procedural portraits, personal dialogue and family serving scenes. Existing saves, daily challenge and recipe mastery are unchanged. Automated coverage includes first-time request, repeat, distinct character, abandonment and reload persistence. Future phases may use memories for home rewards and story chapters.

## v1.3.0-dev1 — Home progression
Six permanent home rewards unlock at 1, 2, 4, 6, 9 and 12 unique meal memories. Garden: herb corner, flowering trellis, family orchard. Kitchen: ceramic display, capiz-style window, heirloom cabinet. Independent equipment slots, no currency or spending, return to classic any time. Illustrations appear in actual cooking and garden scenes and preserve gesture lanes. Earlier mastery themes and utensil rewards remain separate. Tests use two genuinely completed requests for first unlocks and explicit high-memory fixtures for later milestone render checks.

## v1.4.0-dev1 — Special occasions
Six optional celebrations available anytime: Sunday lunch, birthday handaan, barangay fiesta, Noche Buena, family reunion, and rainy-day merienda. Three existing dishes per event, 18 unique event-dish milestones and six completion memories. Event-specific decoration and family reaction, persistent progress, return to event menu after serving. No timer, no mandatory calendar or network, no duplicate progress on replay, no cross-credit to ordinary meal memories. Tests complete Sunday lunch through real gestures and verify replay, abandonment, and saved progress. This phase reuses the 19 existing recipes rather than adding new recipes.

## v2.0.0-dev1 — Inay's Family Legacy
Six sequential story chapters connect the 19 existing recipes, six family characters, 19 meal memories and six celebrations. Existing achievements count toward story goals; no reset and no mandatory timer. Finale requires all 19 recipes, nine meal memories, two complete celebrations and a dedicated relaxed Adobo meal. Completion is persisted, unlocks a visible family keepsake and an epilogue, and never disables free cooking. Five recipe collections cover all 19 dishes by the game's regional inspirations and shared favorites. Regression covers gating, early chapter completion through real prior gameplay, fixture-backed later achievements, cancelled finale, real finale completion, reload and post-story cooking. This is a development build with procedural artwork and no production signing.

## v2.0.0-rc1 — Release-candidate polish
Responsive scrollable results and grouped map shortcuts, reset panel scroll on navigation, larger secondary choice targets, validated recipe IDs and finite score parsing. Finale replay keeps completion and unique rewards intact. Improved dessert ingredient illustrations, pre-steam batter and custard appearance, puto steam heat, mixing bowls, wrapped pastil serving vs shredded filling, edible root crop cues and tanglad silhouette; no duplicate Inay portrait when serving Inay. Android exit dialog guarded against duplicate back events. Regression adds small-landscape finale replay, result fit, navigation and invalid-ID checks. No new recipes; physical-device performance and production signing remain unverified.

## v2.1.0-dev1 — From farm to table
Title screen, how-to, Home navigation and developer credits for LokiJ07. Original local instrumental loop with plucked strings, flute and bass; separate saved music toggle, master sound toggle, background lifecycle handling. All 19 recipes have explicit supply lists: collect eggs or prepared poultry from the farm, buy meat and other groceries at the palengke or sari-sari store, then water and harvest garden crops as before. Virtual shopping allowance resets each recipe, no real money, no animal slaughter. Required supplies must be collected before cooking; replay retains the current recipe's supplies. Slicing now clips the actual ingredient illustration into separate halves with a tracked blade and timed separation, including pork mincing. Existing scores and recipe action totals retained. Regression and actual preview captures updated for the new navigation and acquisition phase. Original synthesized music is not a recording of acoustic instruments; quality and performance need real-device listening/testing.

### v2.1 navigation regression fix
Back from the recipe map returns to the title, while Back on the title exits via the native confirmation. Credits and instructions return to title. Updated regression expectations for that intentional navigation change, guarded hint toggling while selecting ingredients, and completed missing garlic/oil supply entries.

## v2.2.0-dev1 — Living farm & pantry, iOS foundation

Optional household savings accrue when serving completed meals. Feed the hens three times to gather an egg pack; stock up at the market or sari-sari store using saved virtual coins. Pantry stocks are capped at six packs per ingredient, and saved coins at 9,999. Reserve pantry supplies while gathering, consume only when starting a recipe, and cancel without losing reserved stock. Replay retains the current recipe supplies, as in v2.1. The per-recipe allowance and all 19 recipes, prior achievements and story remain available. No real purchases, animal slaughter or progression paywall. Permanent home garden plots now support kamatis, talong and kalabasa. Plant, water, watch staged growth over eight seconds, and harvest for savings. Progress is timestamp-based and survives reloads; these optional crops do not bypass the recipe's gesture steps. Regression checks growth, persistence, and single harvest rewards and captures garden screenshots. Richer farm art remains in development.

### iOS development

The same offline game HTML is bundled in an iPhone/iPad WKWebView app; minimum target iOS 16, landscape layout, safe-area constraints and persistent default WebKit data store. The iOS GitHub Actions workflow generates the Xcode project, builds an unsigned device app, boots and preflights the simulator, then runs a simulator UI smoke test for offline title/farm save persistence, and packages development artifacts if successful. On a Mac, install Xcode and XcodeGen, run `xcodegen generate --spec ios/project.yml`, open `ios/LutoNiInay.xcodeproj`, select a simulator or a signed device. For real-device installation choose your own Apple development team; TestFlight/App Store distribution needs paid Apple Developer Program membership and signing/provisioning. Unsigned device and simulator builds are not installable iPhone IPAs. iOS real-device touch/audio, save behavior on app updates, app icon and App Store readiness remain to be validated. Android and iOS local saves are independent; no cloud sync or migration is implied.

## v2.3.0-dev1 — Cooking motion (first increment)

Gesture-linked egg motion and shell separation with falling yolk; visible removed peel fragments; lifted rolls, golden transformation, animated oil bubbles and splash; continuous liquid stream and impact ripple. Existing recipes, action counts, gesture coordinates, progression and save keys remain unchanged. CSS effects include reduced-motion handling. Regression checks first-action transformations and captures cooking-fx screenshots. More food-specific art, audio and physical device QA remain outstanding. This branch is stacked on v2.2 and must not merge before the prerequisite CI passes.

## v2.4.0-dev1 — A living Filipino home

Optional living home hub links the recipe map, farm, family requests and customization. A saved local clock advances through morning, afternoon, evening and night every four minutes, with a rainy day every third game-day (day 2, 5, etc.). Six family members offer time-specific conversations and routine labels, with different visible residents and illuminated windows at night. Existing recipe-specific environments and story remain unchanged; no restrictions on cooking or farm access at night. Home clock updates stop when leaving the hub. The art is procedural and characters have simple ambient animations, not pathfinding or free-walking. Regression checks dialogue, time/weather, persistence and navigation. Device QA and signing remain outstanding.

## v3.0.0-rc1 — Release candidate

Android and iOS share all 19 recipes, six family members, six story chapters, celebrations, persistent farm/pantry and the living home. The RC adds a matching iOS launcher icon, restrictive offline content policy, refreshed home/garden state on foreground return, and an offline gameplay regression. The icon is generated from the existing Android artwork, with no external assets. On macOS run `swift ios/generate-icon.swift ios/Sources/Assets.xcassets/AppIcon.appiconset/AppIcon.png` before `xcodegen generate --spec ios/project.yml`. See [release checklist](docs/RELEASE_CHECKLIST.md). This is not a signed production release; physical-device performance, upgrade behavior and App Store acceptance remain unverified.

## v3.0.0-rc2 — Cozy color edition

Art direction: approved warm Filipino kitchen palette. Cream and wood surfaces, orange actions, green progress and farm cues, aqua accents, brighter produce and ube desserts. Food uses authored SVG shading, not a screen-wide saturation filter or generated background. All 19 recipe atmospheres have individually tuned colors; rainy and night scenes retain their own lighting. Kitchen backsplash, curtain details and market produce are updated. The original interactive artwork geometry, animation and recipe state remain intact. Dark burnt orange is used for white button labels to meet normal-text contrast; brighter orange is reserved for accents and food. Actual browser screenshot captures are included in the CI artifact (cozy-color, finished-dishes, environments and cooking-fx). The concept board is a visual reference, not a screenshot or a new game economy. See docs/ART_DIRECTION.md.

## v3.0.0-rc3 — Ingredient realism

Distinct authored SVG cut surfaces for garlic, tomato, okra, eggplant, papaya, ginger, squash, saba, carrot, onion, cabbage, chili, sweet potato and ube. Chicken and pork use different silhouettes and fat/bone details; shrimp has segmented anatomy. Binignit uses actual root crops, banana and jackfruit instead of squash placeholders. Prep and pan art use matching forms, with independent cut animations and unchanged action counts. Regression checks actual slice gestures and finished dish contents; ingredient-art screenshot captures are included in CI. Visual inspection and device QA still required; this is a targeted ingredient pass, not a full character/environment redraw.

## v3.0.0-rc4 — Natural farm and harvest

Shared authored botanical growth renderer for recipe gardens and the permanent home garden: underground bulbs/root crops, climbing ube, creeping kamote and squash vines, fruit-bearing shrubs, banana and papaya silhouettes, leafy vegetables and mung bean pods. Produce appears only as the relevant plant matures; roots are hidden until pulled out, and harvesting reveals the specimen with soil details. Larger prep artwork preserves the original touch targets. Farm growth remains accelerated for gameplay; not a horticultural simulator. Natural-farm screenshots and botanical-state regression tests added. Device QA and actual screenshot review pending.

## v3.0.0-rc5 — Family character edition

Six individually authored family portraits with different face outlines, hair, clothing details, age cues and proportions. Inay uses the same visual model in the HUD and family scenes. Calm, joyful, gentle and conversation expressions, subtle staggered blinking, a short celebratory motion and a mentor wave. Existing family dialogue, story, scoring and saves remain intact. All art is local SVG, no external images. Regression checks the cast identity, expression states, shared mentor and story scenes; captures are in family-art. These are stylized portraits and upper-body scene illustrations, not full-body walking or lip-synced animation. Actual render review and device QA required before release.

## v3.0.0-rc6 — Environmental art edition

Shared authored Filipino nipa-house illustration with front/side depth, layered thatch, window frames, bamboo fence, woven baskets and clay jars. Farm beds and terrain have layered edges and shadows; the kitchen adds counter depth, shelf supports and everyday utensils. Market stalls use angled canopies and produce crates; the sari-sari store has distinct packages. Day/night window lighting is preserved. All assets remain local SVG and original cooking coordinates are unchanged. Environment regression checks and screenshots are under environment-art. This is stylized 2D artwork with depth cues, not a 3D engine. Screen composition, HUD and compact landscape menus remain RC7 work. Actual render review and physical device validation still required.

## v3.0.0-rc7 — Kitchen interface edition

Full-screen title with existing authored art, distinct menu and cooking screen modes, a responsive recipe library and household navigation, a side-by-side living-home conversation layout, improved recipe book and supply screen. The active cooking HUD and completed-dish result retain their own layout and original SVG coordinate system. Menus no longer display stale cooking instructions or progress. Responsive regression tests and actual screenshot captures are in ui-polish. Final visual review and device QA remain required.

## v3.0.0-rc8 — Immersion edition

Heat-dependent simmer and oil bubbles, layered rising vapor, stirring ripples, distinct scene soundscapes for garden, rain, kitchen, simmer and sizzle, and an adjusted original instrumental mix. Everyday meal completion now includes a quality-sensitive Inay reaction without changing rewards or family-memory rules. Title art framing is refined. All audio and illustration assets are generated locally from authored code, offline. New regression checks and captures are under immersion. Physical-device audio, performance and visual review remain necessary. Feature freeze follows validation; official release signing is separate.

## v4.0.0-alpha1 — Detailed recipe preparation (development)

See [the 19-recipe roadmap](docs/DETAILED_RECIPE_ROADMAP.md). Detailed relaxed prep currently covers Adobo, Tinola, Pancit, Inasal, Tortang Talong and Leche Flan. Quick and timed modes retain v3 behavior. New interactive state and container art for whole dressed chicken, separated portions, recipe/reserve trays, egg cracking/separation, whisking, coating and custard straining. The other 13 recipes retain their original flow; additional realism within the six recipes remains planned. No production release until CI and visual/device QA.

## v4.0.0-alpha2 — Pork, vegetables and rolled snacks

Eleven relaxed-mode recipes now have initial detailed workflows. Sinigang and Bicol Express gain slab-to-portion cutting and a reserve tray; Sinigang gains tamarind straining. Pinakbet, Sinigang, Bicol Express and Lumpia have individual produce cutting and sorting. Turon gains lengthwise saba cuts and sugar coating; Lumpia gains minced vegetables and filling mixing. Both snacks use filling transfer, seam sealing and draining before serving. The classic mode and timed challenges retain v3.0 flows. Reserve portions are session-local, not persistent pantry items. Tests now exercise all eleven detailed recipes; CI and visual inspection must pass before merge. Eight other recipes remain for subsequent expansion.

## v4.0.0-alpha3 — Beans, desserts and steamed delicacies

Fifteen relaxed-mode recipes have initial detailed preparation. Monggo gains stone sorting, rinsing, soaking and accelerated softening; Binignit gains individual root/banana peeling, cutting and separate trays, plus cooked sago draining. Halo-Halo has individual topping cups used during assembly. Cheese Puto uses measured flour and milk, progressive batter mixing, filled molds and post-steam unmolding onto a rack. The final cake count matches the three prepared molds. Existing v3 quick/timed flows are unchanged. Tests cover all fifteen initial workflows; new CI and screenshot review are pending. Soaking, softening and cooling are compressed gameplay actions, not realistic timers or cooking instructions. Four recipes remain.

## v4.0.0-alpha4 — Complete initial recipe coverage

All nineteen relaxed-mode recipes now have initial detailed preparation stages. Sisig gains cooked pork dicing, onion/chili trays and collected calamansi juice transfer; Kare-Kare gains beef portions, vegetable blanching and peanut sauce mixing; Ukoy gains vegetable julienne, shrimp peeling, flour/water measuring, batter mixing and draining; Pastil gains cooked chicken shredding, aromatics, clean banana leaves and individual rice/filling portions. Quick and timed modes retain v3 flows. Preparation animations are stylized and compressed, not physical simulations or complete cooking instructions. All nineteen detailed playthroughs are included in regression tests. CI, visual continuity review and real-device QA remain required before a release.

## v4.0.0-beta1 — Ingredient continuity and gesture safety

Alpha3 and Alpha4 passed both platform CI. Beta1 improves chicken cut separation and size, egg shell opening and falling contents, flattened and coated eggplant art, and matches the three Inasal preparation groups to marinade/grill/serve. Tortang Talong now plates the three prepared portions, and Pancit uses cooked chicken strips. Detailed prep dispatch rejects stale, duplicate, pending or out-of-range actions. Regression tests cover all 19 recipes, incorrect tray transfers, duplicate cuts, pointer cancellation and session reset. This is targeted visual continuity work, not full ingredient conservation or physical simulation. Beta1 CI and rendered review remain pending.

## v4.0.0-beta2 — Kitchen interaction polish

Beta1 passed both Android and iOS CI. Beta2 adds pointer-following tilted bowls, visible transfer streams and filled/receiving/empty states for custard, tamarind, sago and monggo transfer scenes. Leche Flan pours the strained custard into the caramel-lined mold; Cheese Puto batter decreases as molds are filled. Inasal uses a calamansi juice collection stage and a separate marinade mixing bowl before coating the three chicken portions. Wire whisk artwork and gesture-responsive wrapper/leaf fold previews refine preparation. All 19 detailed recipes and classic workflows remain under regression; new tests assert transfer-state and marinade continuity. Liquid levels are stylized (not continuous volumetric physics); cooking times are accelerated. Beta2 CI and rendered review remain pending.

## v4.0.0-beta3 — Recipe accuracy review

Beta2 passed both platforms. Reviewed all nineteen detailed recipe flows and finished captures. Added Tinola/Pancit/Monggo individual vegetable preparation, bihon soaking/draining, roasted eggplant flattening, custard cooling/unmolding, and detailed Halo-Halo layering order. Updated intermediate pan and finished ingredient artwork. See [19-recipe audit](docs/BETA3_RECIPE_AUDIT.md) for per-recipe findings and remaining stylization. Both platform CI and rendered review pending; stable v3 remains untouched.

## v4.0.0-rc1 — Art direction and release validation

All earlier milestone heads (PRs 32–37) passed both platform workflows. RC1 replaces the shared kitchen background with seven palette/station variants: home, rainy day, fiesta, grill, dessert, summer and evening. Updated green/gold HUD, patterned backsplash, detailed cabinetry, ceramic jars, wider textured workboards, garden borders and serving plate rims. Added time-stable cut, peel, press and fold reveals with reduced-motion support. All 19 detailed recipes and classic mode are retained. New visual structure and animation regression assertions are included. RC1 CI and actual rendered review are required before merge; physical-device performance and production signing remain unverified.

## v4.0.0-rc2 — Final visual refinements

RC1 Android 46444830608 and iOS 46444830550 passed. Reviewed actual before/after captures and all nineteen plated dishes. RC2 removes overlapping legacy kitchen props, aligns curtains/weather with new cabinetry, enlarges preparation and serving artwork, adds shaded meat materials and woven serving mats, and refines canvas framing. Existing gesture coordinates and recipe logic are retained. New regression assertions cover all nineteen servings. JavaScript syntax passed; RC2 rendered review, platform CI, physical-device performance and production signing remain release gates.


Build 66 introduces optional tasting-spoon interaction for eight savory recipes, measured salt/pepper recommendations, feedback on over- or under-seasoning, and a bounded quality penalty when tasting is used. Legacy practice, inventory reservation and cooking-plan fingerprints are retained. Build 65 passed Android 47800017964 and iOS 47800018217. Require exact-head CI and visual/device review; sourness and sweetness adjustments are not yet implemented.


Build 67 gives all nineteen dishes recipe-specific serving profiles with twelve dishware categories, single-portion transfers, ladle/spatula art, finished sauce surface details and four-tier family/customer feedback. Build 66 passed Android 48053203415 and iOS 48053203322. Existing recipe quantities, swipe targets and saves are unchanged; adjustable sourness and sweetness remain pending. Require exact-head CI and actual visual/device review.


Build 68 adds reversible 50/75/100% dose selection before adding reserved vinegar (adobo), tamarind (sinigang) or brown sugar (binignit), checkpoint validation, a bounded mild-flavor quality penalty and seven recipe-specific sauce reduction profiles. Whole inventory units remain reserved and consumed when opened; no fractional refunds or extra portions. Heat cues and excessive-heat surface effects are gameplay approximations. Build 67 passed Android 48058639117 and iOS 48058638890. Require exact-head CI and actual visual/device review. Post-addition correction and other sweet recipes remain pending.


Build 69 adds procedural grip illustrations aligned to knife, stirrer, whisk and ingredient transfer handles; tongs and turner during hot-food gestures; staggered ingredient paths and liquid impact ripples; and separate synthetic action sounds for liquid, granules, leaves, paste and solids. Gesture validation, recipe contracts, save schema and inventory are unchanged. Build 68 passed Android 48080990891 and iOS 48080990840. Post-addition flavor correction remains pending. Require exact-head CI and rendered/device review.


Build 70 consolidates cooking realism with optional remaining-dose correction before a timed stir, recovery of needed set-aside salt/pepper before serving, finite pointer-coordinate validation and UI gesture isolation. Corrections use reserved units only, do not add score or duplicate ingredients, and preserve the cooking plan and checkpoint schema. Added gesture and regression checks in the existing 19-recipe legacy/full playthrough suite. Build 69 passed Android 48094203306 and iOS 48094203204. Require exact-head CI, rendered review and physical-device testing. Excess seasoning cannot yet be removed/diluted; correction availability depends on recipe timing.
