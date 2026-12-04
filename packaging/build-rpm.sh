#!/usr/bin/env bash
# Construye un RPM (requiere rpmbuild).
# Uso: bash packaging/build-rpm.sh 1.0.0
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:-1.0.0}"

command -v rpmbuild >/dev/null 2>&1 || { echo "Falta rpmbuild. Instala: sudo dnf install rpm-build"; exit 1; }

bash "$ROOT/packaging/build-source.sh" "$VERSION"

RPMTOP="$ROOT/build/rpm"
mkdir -p "$RPMTOP"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
cp "$ROOT/build/source/biblia-app-$VERSION.tar.gz" "$RPMTOP/SOURCES/"
cp "$ROOT/packaging/rpm/biblia-app.spec" "$RPMTOP/SPECS/"

rpmbuild --define "_topdir $RPMTOP" -ba "$RPMTOP/SPECS/biblia-app.spec"
echo
find "$RPMTOP/RPMS" "$RPMTOP/SRPMS" -type f -name '*.rpm' | sort
