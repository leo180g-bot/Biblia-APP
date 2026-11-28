#!/usr/bin/env bash
# Instala la app Biblia y agrega el lanzador al menú de aplicaciones. Funciona en sistemas de 64 y de 32 bits.
#   bash instalar.sh               detecta el sistema y elige GTK, Qt o (en 32 bits sin GTK) te dice qué falta
#   bash instalar.sh --gtk         fuerza GTK  (requiere: python3-gi gir1.2-webkit2-4.1, ver README.md)
#   bash instalar.sh --qt          fuerza Qt   (solo 64 bits; instala PyQt6 con pip)
#   bash instalar.sh --navegador   sin ventana propia: usa tu navegador (no necesita GTK, Qt ni pip; sirve en equipos muy viejos)
#   bash instalar.sh --con-pdf     instala también pdfplumber (para convertir confesiones en PDF; en 32 bits suele fallar)
set -e
cd "$(dirname "$0")"
DIR="$(pwd)"
MODO="auto"; PDF="auto"
for a in "$@"; do
  case "$a" in
    --gtk) MODO="gtk";; --qt) MODO="qt";; --navegador) MODO="navegador";; --con-pdf) PDF="si";;
    *) echo "Opción no reconocida: $a"; exit 1;;
  esac
done

run() { if [ -n "${BIBLIA_SECO:-}" ]; then echo "  [simulado] $*"; else "$@"; fi; }   # BIBLIA_SECO=1: solo muestra lo que haría
BITS="${BIBLIA_BITS:-$(getconf LONG_BIT 2>/dev/null || echo 64)}"                    # tamaño de palabra del sistema (userland)

for f in index.html biblia_app.py actualizar_biblias.py actualizar_confesiones.py; do
  [ -f "$f" ] || { echo "Falta $f en esta carpeta."; exit 1; }
done

hay_gtk() {
  if [ -n "${BIBLIA_GTK:-}" ]; then [ "$BIBLIA_GTK" = "1" ]; return; fi
  python3 - <<'PY' 2>/dev/null
import gi
gi.require_version('Gtk', '3.0')
try:
    gi.require_version('WebKit2', '4.1')
except ValueError:
    gi.require_version('WebKit2', '4.0')
from gi.repository import Gtk, WebKit2
PY
}

faltan_paquetes() {
  echo "No encuentro GTK/WebKit2 para Python. Instálalos primero:"
  echo "  sudo apt update"
  echo "  sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.1"
  echo "(en sistemas antiguos el último paquete es gir1.2-webkit2-4.0)"
  echo "O, sin instalar nada más:  bash instalar.sh --navegador"
  exit 1
}

if [ "$MODO" = "auto" ]; then
  if hay_gtk; then MODO="gtk"
  elif [ "$BITS" = "32" ]; then faltan_paquetes
  else MODO="qt"; fi
fi
if [ "$MODO" = "qt" ] && [ "$BITS" = "32" ]; then
  echo "Qt WebEngine (Chromium) no está disponible en sistemas de 32 bits."
  echo "Usa GTK (bash instalar.sh --gtk, tras instalar los paquetes del README) o  bash instalar.sh --navegador"
  exit 1
fi
if [ "$MODO" = "gtk" ] && ! hay_gtk; then faltan_paquetes; fi

echo "Sistema de $BITS bits. Modo: $MODO"

if [ "$MODO" = "navegador" ]; then
  EXEC="python3 $DIR/biblia_app.py --navegador"
  TERMINAL="true"                      # el servidor local sigue activo: se cierra con Ctrl+C en la terminal
else
  run rm -rf .venv
  if [ "$MODO" = "gtk" ]; then
    # --system-site-packages: el entorno puede usar python3-gi, instalado con apt
    if ! run python3 -m venv --system-site-packages .venv; then echo "Instala python3-venv:  sudo apt install python3-venv"; exit 1; fi
    PAQUETE="pywebview"
  else
    if ! run python3 -m venv .venv; then echo "Instala python3-venv:  sudo apt install python3-venv"; exit 1; fi
    PAQUETE="pywebview[qt]"
  fi
  run .venv/bin/pip install --upgrade pip
  run .venv/bin/pip install "$PAQUETE"
  if [ "$PDF" = "si" ] || { [ "$PDF" = "auto" ] && [ "$BITS" = "64" ]; }; then
    run .venv/bin/pip install pdfplumber || echo "(pdfplumber no se pudo instalar; solo hace falta para leer confesiones en PDF)"
  else
    echo "(En 32 bits no se instala pdfplumber. Las confesiones ya procesadas funcionan igual; ver README.)"
  fi
  EXEC="$DIR/.venv/bin/python $DIR/biblia_app.py"
  TERMINAL="false"
fi

mkdir -p "$HOME/.local/share/applications"
cat > "$HOME/.local/share/applications/biblia-app.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=Biblia
Comment=Biblia, confesiones de fe y catecismos
Exec=$EXEC
Path=$DIR
Icon=accessories-dictionary
Terminal=$TERMINAL
Categories=Education;Utility;
DESK
chmod +x biblia_app.py
echo
echo "Listo. Busca «Biblia» en tu menú de aplicaciones, o ejecuta:"
echo "  $EXEC"
