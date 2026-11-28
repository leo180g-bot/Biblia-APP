# Biblia para Linux

Aplicación de escritorio con la Biblia (varias versiones), confesiones de fe, catecismos y credos.
Funciona sin internet y puede descargar Biblias y confesiones de tu repositorio de GitHub.

Está hecha con Python y [pywebview](https://pywebview.flowrl.com/): abre `index.html` en una ventana propia
y sirve los archivos solo en tu equipo (`127.0.0.1`).

## Requisitos

- Linux con escritorio gráfico. Los comandos de abajo son para Debian, Ubuntu y derivadas; en otras distribuciones
  instala los paquetes equivalentes (GTK 3, PyGObject y WebKit2GTK) o usa `bash instalar.sh --qt`.
- Python 3.8 o superior.
- Sistema de **64 o de 32 bits** (para 32 bits, mira la sección «Linux de 32 bits»; para saber el tuyo: `getconf LONG_BIT`).
- Conexión a internet solo para instalar y para descargar Biblias de GitHub.

## 1. Preparar la carpeta

Pon **todos** estos archivos juntos en una misma carpeta (por ejemplo `~/biblia-app`):

```
biblia-app/
├─ index.html
├─ biblia_app.py
├─ instalar.sh
├─ actualizar_biblias.py
├─ actualizar_confesiones.py
├─ biblias-info.json         (opcional: títulos e idiomas de las Biblias)
├─ RVR1960.json              (opcional: tus Biblias locales)
└─ confesiones/              (opcional: confesiones, catecismos y credos)
```

Las Biblias y confesiones que no tengas en la carpeta se pueden descargar desde GitHub (paso 4).

## 2. Instalar las dependencias del sistema

```bash
sudo apt update
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.1
```

Además, si no los tienes:

```bash
sudo apt install python3-venv python3-pip
```

> **Distribuciones antiguas** (por ejemplo Ubuntu 20.04 o Debian 11): el paquete `gir1.2-webkit2-4.1`
> no existe; usa `gir1.2-webkit2-4.0` en su lugar.

Opcional, para que el botón **Copiar** use el portapapeles del sistema:

```bash
sudo apt install wl-clipboard     # en Wayland
sudo apt install xclip            # en X11
```

## 3. Instalar la aplicación

Dentro de la carpeta:

```bash
bash instalar.sh
```

El script:

1. Detecta GTK (los paquetes del paso 2) y crea un entorno virtual `.venv` que puede usarlos.
2. Instala `pywebview` y `pdfplumber` (este último solo se usa para leer confesiones en PDF).
3. Crea el lanzador **Biblia** en el menú de aplicaciones (`~/.local/share/applications/biblia-app.desktop`).

Opciones del instalador:

```bash
bash instalar.sh --qt          # Qt en vez de GTK (solo 64 bits; se instala todo con pip)
bash instalar.sh --navegador   # sin ventana propia: usa tu navegador (no necesita GTK ni Qt)
bash instalar.sh --con-pdf     # fuerza instalar pdfplumber (para convertir confesiones en PDF)
```

## 4. Usar la aplicación

Abre **Biblia** desde el menú de aplicaciones, o desde la terminal:

```bash
~/biblia-app/.venv/bin/python ~/biblia-app/biblia_app.py
```

- **📚** abre la lista de Biblias, agrupadas por idioma. Marca las que quieras y pulsa **Descargar seleccionadas**.
- **📜** abre el panel de confesiones, catecismos y credos, a la derecha de la Biblia. Se puede mostrar y ocultar.
- Las citas bíblicas de las confesiones y catecismos son enlaces: al pulsarlas, la Biblia salta a ese versículo.

### Notas, resaltados y marcadores

1. Toca uno o varios versículos para seleccionarlos (aparece una barra abajo).
2. **📝** abre el editor de notas con la cita y el texto a la vista. **Guardar** la deja en esos versículos y **Borrar nota** la quita.
   Los versículos con nota muestran 📝 y, al pasar el ratón, se ve la nota.
3. Los círculos de colores resaltan y **🔖** pone un marcador.
4. El botón **🔖** de la barra superior abre la lista de todo lo guardado; al tocar un elemento, la Biblia salta a ese versículo.

Desde esa lista también puedes:

- **⬇ Exportar notas (.md / .txt):** guarda tus notas en un archivo, con la cita y el texto bíblico. Los versículos seguidos con la misma
  nota se agrupan (por ejemplo, «Génesis 1:1-3»). Se abre el diálogo «Guardar como…».
- **💾 Copia de seguridad / 📂 Restaurar copia:** guarda todo (notas, resaltados y marcadores) en un `.json` y lo recupera después.

Tus notas se guardan solas en `~/.local/share/biblia-app/notas.json` (con una copia de la versión anterior en `notas.json.bak`),
y se comparten entre todas las traducciones. Para pasarlas a otro equipo, copia ese archivo o usa la copia de seguridad.

### Descargar desde GitHub

Por omisión la app consulta el repositorio `leo180g-bot/Biblia-APP`. Lo que descargues se guarda en
`~/.local/share/biblia-app/github` y después funciona sin conexión.

Para usar otro repositorio (público):

```bash
.venv/bin/python biblia_app.py --repo usuario/repositorio
.venv/bin/python biblia_app.py --repo usuario/repositorio@otra-rama
```

El repositorio debe tener `biblias.json` y `confesiones/catalogo.json`; los genera `actualizar_biblias.py`
y `actualizar_confesiones.py` (o el flujo de GitHub Actions).

### Agregar archivos locales

- **Biblias:** copia el `.json` a la carpeta de la app y reinicia. Los archivos locales tienen prioridad sobre los de GitHub.
- **Confesiones, catecismos y credos:** ponlos en `confesiones/` (`.json` o `.pdf`) y reinicia. Si el nombre contiene
  `catecismo` o `credo`, se clasifican como tales.

La app regenera `biblias.json` y `confesiones/catalogo.json` al iniciar, solo si algo cambió.

### Opciones

| Comando | Qué hace |
|---|---|
| `python biblia_app.py` | Abre la ventana |
| `--navegador` | Lo abre en tu navegador en vez de una ventana propia |
| `--sin-github` | No consulta GitHub; solo archivos locales |
| `--sin-actualizar` | No regenera las listas al iniciar |
| `--repo usuario/repo` | Cambia el repositorio de GitHub (se recuerda) |
| `--probar` | Comprueba que todo se sirve bien y termina (diagnóstico) |
| `--puerto 9000` | Usa otro puerto (por omisión 8765) |

## Linux de 32 bits

La app es Python puro y funciona igual en 32 bits, con estas diferencias:

- **Solo GTK o navegador.** Qt WebEngine (Chromium) no existe para 32 bits. Instala los paquetes del paso 2
  y ejecuta `bash instalar.sh`: detecta el sistema de 32 bits y usa GTK. Si faltan los paquetes, te dice cuáles.
- **Distribución y Python.** Necesitas una distribución de 32 bits que aún ofrezca esos paquetes (por ejemplo
  Debian 11 o 12 para i386) y Python 3.8 o superior. Con un Python más viejo (por ejemplo 3.6) no arranca.
- **Sin `pdfplumber`.** No se instala por omisión porque necesita componentes que casi nunca tienen versión de 32 bits.
  Por eso, en ese equipo no podrás convertir PDF de confesiones. No hace falta: la app **descarga de GitHub las
  confesiones ya procesadas** (`confesiones/datos/`), o puedes generarlas en otro equipo de 64 bits y copiar
  `confesiones/catalogo.json` y `confesiones/datos/`. Si quieres intentarlo igualmente: `bash instalar.sh --con-pdf`.
- **Equipos muy viejos o sin GTK/WebKit.** Usa el modo navegador:

  ```bash
  bash instalar.sh --navegador
  ```

  Solo necesita `python3` y un navegador reciente (Firefox o Chromium). El lanzador del menú abre una terminal
  con el servidor local; se cierra con Ctrl+C.
- **Rendimiento.** En equipos antiguos, abrir por primera vez una Biblia grande (unos 6 MB) puede tardar unos segundos.

## Solución de problemas

| Problema | Solución |
|---|---|
| `ModuleNotFoundError: No module named 'gi'` | Falta el paso 2, o el entorno se creó sin acceso a los paquetes del sistema: vuelve a ejecutar `bash instalar.sh` después de instalarlos. |
| `Namespace WebKit2 not available` | Instala `gir1.2-webkit2-4.1` (o `gir1.2-webkit2-4.0` en sistemas antiguos). |
| Qt no se instala en 32 bits | Es normal: Qt no existe para 32 bits. Usa GTK (paso 2) o `bash instalar.sh --navegador`. |
| La ventana no abre | Prueba `python biblia_app.py --navegador`; si funciona, el problema es la instalación de GTK/Qt. Como alternativa, `bash instalar.sh --qt`. |
| El botón Copiar no copia | Instala `wl-clipboard` (Wayland) o `xclip` (X11). |
| Una confesión en PDF no aparece | Comprueba que `pdfplumber` esté instalado en el entorno: `.venv/bin/pip install pdfplumber`. |
| La lista de Biblias está vacía | Ejecuta `python biblia_app.py --probar` para ver qué falta; revisa tu conexión o que haya `.json` en la carpeta. |
| Las Biblias descargadas desaparecen al reiniciar | Usa `bash instalar.sh` (guarda los datos en `~/.local/share/biblia-app`); evita ejecutar la app desde otra carpeta o con otro `--puerto`. |

## Desinstalar

```bash
rm ~/.local/share/applications/biblia-app.desktop
rm -rf ~/.local/share/biblia-app        # Biblias descargadas, notas y marcadores (haz antes una copia de notas.json)
rm -rf ~/biblia-app                     # la carpeta de la app
```
