# EXE Loader

Wine Executable Loader — a hybrid Python + C++ application layer for running
Windows applications on Ubuntu/Debian via Wine. It does not reimplement the
Windows PE loader; Wine handles execution. This project manages Wine, prefixes,
environment, and process monitoring, exposing both a CLI and an optional GUI.

Version: 0.1.0 (MVP)

## Features (v0.1.0)

- Detect Wine installation, binary, and version.
- Detect OS / kernel / Debian-based.
- Validate Windows PE executables (via native C++ core).
- Run `.exe` files through Wine with a selected prefix.
- Create, list, remove, backup, restore Wine prefixes.
- Per-application prefix isolation.
- Process tracking, listing, stopping, log viewing.
- Application library (add / list / remove / launch).
- CLI (click) and optional PySide6 GUI.
- XDG-compliant configuration and data paths.
- `.deb` packaging.

## Requirements

- Python >= 3.11
- g++ (C++17), make
- click (`pip install click`)
- Optional: PySide6 for GUI (`pip install PySide6`)
- Optional: wine, wineserver, wineboot, winecfg for actual execution

## Build

```bash
make            # builds build/libexeloader_core.so
```

## Run

```bash
python3 main.py --version
python3 main.py doctor
python3 main.py launch ~/Downloads/app.exe --prefix default
python3 main.py prefix create myprefix --arch win64
python3 main.py prefix list
python3 main.py process list
python3 main.py app add ~/Downloads/app.exe --name "My App"
python3 main.py settings dpi default
python3 main.py settings dpi default 144
python3 main.py gui   # requires PySide6
```

After `pip install -e .`, the `exe-loader` command is available.

## Tests

```bash
python -m pytest -q
```

## Packaging (.deb)

```bash
./packaging/build_deb.sh
```

## Data locations (XDG)

- Config: `~/.config/exe-loader/config.json`
- Data: `~/.local/share/exe-loader/`
- Prefixes: `~/.local/share/exe-loader/prefixes/`
- Cache: `~/.cache/exe-loader/`
- State/logs: `~/.local/state/exe-loader/`

## Limitations / unfinished

- GUI is a skeleton; full pages not yet complete.
- Wine integration is functional but depends on a real Wine installation
  (not present in this dev environment; detection reports not installed).
- PE parser handles standard PE headers; advanced/edge cases may fail.
- No icon extraction from executables yet.
- No automatic dependency download.
- Process reconciliation relies on `/proc` and stored run metadata.
- Removal of prefix files requires explicit `--yes`.

## Security notes

- Refuses to run as root.
- Validates PE before execution.
- Does not modify global Wine prefix without an explicit prefix choice.
- Prefix deletion requires confirmation.