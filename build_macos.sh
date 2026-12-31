#!/usr/bin/env bash
# Construye la version macOS de Codice (ejecutables autocontenidos con PyInstaller:
# no necesitan Python del sistema para ejecutarse). Equivalente a build_linux.sh.
# Uso:  ./build_macos.sh
# Requiere: macOS con Xcode Command Line Tools y Python 3 (venv).
set -euo pipefail
cd "$(dirname "$0")"

VERSION="1.2.15"
OUT="dist_macos"
ARCH="$(uname -m)"
PKG="$OUT/CodiceMacOS-$VERSION-$ARCH"
SPECS=("codice.spec" "codice_app.spec" "CodiceIDE.spec" "CodiceDesigner.spec" "CompiladorCodice.spec")

echo "== Codice macOS $VERSION ($ARCH): construyendo =="

# 1) Herramientas del sistema (solo para compilar; el paquete final no las usa)
if ! command -v python3 >/dev/null 2>&1; then
  echo "Falta python3. Instala con: xcode-select --install  (o 'brew install python')"
  exit 1
fi
if ! xcode-select -p >/dev/null 2>&1; then
  echo "Instala Xcode Command Line Tools: xcode-select --install"
  exit 1
fi
# Tkinter es necesario para compilar CodiceIDE (Tkinter). En macOS, el Python
# de python.org lo incluye; con Homebrew puede hacer falta: brew install python-tk
if ! python3 -c "import tkinter" >/dev/null 2>&1; then
  echo "AVISO: no se encontro tkinter (Tkinter)."
  echo "  - Usa el instalador oficial de python.org (incluye Tkinter), o"
  echo "  - Con Homebrew: brew install python-tk   (y reintenta)."
  echo "  Si aun asi falla la compilacion de CodiceIDE, instala Tkinter y vuelve a ejecutar."
fi

# 2) Entorno de compilacion aislado
python3 -m venv .venv_macos
# shellcheck disable=SC1091
. .venv_macos/bin/activate
python -m pip install --upgrade pip
python -m pip install PyInstaller PySide6-Essentials reportlab Pillow

# 3) Regenerar specs y quitar el icono .ico (Windows); usar .icns si existe
python generar_specs.py
if [ -f assets/icono.icns ]; then
  ICON="os.path.join(RAIZ, 'assets', 'icono.icns')"
else
  ICON=None
fi
for spec in "${SPECS[@]}"; do
  # quita cualquier icon=.ico del spec (no aplica en macOS salvo .icns)
  sed -E "/icon=os\.path\.join\(RAIZ, 'assets', 'icono\.ico'\)/d" "$spec"
done

# 4) Compilar los cinco ejecutables
mkdir -p "$OUT"
for spec in "${SPECS[@]}"; do
  echo "== PyInstaller: $spec =="
  pyinstaller --noconfirm --distpath "$OUT" --workpath build_macos/work "$spec"
done

# 5) Montar la entrega
rm -rf "$PKG"
mkdir -p "$PKG"
cp "$OUT/codice" "$OUT/codice_app" "$OUT/CodiceIDE" "$OUT/CodiceDesigner" "$OUT/CompiladorCodice" "$PKG"/
cp -r librerias ejemplos assets manual plantillas interprete codice.py "$PKG"/

# 6) Instalador local y accesos
cat > "$PKG/instalar.sh" <<'EOS'
#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
DEST="${1:-$HOME/Applications/Codice}"
mkdir -p "$DEST"
cp -a "$DIR"/. "$DEST"/
mkdir -p "$HOME/.local/bin"
for app in codice codice_app CodiceIDE CodiceDesigner CompiladorCodice; do
  if [ -x "$DEST/$app" ]; then
    ln -sf "$DEST/$app" "$HOME/.local/bin/$app"
  fi
done
echo "Codice instalado en $DEST"
echo "Abre una terminal nueva o usa: codice archivo.codice / CodiceIDE / CodiceDesigner"
EOS
chmod +x "$PKG/instalar.sh"

# 7) LEEME
cat > "$PKG/LEEME_macOS.txt" <<EOF
Codice $VERSION - macOS ($ARCH)
================================

Este paquete es autonomo: los ejecutables incluyen su propio Python
(PyInstaller). No necesitas instalar Python en el sistema para usarlo.

Instalacion:
  ./instalar.sh
  (o ./instalar.sh /ruta/destino)

Comandos disponibles tras instalar:
  codice archivo.codice          ejecuta un programa (CLI/REPL)
  codice_app                     aplicacion de escritorio (Qt6)
  CodiceIDE                      IDE (Tkinter)
  CodiceDesigner                 disenador visual (Qt6)
  CompiladorCodice               compilador/ayudante

Incluye: librerias (qt6, escritorio, ...), ejemplos, plantillas,
manual y el interprete.

Notas:
- Para desarrollar el lenguaje puedes ejecutar la fuente con Python 3
  (python codice.py / python -m ...) sin compilar.
- Para compilar una app a ejecutable autonomo usa CodiceDesigner o
  CompiladorCodice, o el script build_macos.sh.
EOF

# 8) Tarball
tar -czf "$OUT/CodiceMacOS-$VERSION-$ARCH.tar.gz" -C "$OUT" "CodiceMacOS-$VERSION-$ARCH"
echo "Listo: $OUT/CodiceMacOS-$VERSION-$ARCH.tar.gz"
echo "Extrae y ejecuta: tar -xzf ... && cd ... && ./instalar.sh"