# Biblia-APP

Aplicación de escritorio para Linux para leer la Biblia, con confesiones de fe y catecismos.

## Instalación desde repositorio APT (.deb)

El paquete `.deb` instala la aplicación de escritorio (ventana nativa, sin navegador).  
Los módulos de Biblias, confesiones de fe y catecismos **no se incluyen** en el paquete: se descargan desde GitHub y se guardan en el directorio de datos del usuario.

### 1. Agregar el repositorio

```bash
echo "deb [trusted=yes] https://leo180g-bot.github.io/Biblia-APP/apt stable main" | sudo tee /etc/apt/sources.list.d/biblia-app.list
sudo apt update
```

### 2. Instalar

```bash
sudo apt install biblia-app
```

### 3. Ejecutar

Desde el menú de aplicaciones busca **Biblia**, o ejecuta en terminal:

```bash
biblia-app
```

## Instalación manual desde archivo `.deb`

Si ya tienes el paquete generado localmente:

```bash
sudo apt install ./build/deb/biblia-app_1.0.0_all.deb
```

O bien:

```bash
sudo dpkg -i ./build/deb/biblia-app_1.0.0_all.deb
sudo apt-get install -f
```

## Actualizar

```bash
sudo apt update
sudo apt install --only-upgrade biblia-app
```

Si instalaste desde un `.deb` local reconstruido con la misma versión:

```bash
sudo apt install --reinstall ./build/deb/biblia-app_1.0.0_all.deb
```

## Desinstalar

```bash
sudo apt remove biblia-app
```

Para eliminar también la configuración y el listado del repositorio:

```bash
sudo apt remove biblia-app
sudo rm -f /etc/apt/sources.list.d/biblia-app.list
sudo apt update
```

Los datos del usuario (Biblias descargadas, notas, marcadores, configuración) se guardan en:

```text
~/.local/share/biblia-app
```

Si también quieres borrarlos:

```bash
rm -rf ~/.local/share/biblia-app
```

## Notas

- Requiere Linux con entorno gráfico y dependencias GTK/WebKit (`python3-webview`, `python3-gi`, WebKitGTK).
- Al iniciar por primera vez, descarga desde GitHub los catálogos/contenidos que selecciones.
- Para probar sin instalar desde fuente: `python3 main.py`.
