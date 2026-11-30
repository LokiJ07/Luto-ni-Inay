# v4.0 — Detailed recipe preparation roadmap

## Rules
- Each preparation has an identifiable whole ingredient, visible changed state, a specific vessel, and a valid next action. Reserve and discard are separate; no unused chicken portion is included in the prepared tray.
- Farm poultry preparation is implied off-screen by Tatay; no slaughter animation, blood, or graphic imagery. A clean dressed whole chicken is then shown. Market poultry is already dressed.
- This is an accelerated, stylized game, not real-world food safety or butchery training. Raw poultry is not rinsed. Unused cuts are set aside for the current session; cross-recipe pantry inventory is future work.
- Keep v3.0 quick mode and timed challenges intact. Detailed prep is on by default for implemented relaxed recipes, and can be toggled off. Keep old completion keys, normalize classic action count, store detailed best separately.
- Alpha1 targets the six recipes below marked implemented. Remaining flows are planned, not implemented. Complete each group with real gesture tests and screenshot review before merge.

| Recipe | Detailed flow (planned full version) | Alpha1 scope |
|---|---|---|
| Adobong Manok | Farm/market poultry → dressed chicken → separate cuts → recipe tray / reserve stock cuts → garlic peel/mince → sauce bowl and optional marinade → sauté → simmer → plate | Chicken prep, sorting, tray used in cooking and final dish; marinade and other prep later |
| Tinolang Manok | Dressed poultry → cut/sort → ginger peel/slice → green papaya peel/seed/chunk → malunggay leaves → sauté aromatics/chicken → broth → papaya → leaves → bowl | Chicken prep/sorting and cooked cut art |
| Pancit Bihon | Dressed poultry → breast/thigh tray, rest reserved → slice meat thinly → carrot strips, cabbage shreds, onion slices → soften and drain bihon → sauté → toss with sauce → plate | Chicken prep/sorting; thin slicing and noodle vessels later |
| Chicken Inasal | Dressed poultry → portion and reserve → calamansi squeeze into bowl → ginger/tanglad marinade → coat and rest → grill → annatto baste → plate | Chicken prep/sorting; grill portion continuity and separate marinade bowl later |
| Tortang Talong | Grill → peel → flatten → eggs cracked in bowl, shells discarded → whisk → coat each talong → pan fry/flip → plate | Egg bowl, whisk, coat, transfer; improved flattening art later |
| Leche Flan | Crack → separate yolks/whites → milk mixture → gently mix → strain → caramel mold → pour → steam → cool → invert | Separate bowls, whisk via existing mix, straining, existing mold/steam; cooling and inversion later |
| Sinigang na Baboy | Pork slab → serving cuts → reserve excess → rinse produce → tomato wedges, okra pods, kangkong → pork broth → tamarind strained → vegetables → bowl | Planned |
| Pinakbet | Wash → squash wedge/rind → eggplant slices → tomato wedges → garlic mince → distinct trays → sauté → bagoong and vegetables → simmer → plate | Planned |
| Turon | Saba bunch → separate and peel → lengthwise slices → sugar coat → wrapper → roll/seal → tray → fry → drain → plate | Planned |
| Lumpiang Shanghai | Ground pork → mince onion and carrot → mix filling in bowl → portion → roll/seal → tray → fry → drain → plate | Planned |
| Ginisang Monggo | Sort dry beans → rinse → soak/soften → drain as appropriate → slice tomato, mince garlic → sauté → add beans and broth → leaves → bowl | Planned |
| Bicol Express | Pork slab → cut strips → reserve excess → slice chili/ginger → sauté → coconut milk and bagoong → gentle simmer → plate | Planned |
| Binignit | Peel kamote/ube → separate cubes → peel/slice saba → jackfruit segments → cooked sago bowl → coconut simmer → add roots then fruit/sago → bowl | Planned |
| Halo-Halo | Prepare sweet beans, jelly cubes, sliced saba in cups → shave ice → layer → milk → toppings → glass | Planned |
| Sisig | Prepared cooked pork → chop fine → onion dice and chili slices → squeeze calamansi into cup → combine on sizzling plate → serve | Planned |
| Kare-Kare | Prepared beef → portion → blanch vegetables and drain → grind peanuts → sauce bowl → simmer beef/broth → add sauce and vegetables → bagoong side → bowl | Planned |
| Cheese Puto | Measure dry ingredients → mix with milk → smooth batter → fill molds → cheese → steam → cool/unmold → plate | Planned |
| Ukoy | Peel shrimp and reserve shells → peel and julienne kamote/carrot → mix flour/water batter → fold in shrimp and vegetables → spoon/flatten → fry → drain → plate | Planned |
| Chicken Pastil | Prepared cooked chicken → shred into fibers → chop aromatics → sauté filling → rice portion → leaf rinse/prepare → fold and serve | Planned |

## Release criteria
All 19 detailed recipes must have genuine state transitions, distinct ingredient artwork, reusable container logic, and tests for incorrect/duplicate inputs, cancellation and completion. No claim that alpha1 completes the expansion. Test Android/iOS and inspect captures, then validate physical-device usability.

## Alpha2 implementation checkpoint

Added initial detailed steps for Sinigang (pork portions, reserve, vegetables, tamarind), Bicol Express (pork strips and chili/ginger), Pinakbet (individual squash, eggplant, tomato cuts and trays), Turon (lengthwise saba, sugar, filling, seal, drain), and Lumpia (diced carrot/onion, filling mix, filling, seal, drain). This extends the initial coverage from six to eleven recipes. These are stylized gesture-driven preparations; they are not a physically simulated cutting model. Recipe-specific animation refinements and remaining eight recipes are not yet complete. Alpha1 passed both platform CI; Alpha2 validation is pending.

## Alpha3 checkpoint

Alpha2 commit 8165150771ef04dd9313a2fd073023e61e14db88 passed Android run 46423439415 and iOS run 46423439461. Alpha3 adds initial detailed preparation for Monggo, Binignit, Halo-Halo and Cheese Puto, increasing coverage to fifteen. The remaining four are Sisig, Kare-Kare, Ukoy and Chicken Pastil. Topping cups and measuring cups represent portions; ingredient weights and persistent pantry conservation are not simulated. Soak, soften and cooling transitions remain deliberately accelerated. Alpha3 requires new CI and rendered visual review before proceeding.

## Alpha4 checkpoint

Alpha3 Android run 46426741193 passed; iOS simulator validation was still running when Alpha4 was isolated on a separate stacked branch. Initial preparation stages for Sisig, Kare-Kare, Ukoy and Pastil bring implemented coverage to nineteen of nineteen. The remaining work is whole-recipe continuity, artwork and gesture refinement, invalid-input and cancellation checks, rendered visual review, device testing and release readiness. No claim of complete physical ingredient conservation or exact culinary simulation is made. Do not merge until both platform checks are green.

## Beta1 checkpoint

Alpha3 Android 46426741193 / iOS 46426741072 and Alpha4 Android 46429916356 / iOS 46429917262 passed. Actual Alpha4 screenshot review showed mismatched Inasal and Tortang Talong plate quantities and small chicken cuts. Beta1 addresses these, adds egg cracking motion, prepared chicken strips for Pancit, and tests invalid/duplicate gestures and cancellation. Other recipe-specific continuity and animation gaps remain subject to further review. No merge or production release before successful validation.

## Beta2 checkpoint

Beta1 commit 8c5ae61d5d15d70aa58a2a72a8d3291d45874aad passed Android 46433131042 and iOS 46433131047. Beta2 implements shared transfer art, progressive mold filling, custard-to-llanera transfer, Inasal marinade preparation, whisk and wrapper/leaf fold previews. A JavaScript syntax check passed. New end-to-end tests check visible streams, source emptying and recipient filling. Beta2 needs both CI checks and actual screenshot review; full recipe accuracy and device QA remain outstanding.

## Beta3 checkpoint

Beta2 Android 46436039305 and iOS 46436039237 passed. Beta3 addresses the missing stages identified in the [19-recipe audit](BETA3_RECIPE_AUDIT.md), and adds end-to-end assertions. Remaining limitations and release gates are documented there. Next is final regression and release-candidate review after green CI.
