# Luto ni Inay 3.0 release gate

## Automated checks
- Android: all 19 recipes, story finale/replay, farm/pantry economy, growth, home clock, gestures, responsive layouts and old save keys. Verify debug APK, package assets and no INTERNET permission.
- iOS: device compile, asset integrity, native simulator launch and local save persistence. Verify unsigned app and icon; do not describe simulator smoke as full physical-device QA.
- Browser: capture actual cooking and environment screenshots; ensure no unexpected external resource requests.
- Merge only when the exact candidate commit passes both platform CI workflows.

## Real device checks (not yet certified)
- Android small and large phones: installation, gesture accuracy, back navigation, sound, airplane mode, app resume, memory/heat, saved progress after upgrade.
- iPhone and iPad on supported iOS: safe area, both landscape orientations, touch, audio after interruptions, local save persistence after signed update, offline launch.
- Review all 19 dishes and art, soundtrack volume and legibility. No measured FPS claim without device data.

## Production signing
- Android: run **Sign Android release** with the existing repository-owned keystore secrets; retain the same package ID and key for upgrades. Do not publish unsigned or debug builds as production.
- iOS: generate the project (see README), choose the owner's Apple development team, configure provisioning, archive, validate and distribute using TestFlight or App Store Connect. Simulator and unsigned device archives are not installable iPhone IPAs.
- Complete store privacy/disclosure, screenshots, metadata and review requirements before public store submission. No signing secrets should appear in logs or source.
- Never delete previous releases or overwrite player saves. Local saves are platform-specific, not cloud-synced.
