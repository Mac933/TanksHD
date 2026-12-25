# Current task for Claude

The user explicitly authorizes replacing the entire old game project in Mac933/TanksHD main with the source project from:
https://github.com/CyanogenMod13/TankzorsPro
Use exact source commit: 035e8f518d6191de63213e15a3fcb987b87455f0.

No backup branch, no backup copies, and no old JAR/ZIP retention. Replace the old project completely.

After importing the source, make HD-only texture/graphics improvements and build an installable Android APK.

Strictly preserve gameplay: do not change mechanics, physics, tank movement/turning, shooting, controls, maps, rules, AI, balance, hitboxes, collision, object coordinates/sizes/timing, or gameplay behavior. Only visual assets/textures and build configuration needed for Android are in scope.

Do not stop after an audit or plan. Inspect, implement, build, test, and publish the APK as a GitHub Actions artifact or release. If a technical blocker prevents a safe HD change, first deliver a working baseline Android APK and clearly report the blocker.

Keep .github/workflows/claude.yml so this automation remains available. Report the resulting commit SHA, source commit, changed files, build result, and exact APK artifact/release link.