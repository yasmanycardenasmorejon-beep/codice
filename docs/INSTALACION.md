# Instalación de Códice 1.2.15 por sistema operativo

Códice 1.2.15 está en la sección **Releases** del repositorio:

`https://github.com/yasmanycardenasmorejon-beep/codice/releases/tag/v1.2.15`

Los binarios y paquetes no están en el repositorio; se descargan ahí. En esta release hay:

- `codice_1.2.15_amd64.deb`: paquete apt para Linux x86_64 (Debian/Ubuntu).
- `CodiceLinux-1.2.15-x86_64.tar.gz`: binario Linux x86_64 con instalador.
- `CodiceMacOS-1.2.15-fuente.tar.gz`: código fuente para macOS.
- `CodiceWindows-1.2.15-fuente.zip`: código fuente para Windows.

## Linux x86_64: `.deb` (Debian/Ubuntu)

Este es el método más simple para sistemas Debian/Ubuntu. Descarga el `.deb` y ejecútalo desde la carpeta donde quedó:

```bash
cd ~/Descargas

gh release download v1.2.15 \
  --repo yasmanycardenasmorejon-beep/codice \
  --pattern 'codice_1.2.15_amd64.deb' \
  --dir .

sha256sum codice_1.2.15_amd64.deb
# esperado:
# a8df611f484060bbf5530b3124e345be7d7b023ef2eb3d5d241d8d737c6998fa

sudo apt install ./codice_1.2.15_amd64.deb
codice --version
CodiceIDE
```

El paquete instala `/opt/codice`, crea `/usr/local/bin/codice` y `/usr/local/bin/CodiceIDE`, y añade dos entradas de escritorio. apt resuelve `libc6` y `zlib1g`.

Si `apt` dice que no encuentra el paquete, revisa que estés en la carpeta del `.deb` y que el nombre sea exacto; el `./` delante del nombre es importante para que apt trate el archivo como paquete local.

## Linux x86_64: `tar.gz`

Si prefieres instalación por usuario, sin root:

```bash
cd ~/Descargas

gh release download v1.2.15 \
  --repo yasmanycardenasmorejon-beep/codice \
  --pattern 'CodiceLinux-1.2.15-x86_64.tar.gz' \
  --dir .

tar -xzf CodiceLinux-1.2.15-x86_64.tar.gz
cd CodiceLinux-1.2.15-x86_64
./instalar.sh
codice --version
```

Instala en `~/.local/Codice` y crea enlaces en `~/.local/bin`. Si `codice` no se encuentra, añade `~/.local/bin` al `PATH` o abre una terminal nueva.

Para ARM (`aarch64`) no hay binario oficial en esta release. Para probar, usa la fuente con Python 3:

```bash
git clone https://github.com/yasmanycardenasmorejon-beep/codice.git
cd codice
python3 codice.py ejemplos/01_hola_mundo.codice
```

## macOS: paquete de fuente

No hay binario precompilado de macOS en 1.2.15; hay que compilarlo. Requiere macOS con Xcode Command Line Tools y Python 3. El script avisa si falta Tkinter.

```bash
cd ~/Descargas

gh release download v1.2.15 \
  --repo yasmanycardenasmorejon-beep/codice \
  --pattern 'CodiceMacOS-1.2.15-fuente.tar.gz' \
  --dir .

tar -xzf CodiceMacOS-1.2.15-fuente.tar.gz
cd Codice-GitHub-1.2.15

./build_macos.sh
```

El script crea `dist_macos/CodiceMacOS-1.2.15-<arquitectura>.tar.gz`. Extrae ese paquete y ejecuta su instalador:

```bash
tar -xzf "dist_macos/CodiceMacOS-1.2.15-$(uname -m).tar.gz"
cd "CodiceMacOS-1.2.15-$(uname -m)"
./instalar.sh
codice --version
```

Si falta Xcode Command Line Tools:

```bash
xcode-select --install
```

macOS puede pedir aprobación en **Privacidad y seguridad** porque el binario no está firmado ni notarizado. También puedes usar el workflow de GitHub Actions para compilar.

## Windows: paquete de fuente

No hay binario precompilado de Windows en 1.2.15; hay que compilarlo. Requiere Windows 10/11, Python 3.10+ y el lanzador `py`.

En PowerShell:

```powershell
cd $HOME\Downloads

Expand-Archive .\CodiceWindows-1.2.15-fuente.zip -DestinationPath .
cd .\Codice-GitHub-1.2.15

py -3 -m pip install --upgrade pip
py -3 -m pip install PyInstaller PySide6-Essentials reportlab Pillow
py construir_todo.py
```

La entrega queda en `build\entrega`. Ejecuta el instalador:

```powershell
.\build\entrega\InstaladorCodice.exe
```

Si el instalador no arranca, prueba `.\build\entrega\CodiceIDE.exe` o `.\build\entrega\codice.exe`. También puedes usar el workflow de GitHub Actions y descargar el artefacto.

## Verificar

En Linux/macOS/Windows, tras instalar:

```bash
codice --version
```

Debe responder algo equivalente a `Codice version 1.2.15`. Para verificar las sumas de los paquetes descargados:

```bash
sha256sum -c SHA256SUMS.txt
```

En Windows, usa `certutil -hashfile <archivo> SHA256` o el equivalente de tu sistema.

## Actualizar y desinstalar

- **`.deb`**: descarga el `.deb` de la nueva release y repite `sudo apt install ./codice_1.2.15_amd64.deb`. Para desinstalar: `sudo apt remove codice`.
- **`tar.gz` Linux**: vuelve a ejecutar `./instalar.sh` con la nueva carpeta, o elimina `~/.local/Codice` y los enlaces `~/.local/bin/codice` / `~/.local/bin/CodiceIDE`.
- **macOS/Windows compilados**: usa el desinstalador incluido cuando exista, o elimina la carpeta de instalación y los accesos creados. No sobrescribas una instalación sin respaldarla.