# Luto ni Inay v5.0 — Buhay Probinsya
Master game design, technical specification and development roadmap
Approved design baseline: 68 decisions from seven user-approved phases. Implementation status: planned, not shipped.

## Product promise
A free, offline Filipino cooking and life simulation. Food, family, culture and community are the heart of the experience. Two entry paths share one profile: Cooking Journey retains the original 19 recipes, six story chapters and detailed cooking; Buhay Probinsya is available immediately with an optional orientation, and after the original story via a natural family epilogue. Neither mode locks the other. No mandatory completion, aging, starvation, business operation, or irreversible missed-event punishment. Returning to Cooking Journey remains possible at any time.

## Locked decision register (68/68)
### Core identity
| ID | System | Approved decision |
|---|---|---|
| 01 | Access | Immediate access to Buhay Probinsya plus natural transition after Cooking Journey. |
| 02 | Time | Automatic time; pause during cooking and dialogue. |
| 03 | Day length | Adjustable game speed. |
| 04 | Exploration | Free walking and optional fast travel. |
| 05 | Occasions | Independent in-game calendar plus optional real-world seasonal events. |
| 06 | NPC life | Daily routines, relationships, requests and personal events. |
| 07 | Difficulty | Balanced economy, optional challenges, no harsh penalties. |
| 08 | Recipe discovery | Learn from family, neighbors, regional festivals and exploration. |

### World and progression
| ID | System | Approved decision |
|---|---|---|
| 09 | Art | 2.5D isometric, depth and shadows. |
| 10 | Scale | Medium connected barangay, expandable areas. |
| 11 | Player | Custom name, gender, hairstyle, skin tone and clothing. |
| 12 | Cast | Family, relatives, neighbors and visitors with individual stories. |
| 13 | Crops | Different realistic growth durations, seasons and optional upgrades. |
| 14 | Livestock | Expandable animal care and livestock system. |
| 15 | Aging | No aging; timeless cozy experience. |
| 16 | Home | Expand and customize house, garden and farm layout. |
| 17 | Relationships | Friendship, family bonds and community reputation. |
| 18 | Purpose | Meaningful family life, personal goals and community milestones. |

### Daily life
| ID | System | Approved decision |
|---|---|---|
| 19 | Cooking stations | Home kitchen, outdoor stations and festival kitchens. |
| 20 | Acquisition | Farming, fishing, gathering, shopping and NPC exchanges. |
| 21 | Freshness | Gradual freshness decline; storage and preservation; no harsh penalties. |
| 22 | Meat | Market purchases and responsible livestock raising with non-graphic preparation. |
| 23 | Energy | Gentle energy and meal/rest benefits; no starvation. |
| 24 | Weather | Affects farming, fishing, routines and atmosphere. |
| 25 | Income | Sales, requests, cooking orders and optional food business. |
| 26 | Business | Start a small carinderia and optionally expand. |
| 27 | Dialogue | Contextual dialogue, personal stories, requests and event conversations. |
| 28 | Saving | Autosave, manual slots, offline backup/import. |

### Calendar, events and story
| ID | System | Approved decision |
|---|---|---|
| 29 | Calendar | 12 months, 28 days each; recurring celebrations. |
| 30 | Missed events | Continue naturally; alternate opportunities; no permanent punishment. |
| 31 | Preparation | Optional preparation affects decorations, food, dialogue and rewards. |
| 32 | Birthdays | Family, NPC and customizable player birthday. |
| 33 | Album | Interactive scrapbook with photos, recipes, memories and personal notes. |
| 34 | Regions | Expand via story quests, visitors and regional cooking journeys. |
| 35 | Recreation | Fishing, traditional games, festivals, contests and family activities. |
| 36 | NPC stories | Multi-stage stories, meaningful choices, changing relationships and recurring follow-ups. |
| 37 | Story | Multiple new chapters; unlimited daily life remains available. |
| 38 | Endgame | Unlimited life with evolving personal goals, community milestones and recurring events. |

### Economy and carinderia
| ID | System | Approved decision |
|---|---|---|
| 39 | Currency | Philippine peso transactions; separate non-purchasable achievement rewards. |
| 40 | Pricing | Balanced dynamic prices based on season, supply and occasions. |
| 41 | Mastery | Detailed, simplified and batch cooking unlocked through mastery. |
| 42 | Service | Optional manual service; automation unlocked via upgrades. |
| 43 | Helpers | Family assistance and optional hired helpers with individual skills. |
| 44 | Hours | Custom hours and optional days off. |
| 45 | Customers | Preferences, budgets, relationships, routines and special orders. |
| 46 | Setbacks | Balanced expenses, recoverable losses, no permanent bankruptcy. |
| 47 | Unsold meals | Safe storage, household use, sharing or donation before freshness declines. |
| 48 | Expansion | Optional customizable layout, equipment, menu and decorations. |

### Art, HUD and controls
| ID | System | Approved decision |
|---|---|---|
| 49 | Characters | Stylized natural proportions, expressive portraits. |
| 50 | Environments | Detailed isometric layered depth, textures and dynamic lighting. |
| 51 | Camera | Smooth follow, adjustable zoom, cinematic transitions. |
| 52 | Movement | Analog movement, eight-direction animations and smooth turning. |
| 53 | Controls | Adjustable placement, size, opacity and accessibility. |
| 54 | Cooking UI | Dedicated close-up interface, smooth transitions and shared inventory. |
| 55 | Ambient animation | Reactive plants, animals, NPCs, water, lighting and weather. |
| 56 | Dialogue presentation | Expressive portraits, contextual gestures, cinematic major events. |
| 57 | Audio | Adaptive original music, environmental audio and detailed cooking effects. |
| 58 | Performance options | Quality presets, adjustable effects, FPS limits and battery saving. |

### Technical strategy
| ID | System | Approved decision |
|---|---|---|
| 59 | Architecture | Dedicated world renderer, retain existing cooking system. |
| 60 | Loading | Stream nearby areas, seamless outdoor movement, smooth indoor transitions. |
| 61 | NPC simulation | Full nearby simulation with lightweight background schedules. |
| 62 | Offline progress | Active play progression with optional limited offline farm growth. |
| 63 | Migration | Preserve compatible v4.0 progress with backup and recovery. |
| 64 | Assets | Consistent authored sprites, layered environments, procedural effects. |
| 65 | Distribution | Android and iOS plus desktop/browser testing build. |
| 66 | Monetization | Completely free offline game, no ads or mandatory purchases. |
| 67 | Development | Polished playable vertical slice, then expand with loop engineering. |
| 68 | Quality gate | Green CI, gameplay regression, visual review and physical-device validation. |

## World and daily loop
Proposed first map: family home (bedroom, kitchen, dining), backyard garden, chicken coop and connecting lane. Expand via connected roads into neighbors' homes, plaza, public market, sari-sari store, community hall, fruit grove, and riverside with a bridge. Subsequent areas unlock through exploration and stories; fast travel only to discovered, safe destinations. Outdoor chunks share world coordinates, collision and navigation. Interiors use smooth transitions and restore safe entry/exit positions. No invisible walls through paths or impossible river crossings. Medium-sized rather than sprawling. Family Inay, Tatay, Lola and Bunso retain their established identities; add distinct neighbors, visitors and relatives progressively. Define original character references, schedules and favorite food data before art production.

Daily loop: wake, check calendar/weather, harvest or shop, cook at a permitted station, eat/share/sell, socialize or explore, return home and sleep. Free choice of activities. Time pauses for cooking, dialogue, menus and major cinematics; no offline calendar catch-up. Proposed speed options 12/24/48 real minutes per in-game 24 hours (normal 24), excluding pauses. Morning 06:00–11:59, afternoon 12:00–16:59, sunset 17:00–18:59, night 19:00–05:59. At 06:00 next-day routines start; midnight rolls date once; sleep advances to next 06:00, without replaying day ticks. These exact hours and presets are defaults proposed for balancing, not additional user approvals. Day/night lighting interpolates; shop hours, NPC routes, ambient sound, animals, rain and crop updates use the same clock. Rain can water exposed plots; sheltered plots behave separately. No destructive weather penalties.

## Cooking and inventory contract
Retain all 19 v4 recipes: Adobong Manok, Sinigang, Tortang Talong, Tinola, Pinakbet, Turon, Lumpia, Pancit Bihon, Ginisang Monggo, Leche Flan, Bicol Express, Binignit, Halo-Halo, Chicken Inasal, Sisig, Kare-Kare, Cheese Puto, Ukoy, Chicken Pastil. Keep classic and detailed modes; add mastery-based simplified/batch cooking only after verified unlock. In Cooking Journey, teaching ingredients and accelerated farming must not generate unlimited persistent supplies. Proposed rule: story/tutorial uses a separate teaching stock ledger; rewards may transfer through explicit capped grants; life-mode cooking uses persistent stock. Shared unlocks, mastery, achievements and legitimate earnings remain unified.
- Stable item IDs, units, freshness, storage location, provenance and batch IDs. Inventory changes are atomic transactions; reserve inputs on recipe start, commit only valid consumption/output, release unused stock when canceling, prevent replay/duplicate completion. Interrupted cooking recovers from persisted transaction checkpoint. No free food or money through restart or mode switching. Track dressed poultry portions and reserved cuts; keep them usable in later meals. No graphic animal preparation; Tatay or market handles it off-screen.
- Recipe definitions specify ingredients, yields, tools, station requirements, steps, shape transitions, reserve outputs, quality and mastery. Visual state must match the actual ingredient quantities; prepared egg, bowls, wrappers, cutting and final serving stay continuous.
- Freshness declines by simulated time, storage and food type; UI warns and blocks serving spoiled food. Expired food becomes non-edible waste/compost; no starvation. Storage and preservation are in-game abstractions, not real food safety advice.
- Farm plots persist seed type, planted day, growth, water and harvest count; crop stages measured in game days and tuned for gameplay. Livestock feed/care, eggs and shelters persist. Optional offline farm growth defaults OFF; proposed cap one in-game day's growth per absence, no calendar, income or NPC changes; clamp negative time and repeated clock changes. Validate offline grant once. Exact caps/values are provisional.

## Calendar, events and stories
336-day year (12 x 28), seven-day week; recurring Sunday lunch, barangay fiesta, birthdays, harvest festival, Noche Buena Dec 24, Christmas Dec 25, New Year/Media Noche on last day of in-game December (28). Optional local real-world seasonal bonuses are separate, opt-in, offline, never gate permanent content. Fictional fiesta and NPC birthdates set in content manifest; player birthday validated to the 28-day calendar. Event instances keyed by year/event ID; stages announcement, preparation, celebration, memory, aftermath. Optional preparations change food, decorations, dialogue and reward, not existence of the celebration. Missed events recur with alternate ways to earn recipe/memory. No duplicate rewards on reload/clock changes.
NPC schedule uses deterministic time blocks, safe route transitions, weather variants and event overrides. Nearby NPCs pathfind and animate; distant ones calculate logical location and task. Personal quests are branching but recoverable; family, friendship and community reputation tracked separately (no romance system required). Album uses local artwork/captured in-game scenes, recipe cards, notes and event history; avoid relying on device camera. Additional regional recipes require research, household-variant labeling, bespoke preparation, tests and cultural sensitivity. Candidate dishes: Bagnet, Dinengdeng, Vigan Empanada, Laing, Pinangat, Humba, Puso, Piaparan and Tiyula Itum; exact list unapproved. Post-story epilogue opens free life while original story remains replayable. New chapters are optional additions, not a final lock.

## Economy and carinderia
Use integer centavos internally; display pesos. Separate achievement rewards never purchasable or exchangeable into cash without an explicit design change. Data-driven prices bounded by seasonal/supply/event modifiers; no punitive scarcity. Ledger records transaction ID, cause, amount, items and day. No mandatory operating costs while a business is closed, no permanent bankruptcy; recover through starter crops, requests and modest grants. Initial values and balance calibrated via deterministic simulations.
Optional home stall -> neighborhood carinderia -> family restaurant -> community favorite, with player-chosen expansion. Plan menu, reserve ingredients, cook single or mastered batch, open/custom hours, serve manual or unlocked automation, close and review ledger. NPC demand varies by preferences, budget, schedule, relationship and events. Helpers have skills, wages/availability and assignment capacity. Safe unsold meals return to storage, household, share or donation. Prevent duplicated sale, negative stock and payouts after closing; business automation cannot run with unavailable ingredients. Food quality is freshness + preparation skill + consistency; show feedback rather than hidden punishment. Special orders have recoverable deadlines. Level labels, pricing and rewards are proposed tuning, not approved numeric constants.

## Art bible and animation quality
Retain approved palette: cream #F8E9D2, bamboo #D6B77A, wood #C68B59, dark wood #7A4E2D, leaf #6FBF5F, vegetable green #3F8F4E, aqua #6ECEDA, sky #8FD3FF, tomato #E2553D, carrot #F38B2A, gold #F2C14E, ube #9A6DD7, pink #F5A3B7, coconut #FFF5DF, sunset #E99B76, midnight #354563. Distinct combinations by location; avoid monochrome beige and excessive saturation. Stylized natural-proportion humans, authored consistent sprites, distinct faces and portrait expressions; layered nipa/bamboo architecture, grounded shadows, tropical flora, water and real material detail. Design sheet for scale, isometric projection, palette, pivots, contact shadows, outline/lighting, atlas packing and animation cadence. Use original or license-cleared artwork/audio and document provenance. No stock/AI placeholder promoted to final art. No change to v4 art without comparison captures.
Eight-direction locomotion with analog input, acceleration, turn blending, idle/walk/run, planting/watering/harvest, carry, feed/pet, cook, gesture, eating, celebration and sleep. Shadows under feet, depth sort by world contact point, foreground occlusion and roof hiding when indoors. Responsive joystick/buttons with reposition/size/opacity, safe areas, reduced motion and scalable readable HUD. Camera follow, zoom limits, collision-safe transitions. Clock/calendar, weather, pesos, energy and contextual interact visible; no obstructive tutorial; dedicated cooking view pauses world and restores exploration HUD. Audio original adaptive themes, ambient day/night, rain, animals, water and kitchen sound; separate music/effects controls, pause on app background. No external audio services.

## Technical design (benchmark before choosing renderer)
Existing native Android WebView and iOS WKWebView host bundled HTML/SVG cooking. Keep package/bundle identity and signing continuity. Separate world Canvas2D or WebGL renderer, not a full engine rewrite. Benchmark both on target hardware; choose based on actual frame pacing, memory, touch and battery, not assumed superiority. Browser test build uses same game logic. Refactor in modules: clock, world/chunks, collision/nav, entity schedules, input/camera, inventory/ledger, recipe adapter, farm, weather, quests/events, business, save/migration, art/audio. Data-driven JSON content, stable IDs, validation, seeded deterministic RNG, fixed simulation ticks and interpolated render. Offscreen chunk culling, texture atlas, reuse objects, no per-frame DOM rebuild in world; fixed update budget and pause on lifecycle changes. No network permissions/dependencies at runtime. Cross-platform offline backup via native file picker/share or browser download/upload, validated bounded schema.
Save envelope: schema version, profile ID, revision, checksum (corruption detection, not security), timestamp, settings, legacy data, world clock/position, inventory/ledger/transactions, crops/animals, NPCs, quests/events, business, album and unlocks. Versioned migration must be idempotent; preserve raw pre-migration backup and recovery copy. Never clear existing storage or overwrite old save until verification. Preserve compatible unlocked recipes, scores, household money, story, decorations, achievements and preferences; migrate unknown/unsupported values safely with report. Use atomic commit/journal and last-good backup; test corrupt/truncated/future schema, slot isolation, export/import and suspend/kill recovery. Keep device-only save, no login/cloud required. Exact old keys must be inventoried in code before migration.
Proposed graphics targets low 30, medium adaptive 30–45, high 60 FPS on capable hardware; no guaranteed FPS. Tecno Pova 5 is primary Android test device; iOS simulator plus physical iPhone required for release on iOS. Measure frame-time distribution, memory, battery/thermal behavior and 30-minute sessions. Low effects must not remove cues or gameplay. Validate portrait/landscape handling as supported; landscape exploration and close-up cooking are provisional default, accessibility tested. Min OS/API and build tools inherited from verified baseline until explicitly changed. Debug APK for testing; production signature continuity required; iOS device distribution needs signing/provisioning.

## Milestones and dependencies
| Phase | Deliverable | Exit evidence |
|---|---|---|
| M0 v4.0 | Resolve integration CI, physical-device check, signing and stable release | Android/iOS green on exact integration head; visual/device QA; verified release artifacts |
| M1 v4.1 | Shared schema, save migration, clock, inventory transactions; farm model; cooking bridge | Old save migration + rollback; reserve/release conservation tests; no duplication; both entry modes |
| M2 v4.2 | A Day at Home vertical slice (first playable world); home/backyard/coop, player/camera, collision, time, family schedules, cooking entry/exit | Complete day with genuine artwork, eight-direction movement, persistent crops/eggs, cooking, sleep/reload; device benchmark and review |
| M3 v4.3 | Expand connected barangay, fast travel, weather, NPC schedule/nav | Traversable road network; doors/bridges/collision; schedules + weather; streaming profile |
| M4 v4.4 | Relations, community requests, economy, more livestock and home upgrades | Recoverable requests, balanced money, customizable safe placement, storage/freshness |
| M5 v4.5 | Calendar, birthdays, fiesta, Noche Buena, album, optional seasonal events | Year rollover, missed events, one-time rewards, event dialogues and decorations |
| M6 v4.6 | Carinderia, mastery/batch, helpers, fishing, regional recipes and recreation | Stock-to-sale conservation, automation, customer schedules, unique recipe gestures; cultural review |
| M7 v4.7 | Story continuation, regional expansion, milestone goals, full dual-mode progression | Both entry paths and post-story free roam, complete optional chapters, no save loss |
| M8 v4.8–4.9 | Art/audio/accessibility/optimization, complete QA | All locations/animations reviewed; long sessions, pause/resume, reduced motion, low/high preset and device QA |
| M9 v5.0 | Official free offline release | Signed builds, migration install test, full regression and screenshots/video, release notes, user acceptance |

The previously proposed roadmap placed inventory/farm in 4.1, world in 4.2, time/NPC in 4.3, relationships/economy in 4.4, calendar in 4.5, regional recipes in 4.6, story in 4.7. Early time/NPC work is pulled into vertical slice as a dependency; full implementations stay in their phases. No dates or percent-complete estimates before actual implementation. Do not build the entire barangay before the vertical slice passes.

## Loop engineering, QA and release policy
Per milestone: inspect exact baseline and open CI issues -> design and asset reference -> implement small testable branch -> deterministic unit/state tests -> actual gesture/browser and Android/iOS integration tests -> capture real before/after screenshots and recordings -> inspect visual/collision/art/animation issues -> fix and repeat -> device acceptance -> merge only exact green reviewed head. Track regressions, known issues and decisions in PR. CI green is necessary, not sufficient. Preserve original 19 recipes in each regression; test all new modes, saving, lifecycle, purchases, midnight/sleep/event rollover, time pause, collisions, camera, touch cancellation, menu navigation, FPS, music toggles, no network and accessibility. Never call a generated illustration a gameplay capture. Physical-device evidence must be provided by a real run, not inferred from simulator. Do not manufacture screenshots, tests or release claims. Sign with existing owner-controlled credentials; never generate replacement key without approval. New features only after accepted art benchmark. No premature merge into stable main. No real-money purchases or mandatory ads.

## Risks / explicit proposed decisions
- Existing monolithic SVG cooking code needs adapter/refactor; regression and migration are highest risks. Avoid rewriting all cooking at once.
- Isometric authored art and animation are a significant production workload. Start with a single consistent playable area; reject placeholder geometry as final art.
- No physical-device access from repository CI alone; user-side testing and iOS device access are required before official release.
- Calendar has 28-day months, so holiday semantics (Dec 28 Media Noche) differ from real-world dates; explain in calendar.
- Tutorial stock ledger, time presets/hours, offline cap, proposed map names, carinderia tiers and recipe candidates are recommended implementation defaults, subject to tuning. They do not override the 68 approved choices.
- At planning creation RC2 exact head 0e1cdf326f1a8177e4d6cf8f885c0a824bda1484: original Android/iOS checks succeeded; integration PR #40 Android succeeded, integration iOS reported failure with cancelled job. Retry requested. No production merge or v5 gameplay implementation in this planning branch.
