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

## Display & HiDPI

EXE Loader menyediakan diagnostik display (read-only):

```bash
exe-loader doctor
exe-loader doctor --prefix myprefix
```

Informasi yang ditampilkan:
- Session: Wayland/X11, DISPLAY, WAYLAND_DISPLAY, XWayland.
- Display: resolusi, X server DPI, Xft.dpi.
- GNOME: scaling factor, text scaling, cursor size, experimental features.
- Wine: versi, prefix, Desktop DPI, Wine Fonts DPI.
- Fonts: ketersediaan Tahoma, MS Sans Serif, Segoe UI, Liberation Sans, DejaVu Sans, fallback.

### Mengatur DPI per prefix

```bash
exe-loader settings dpi myprefix          # baca
exe-loader settings dpi myprefix 144      # ubah (72-480)
exe-loader settings dpi myprefix 96       # reset ke default
```

DPI disimpan di registry prefix (`Control Panel\Desktop\LogPixels` dan `Software\Wine\Fonts\LogPixels`) dan berlaku untuk aplikasi yang dijalankan pada prefix tersebut.

### Keterbatasan HiDPI Wine
- Wine mengambil screen DPI dari X server (sering 96 pada XWayland), sedangkan GNOME dapat melakukan scaling 200% di compositor.
- `Xft.dpi` (192) memengaruhi font, tetapi Wine tidak membaca `Xft.dpi` untuk UI metrics.
- Aplikasi Windows yang tidak DPI-aware mungkin tidak diskalakan otomatis oleh Wine.
- Windows fonts (Tahoma, MS Sans Serif, Segoe UI) mungkin tidak tersedia; Wine menggunakan fallback (Liberation/DejaVu).
- EXE Loader tidak mengubah pengaturan global Linux (Xft.dpi, resolusi, GNOME scaling) secara otomatis.

### Troubleshooting HiDPI
- Jalankan `exe-loader doctor` untuk melihat X server DPI, Xft.dpi, dan GNOME scaling.
- Jika UI terlalu kecil, coba DPI 120/144/192 pada prefix yang digunakan.
- Jika font terlihat tidak proporsional, instal Windows fonts (corefonts) secara manual (tidak dilakukan otomatis oleh EXE Loader).
- Virtual desktop Wine dapat diaktifkan manual melalui `winecfg` jika diperlukan (default nonaktif, tidak diubah oleh EXE Loader).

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