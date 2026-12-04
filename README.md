# Biblia-APP

Aplicación de escritorio para Linux para leer la Biblia, con confesiones de fe y catecismos.

Los paquetes instalan la aplicación de escritorio (ventana nativa, sin navegador).  
Los módulos de Biblias, confesiones de fe y catecismos **no se incluyen** en los paquetes: se descargan desde GitHub y se guardan en el directorio de datos del usuario.

## Debian / Ubuntu / derivados (APT)

### Instalar desde repositorio APT

```bash
echo "deb [trusted=yes] https://leo180g-bot.github.io/Biblia-APP/apt stable main" | sudo tee /etc/apt/sources.list.d/biblia-app.list
sudo apt update
sudo apt install biblia-app
```

Repositorio: carpeta [`apt/`](./apt/) dentro de este proyecto.

### Instalar un `.deb` local

```bash
sudo apt install ./build/deb/biblia-app_1.0.0_all.deb
```

O bien:

```bash
sudo dpkg -i ./build/deb/biblia-app_1.0.0_all.deb
sudo apt-get install -f
```

### Construir el `.deb`

```bash
bash packaging/build-deb.sh 1.0.0
```

Salida: `build/deb/biblia-app_1.0.0_all.deb`

### Actualizar / desinstalar

```bash
sudo apt update
sudo apt install --only-upgrade biblia-app
sudo apt remove biblia-app
```

Para quitar el repositorio:

```bash
sudo rm -f /etc/apt/sources.list.d/biblia-app.list
sudo apt update
```

## Fedora / RHEL / openSUSE (RPM)

### Construir e instalar desde el spec

El spec de RPM está en [`packaging/rpm/`](./packaging/rpm/).

```bash
# Fedora/RHEL
sudo dnf install rpm-build
bash packaging/build-rpm.sh 1.0.0
sudo dnf install ./build/rpm/RPMS/noarch/biblia-app-1.0.0-1*.noarch.rpm
```

```bash
# openSUSE
sudo zypper install rpm-build
bash packaging/build-rpm.sh 1.0.0
sudo zypper install ./build/rpm/RPMS/noarch/biblia-app-1.0.0-1*.noarch.rpm
```

### Desinstalar

```bash
# Fedora/RHEL
sudo dnf remove biblia-app

# openSUSE
sudo zypper remove biblia-app
```

## Arch Linux (PKGBUILD)

### Instalar desde PKGBUILD

El PKGBUILD está en [`packaging/arch/`](./packaging/arch/).

```bash
git clone https://github.com/leo180g-bot/Biblia-APP.git
cd Biblia-APP
bash packaging/build-arch.sh 1.0.0
cd build/arch
makepkg -si
```

También puedes copiar el `PKGBUILD` desde `packaging/arch/` y construirlo con `makepkg`.

### Desinstalar

```bash
sudo pacman -R biblia-app
```

## Tarball fuente

Para otros empaquetados o instalación manual desde código:

```bash
bash packaging/build-source.sh 1.0.0
```

Salida: `build/source/biblia-app-1.0.0.tar.gz`

## Ejecutar

Después de instalar, busca **Biblia** en el menú de aplicaciones o ejecuta:

```bash
biblia-app
```

Para probar sin instalar desde el código fuente:

```bash
python3 main.py
```

## Datos del usuario

Los datos del usuario (Biblias descargadas, notas, marcadores, configuración, caché de GitHub) se guardan en:

```text
~/.local/share/biblia-app
```

Para eliminarlos:

```bash
rm -rf ~/.local/share/biblia-app
```

## Notas

- Requiere Linux con entorno gráfico.
- Dependencias principales: Python 3.8+, PyGObject/GTK/WebKitGTK y `python3-webview` (según la distro).
- Al iniciar por primera vez, la app descarga desde GitHub los catálogos/contenidos que selecciones.
