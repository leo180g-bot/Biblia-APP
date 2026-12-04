#!/usr/bin/env bash
# Construye un paquete .deb de Biblia-APP.
# No incluye módulos de Biblias, confesiones ni catecismos: se descargan desde GitHub.
#
# Uso:
#   bash packaging/build-deb.sh
#   bash packaging/build-deb.sh 1.0.0

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:-1.0.0}"
PKG_NAME="biblia-app"
ARCH="all"
BUILD_DIR="$ROOT/build/deb"
STAGE="$BUILD_DIR/${PKG_NAME}_${VERSION}_${ARCH}"
OUT="$BUILD_DIR/${PKG_NAME}_${VERSION}_${ARCH}.deb"

for f in biblia_app.py main.py index.html actualizar_biblias.py actualizar_confesiones.py; do
  [ -f "$ROOT/$f" ] || { echo "Falta $f en $ROOT"; exit 1; }
done

rm -rf "$STAGE"
mkdir -p "$STAGE/DEBIAN"
mkdir -p "$STAGE/usr/share/$PKG_NAME"
mkdir -p "$STAGE/usr/bin"
mkdir -p "$STAGE/usr/share/applications"
mkdir -p "$STAGE/usr/share/doc/$PKG_NAME"

# App: solo código y recursos de interfaz. Sin Biblias/confesiones/catecismos.
install -m 0644 "$ROOT/biblia_app.py" "$STAGE/usr/share/$PKG_NAME/biblia_app.py"
install -m 0644 "$ROOT/main.py" "$STAGE/usr/share/$PKG_NAME/main.py"
install -m 0644 "$ROOT/index.html" "$STAGE/usr/share/$PKG_NAME/index.html"
install -m 0644 "$ROOT/actualizar_biblias.py" "$STAGE/usr/share/$PKG_NAME/actualizar_biblias.py"
install -m 0644 "$ROOT/actualizar_confesiones.py" "$STAGE/usr/share/$PKG_NAME/actualizar_confesiones.py"
[ -f "$ROOT/biblias-info.json" ] && install -m 0644 "$ROOT/biblias-info.json" "$STAGE/usr/share/$PKG_NAME/biblias-info.json"
[ -f "$ROOT/README.md" ] && install -m 0644 "$ROOT/README.md" "$STAGE/usr/share/doc/$PKG_NAME/README.md"

cat > "$STAGE/usr/bin/$PKG_NAME" <<'LAUNCH'
#!/usr/bin/env bash
exec python3 /usr/share/biblia-app/biblia_app.py "$@"
LAUNCH
chmod 0755 "$STAGE/usr/bin/$PKG_NAME"

cat > "$STAGE/usr/share/applications/$PKG_NAME.desktop" <<'DESK'
[Desktop Entry]
Type=Application
Version=1.0
Name=Biblia
Comment=Leer la Biblia, confesiones de fe y catecismos
Exec=biblia-app
Icon=accessories-dictionary
Terminal=false
Categories=Education;Literature;Utility;
Keywords=Biblia;Bible;Confesiones;Catecismos;
StartupNotify=true
DESK

# Tamaño instalado en KB (aprox.)
INSTALLED_SIZE="$(du -sk "$STAGE/usr" | cut -f1)"

cat > "$STAGE/DEBIAN/control" <<CTRL
Package: $PKG_NAME
Version: $VERSION
Section: education
Priority: optional
Architecture: $ARCH
Installed-Size: $INSTALLED_SIZE
Depends: python3 (>= 3.8), python3-webview, python3-gi, gir1.2-gtk-3.0, gir1.2-webkit2-4.1 | gir1.2-webkit2-4.0
Recommends: wl-clipboard | xclip | xsel
Maintainer: Biblia-APP <noreply@localhost>
Homepage: https://github.com/leo180g-bot/Biblia-APP
Description: Aplicación de escritorio para leer la Biblia
 Biblia-APP es una aplicación de escritorio para Linux para leer la Biblia,
 confesiones de fe y catecismos.
 .
 Este paquete no incluye módulos de Biblias, confesiones ni catecismos.
 Esos contenidos se descargan desde GitHub y se guardan en el directorio
 de datos del usuario.
CTRL

cat > "$STAGE/DEBIAN/postinst" <<'POST'
#!/usr/bin/env bash
set -e
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database -q /usr/share/applications || true
fi
POST
chmod 0755 "$STAGE/DEBIAN/postinst"

cat > "$STAGE/DEBIAN/postrm" <<'POST'
#!/usr/bin/env bash
set -e
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database -q /usr/share/applications || true
fi
POST
chmod 0755 "$STAGE/DEBIAN/postrm"

mkdir -p "$BUILD_DIR"
dpkg-deb --build --root-owner-group "$STAGE" "$OUT"
echo
echo "Paquete creado: $OUT"
echo "Contenido de la app (sin Biblias/confesiones/catecismos):"
dpkg-deb -c "$OUT" | sed -n 's/.* \.\//\//p' | grep '/usr/share/biblia-app/' || true
