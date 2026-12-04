#!/usr/bin/env bash
# Crea un tarball fuente para empaquetado (RPM/Arch/etc.).
# No incluye Biblias, confesiones ni catecismos.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:-1.0.0}"
NAME="biblia-app-$VERSION"
OUT_DIR="$ROOT/build/source"
STAGE="$OUT_DIR/$NAME"
TARBALL="$OUT_DIR/$NAME.tar.gz"

rm -rf "$STAGE"
mkdir -p "$STAGE"

for f in biblia_app.py main.py index.html actualizar_biblias.py actualizar_confesiones.py biblias-info.json README.md; do
  [ -f "$ROOT/$f" ] && install -m 0644 "$ROOT/$f" "$STAGE/$f" || true
done

mkdir -p "$OUT_DIR"
tar -C "$OUT_DIR" -czf "$TARBALL" "$NAME"
echo "Tarball creado: $TARBALL"
tar -tzf "$TARBALL"
