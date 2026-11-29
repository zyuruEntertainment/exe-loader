#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="0.1.0"
ARCH="amd64"
STAGE="/tmp/exe-loader-deb-$$"
PKG="$STAGE/exe-loader_${VERSION}_${ARCH}"

echo "Building native core..."
cd "$ROOT"
make clean >/dev/null 2>&1 || true
make

rm -rf "$STAGE"
mkdir -p "$PKG/DEBIAN" "$PKG/usr/bin" "$PKG/usr/lib/exe-loader" \
         "$PKG/usr/share/exe-loader/data" "$PKG/usr/share/doc/exe-loader"

# Copy Python sources
cp -a "$ROOT/main.py" "$PKG/usr/lib/exe-loader/"
cp -a "$ROOT/core" "$PKG/usr/lib/exe-loader/"
cp -a "$ROOT/interface" "$PKG/usr/lib/exe-loader/"
cp -a "$ROOT/exeloader" "$PKG/usr/lib/exe-loader/"
cp -a "$ROOT/data/default_config.json" "$PKG/usr/share/exe-loader/data/"

# Native lib
cp -a "$ROOT/build/libexeloader_core.so" "$PKG/usr/lib/exe-loader/"

# Launcher wrapper
cat > "$PKG/usr/bin/exe-loader" <<'EOF'
#!/bin/sh
export EXELOADER_LIB=/usr/lib/exe-loader
export PYTHONPATH=/usr/lib/exe-loader:/usr/lib/exe-loader/core/python:/usr/lib/exe-loader/interface
exec python3 /usr/lib/exe-loader/main.py "$@"
EOF
chmod 755 "$PKG/usr/bin/exe-loader"

# Control file
cat > "$PKG/DEBIAN/control" <<EOF
Package: exe-loader
Version: ${VERSION}
Section: utils
Priority: optional
Architecture: ${ARCH}
Depends: python3 (>= 3.11), python3-click, wine | wine64
Recommends: python3-pyside6
Maintainer: EXE Loader Contributors <dev@example.com>
Description: Wine Executable Loader
 Manage Windows applications on Ubuntu/Debian via Wine.
EOF

# Build
dpkg-deb --root-owner-group --build "$PKG" "$ROOT/exe-loader_${VERSION}_${ARCH}.deb"
echo "Built: $ROOT/exe-loader_${VERSION}_${ARCH}.deb"
rm -rf "$STAGE"