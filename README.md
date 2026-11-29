# Luto ni Inay — v0.4.0

Original offline Filipino 2D swipe-based cooking game. Five playable recipes: Adobong Manok, Sinigang na Baboy, Tortang Talong, Tinolang Manok and Pinakbet. Includes animated swipe paths, generated kitchen-like audio effects, crop artwork, roasting and flipping, and per-recipe accuracy records. Art and audio remain procedural prototype assets. Recipe sequences are simplified for play. No walking or joystick.

Open `app/src/main/assets/index.html` in a modern browser. Android debug APK is built by GitHub Actions after browser tests. Download the artifact from a successful run. Prototype art and scoring are not final. Real-device testing and production signing remain outstanding.

## Local tests
Install Python Playwright and Chromium: `pip install playwright`, `python -m playwright install chromium`, then `python tests/test_game.py`.

## v0.4.0
Illustrated recipe map with sequential unlocks (existing completion records retained), optional swipe rake, crop labels, garden and kitchen vector refinements, expressive mentor feedback, and persistent sound/tutorial preferences. Raking is optional and has no scoring or waiting penalty. No new recipes or character movement. Visuals are still programmatic SVG illustrations, not hand-painted production assets.
