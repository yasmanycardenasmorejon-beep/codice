# Códice (Codice)

Lenguaje de programación **100 % en español**, con terminal, IDE, diseñador visual, bibliotecas, ejemplos y manual.

Códice —también escrito Codice— es un lenguaje y un ecosistema de desarrollo: puedes escribir programas en español, usar una terminal con comandos del sistema, crear aplicaciones con un IDE y un diseñador visual, y compilar o traducir tu código.

> Versión 1.2.15. El código fuente está en este repositorio; los instaladores se publican en **Releases** (y, en esta entrega local, en la carpeta `Codice-1.2.15-installadores`).

## Qué incluye

- **Terminal `codice`** con comandos del sistema: `ruta`, `cambiar`, `listar`, `buscar`, `ver`, `copiar`, `mover`...
- **21 bibliotecas**: matemáticas, textos, listas, fechas, archivos, finanzas, JSON, SQLite, PDF, gráficas, interfaz (Tkinter y Qt6), red, compresión, comandos de terminal, Android (proyectos y pantallas), conversión Códice <-> Python, copia de binarios y más.
- **Codice Designer**: crea aplicaciones arrastrando controles, con pestañas de código por objeto, editor de tablas, base de datos SQLite y compilación a ejecutables.
- **Editor de texto puro**: el IDE también abre y guarda archivos de texto (`.txt`, `.md`, `.json`, `.csv`, etc.) con números de línea.
- **Manual y ejemplos** en PDF y en el repositorio.

## Estructura

- `interprete/`, `ide/`, `librerias/`: núcleo, IDE y bibliotecas.
- `instalador/`: instalador y desinstalador.
- `ejemplos/` y `pruebas/`: ejemplos y pruebas.
- `manual/` y `docs/`: documentación y guías de mantenimiento.
- Los binarios y paquetes de instalación no se incluyen en el repositorio; van en Releases.

## Instalación

### Desde fuente (recomendado para probar)

Requiere Python 3. Clona el repositorio y ejecuta:

```bash
git clone https://github.com/yasmanycardenasmorejon-beep/codice.git
cd codice
python3 codice.py ejemplos/01_hola_mundo.codice
```

Si `python3` no está disponible, instálalo con tu gestor de paquetes (apt, dnf, brew, etc.). Para el IDE o la aplicación de escritorio, usa el ejecutable que publica una Release o compila con los scripts incluidos.

### Desde una Release

En la pestaña **Releases** descarga el paquete de tu plataforma (Linux, macOS o Windows), el `.vsix` para VS Code o el ZIP de fuente. Sigue el `LEEME` o `instalar.sh` incluido y verifica las sumas con `SHA256SUMS.txt`.

> Si la sección Releases está vacía todavía, usa la instalación desde fuente. Ahí se publicarán binarios y paquetes.

### Instalación por sistema operativo

Para el detalle completo (requisitos, verificación y desinstalación): [docs/INSTALACION.md](docs/INSTALACION.md).

#### Linux x86_64 con Debian/Ubuntu (`.deb`)

```bash
cd ~/Descargas
gh release download v1.2.15 \
  --repo yasmanycardenasmorejon-beep/codice \
  --pattern 'codice_1.2.15_amd64.deb' \
  --dir .
sudo apt install ./codice_1.2.15_amd64.deb
codice --version
CodiceIDE
```

#### Linux x86_64 con `tar.gz`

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

#### macOS (fuente)

```bash
cd ~/Descargas
gh release download v1.2.15 \
  --repo yasmanycardenasmorejon-beep/codice \
  --pattern 'CodiceMacOS-1.2.15-fuente.tar.gz' \
  --dir .
tar -xzf CodiceMacOS-1.2.15-fuente.tar.gz
cd Codice-GitHub-1.2.15
./build_macos.sh
tar -xzf "dist_macos/CodiceMacOS-1.2.15-$(uname -m).tar.gz"
cd "CodiceMacOS-1.2.15-$(uname -m)"
./instalar.sh
codice --version
```

Necesita Xcode Command Line Tools y Python 3; el script avisa si falta Tkinter. macOS puede pedir aprobación en Privacidad y seguridad porque el binario no está firmado/notarizado.

#### Windows (fuente, PowerShell)

```powershell
cd $HOME\Downloads
Expand-Archive .\CodiceWindows-1.2.15-fuente.zip -DestinationPath .
cd .\Codice-GitHub-1.2.15
py -3 -m pip install --upgrade pip
py -3 -m pip install PyInstaller PySide6-Essentials reportlab Pillow
py construir_todo.py
.\build\entrega\InstaladorCodice.exe
```

Requiere Python 3.10+ y `py`. La entrega queda en `build\entrega`; si el instalador no arranca, ejecuta `CodiceIDE.exe` desde esa carpeta.

#### Linux ARM

No hay binario ARM oficial. Para probar, usa la fuente con Python 3:

```bash
git clone https://github.com/yasmanycardenasmorejon-beep/codice.git
cd codice
python3 codice.py ejemplos/01_hola_mundo.codice
```

Para compilar un binario en ARM necesitas compilar desde la fuente y ajustar el script/empaquetado; no hay paquete oficial.

## Ejemplo

El archivo `ejemplos/01_hola_mundo.codice` contiene un ejemplo básico:

```codeice
variable saludo = "Hola"
imprimir(saludo + " mundo")

variable numero = 42
si numero > 10 y numero < 100
    imprimir("intermedio")
fin

funcion doble(n)
    retornar n * 2
fin
imprimir("doble(21) =", doble(21))
```

Puedes ejecutarlo con:

```bash
python3 codice.py ejemplos/01_hola_mundo.codice
```

## Compilar y traducir

```bash
codice compilar programa.codice --plataforma windows
codice compilar programa.codice --plataforma linux
codice compilar programa.codice --plataforma macos

codice traducir programa.codice programa.py
codice traducir programa.py programa.codice
```

La conversión cubre un subconjunto de Códice y Python; no es un traductor universal. La librería `traduccion` también puede copiar archivos binarios (`.iso`, `.zip`, `.pdf`, imágenes) sin alterar sus bytes.

## Documentación

- `manual/MANUAL.pdf` — manual completo.
- `COMANDOS.md` — operadores y comandos.
- `manual/COMANDOS_COMPILAR.pdf` — compilación y bibliotecas.
- `manual/` — guías del IDE, publicación y repositorio.
- `docs/LEEME_GITHUB.md` — cómo publicar en GitHub.
- `docs/INSTALACION.md` — comandos de instalación por sistema operativo.
- `docs/LEEME-CI.md` — integración continua.
- `docs/LEEME-Windows.md` — compilación en Windows.
- `docs/PROYECTO_CODICE.md` — resumen del proyecto.

## Licencia

Códice se distribuye con una **licencia semi-libre** (no es una licencia OSI):

- **Uso gratuito**: personal, educativo y no comercial, incluido usar, copiar, modificar y distribuir con esos fines.
- **Uso comercial**: requiere una **licencia comercial** previa. Si tú o tu empresa obtienen ingresos con Códice (productos, servicios, formación de pago, soporte u obra derivada comercializada), debes adquirirla.
- Las obras derivadas conservan esta licencia; no se puede relicenciar el núcleo como código cerrado ni como licencia OSI.
- No se puede usar el nombre “Códice” ni sus logos para otro producto sin permiso escrito.

Consulta `LICENSE` (copia de `LICENCIA_SEMILIBRE.txt`). Para una licencia comercial, abre un issue o contacta al mantenedor.

## Contribuir

Consulta [CONTRIBUTING.md](CONTRIBUTING.md) para el flujo completo.

1. Abre un issue usando la plantilla correspondiente (error, mejora o documentación) y describe la versión, el sistema operativo, el comando y un archivo mínimo que reproduzca el problema.
2. Para cambios, abre un pull request con pruebas cuando aplique.
3. No incluyas tokens, contraseñas, claves privadas ni binarios enormes en el repositorio.
4. Sigue la licencia semi-libre al distribuir modificaciones.

## Enlaces

- Repositorio: https://github.com/yasmanycardenasmorejon-beep/codice
- Releases: https://github.com/yasmanycardenasmorejon-beep/codice/releases
- Issues: https://github.com/yasmanycardenasmorejon-beep/codice/issues