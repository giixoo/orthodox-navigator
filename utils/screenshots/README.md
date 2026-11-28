# Screenshots

Remakes the pictures in [docs/screenshots](../../docs/screenshots) used by [FEATURES.md](../../FEATURES.md) and
the README. Windows only, Python 3.12+.

    python -m pip install -r utils/screenshots/requirements.txt
    cd rust && cargo build --release && cd ..
    python utils/screenshots/take_screenshots.py              # all of them
    python utils/screenshots/take_screenshots.py menu tools   # some (names = file names without .png)

No window opens. The script runs the real `on.exe` in a hidden pseudo console (ConPTY) of 120×36, sends it keys,
emulates the terminal with [pyte](https://github.com/selectel/pyte) and draws the screen with Cascadia Mono.

What it does to your computer, and undoes at the end (also when it fails):

- **ON's settings** (`%APPDATA%\orthodox-navigator`) are copied aside and replaced by neutral ones: the default
  theme, demo favourites, no history and no saved connections. Afterwards the copy is put back.
- **A drive letter** (the first free one from O:) is mapped with `subst` to a temporary folder with the demo
  files ([demo.py](demo.py): a small Rust project in git with changed files, its previous version, some photos),
  so the panels show short paths like `O:\demo\weather-api` and nothing of yours.
- The system monitor shows this computer's real processes, network and disks; only the computer name is replaced
  (by `DEMO-PC`). Check `sysmon.png` before you commit it.

Each shot is a fresh start of `on.exe` with its own key presses; see `shots()` in
[take_screenshots.py](take_screenshots.py) to change one or add another. If a dialog wasn't open yet when the
picture was taken, give it a longer `settle`.
