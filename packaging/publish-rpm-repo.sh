#!/usr/bin/env bash
# Copia el RPM al repositorio rpm-repo/ y genera metadata (requiere createrepo_c).
# Uso: bash packaging/publish-rpm-repo.sh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RPM="$(find "$ROOT/build/rpm/RPMS/noarch" -name 'biblia-app-*.rpm' | sort | tail -n1)"
[ -n "$RPM" ] || { echo "No se encontró RPM en build/rpm/RPMS/noarch. Ejecuta: bash packaging/build-rpm.sh"; exit 1; }

command -v createrepo_c >/dev/null 2>&1 || { echo "Falta createrepo_c. Instala: sudo dnf install createrepo_c"; exit 1; }

mkdir -p "$ROOT/rpm-repo"
cp "$RPM" "$ROOT/rpm-repo/"
createrepo_c --update "$ROOT/rpm-repo"
echo "Repositorio RPM actualizado en: $ROOT/rpm-repo"
