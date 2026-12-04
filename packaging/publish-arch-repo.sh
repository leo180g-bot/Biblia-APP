#!/usr/bin/env bash
# Copia el paquete Arch al repositorio arch-repo/ y genera base de datos (requiere repo-add).
# Uso: bash packaging/publish-arch-repo.sh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PKG="$(find "$ROOT/build/arch" -name 'biblia-app-*.pkg.tar.*' | sort | tail -n1)"
[ -n "$PKG" ] || { echo "No se encontró paquete Arch en build/arch. Ejecuta en Arch: bash packaging/build-arch.sh && cd build/arch && makepkg"; exit 1; }

command -v repo-add >/dev/null 2>&1 || { echo "Falta repo-add. Instala: sudo pacman -S pacman"; exit 1; }

ARCH="$(basename "$PKG" | sed -n 's/.*-\(any\|x86_64\|aarch64\)\.pkg\.tar\..*/\1/p')"
[ -n "$ARCH" ] || ARCH="any"
DEST="$ROOT/arch-repo/$ARCH"
mkdir -p "$DEST"
cp "$PKG" "$DEST/"
repo-add "$DEST/biblia-app.db.tar.gz" "$DEST/$(basename "$PKG")"
echo "Repositorio Arch actualizado en: $DEST"
