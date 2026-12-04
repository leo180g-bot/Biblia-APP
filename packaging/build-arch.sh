#!/usr/bin/env bash
# Prepara archivos para construir paquete Arch (requiere makepkg en Arch Linux).
# Uso: bash packaging/build-arch.sh 1.0.0
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:-1.0.0}"

bash "$ROOT/packaging/build-source.sh" "$VERSION"

ARCHDIR="$ROOT/build/arch"
rm -rf "$ARCHDIR"
mkdir -p "$ARCHDIR"
cp "$ROOT/packaging/arch/PKGBUILD" "$ARCHDIR/PKGBUILD"
cp "$ROOT/build/source/biblia-app-$VERSION.tar.gz" "$ARCHDIR/"

echo "Archivos preparados en: $ARCHDIR"
echo "En Arch Linux, ejecuta:"
echo "  cd $ARCHDIR && makepkg -si"
