# Luto ni Inay — v0.1.0

Original offline Filipino 2D swipe-based cooking game. First vertical slice: Adobong Manok, with eight activities and gesture guides. No walking or joystick.

Open `app/src/main/assets/index.html` in a modern browser. Android debug APK is built by GitHub Actions after browser tests. Download the artifact from a successful run. Prototype art and scoring are not final. Real-device testing and production signing remain outstanding.

## Local tests
Install Python Playwright and Chromium: `pip install playwright`, `python -m playwright install chromium`, then `python tests/test_game.py`.
