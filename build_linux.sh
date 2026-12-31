#!/usr/bin/env bash
# Construye la versión Linux de Códice (sin Python del sistema en ejecución):
# empaqueta intérprete, IDE, diseñador y compilador con PyInstaller.
# Uso:  ./build_linux.sh
# Requiere Ubuntu/WSL con sudo (instala las dependencias si faltan).
set -euo pipefail
cd "$(dirname "$0")"

VERSION="1.2.15"
OUT="dist_linux"
PKG="$OUT/CodiceLinux-$VERSION-x86_64"
SPECS=("codice.spec" "codice_app.spec" "CodiceIDE.spec" "CodiceDesigner.spec" "CompiladorCodice.spec")

echo "== Códice Linux $VERSION: construyendo =="

# 1) Dependencias del sistema de construcción (no se usan en ejecución).
if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y python3 python3-venv python3-pip python3-tk
fi

# 2) Entorno de construcción aislado (el paquete final no depende de Python).
python3 -m venv .venv_linux
# shellcheck disable=SC1091
. .venv_linux/bin/activate
python -m pip install --upgrade pip
python -m pip install PyInstaller PySide6-Essentials reportlab Pillow

# 3) Regenerar los specs y quitar el icono .ico (no aplica en Linux).
python generar_specs.py
for spec in "${SPECS[@]}"; do
  sed -i "/icon=os.path.join(RAIZ, 'assets', 'icono.ico')/d" "$spec"
done

# 4) Compilar los cinco ejecutables.
mkdir -p "$OUT"
for spec in "${SPECS[@]}"; do
  echo "== PyInstaller: $spec =="
  pyinstaller --noconfirm --distpath "$OUT" --workpath build_linux/work "$spec"
done

# 5) Montar la entrega.
rm -rf "$PKG"
mkdir -p "$PKG"
cp "$OUT/codice" "$OUT/codice_app" "$OUT/CodiceIDE" "$OUT/CodiceDesigner" "$OUT/CompiladorCodice" "$PKG"/
cp -r librerias ejemplos assets manual plantillas interprete codice.py "$PKG"/

# 6) Instalador local y accesos directos.
cat > "$PKG/instalar.sh" <<'EOS'
#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
DEST="${1:-$HOME/.local/Codice}"
mkdir -p "$DEST"
cp -a "$DIR"/. "$DEST"/
mkdir -p "$HOME/.local/bin"
for app in codice codice_app CodiceIDE CodiceDesigner CompiladorCodice; do
  if [ -x "$DEST/$app" ]; then
    ln -sf "$DEST/$app" "$HOME/.local/bin/$app"
  fi
done
if [ -d "$HOME/.local/share/applications" ]; then
  cat > "$HOME/.local/share/applications/codice.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Códice
Comment=Lenguaje Códice: IDE, diseñador y compilador
Exec=$DEST/codice_app
Icon=$DEST/assets/icono.ico
Terminal=false
Categories=Development;
EOF
fi
echo "Códice instalado en $DEST"
echo "Abre una terminal nueva o usa: codice_archivo.codice / codice_app / CodiceIDE / CodiceDesigner"
EOS
chmod +x "$PKG/instalar.sh"

# 7) LEEME.
cat > "$PKG/LEEME_Linux.txt" <<EOF
Códice $VERSION - Linux x86_64
================================

Este paquete es autónomo: los ejecutables incluyen su propio Python
(PyInstaller). No necesitas instalar Python en el sistema para usarlo.

Instalación:
  ./instalar.sh
  (o ./instalar.sh /ruta/destino)

Comandos disponibles tras instalar:
  codice archivo.codice          ejecuta un programa (CLI/REPL)
  codice_app                     aplicación de escritorio (Qt6)
  CodiceIDE                      IDE (Tkinter)
  CodiceDesigner                 diseñador visual (Qt6)
  CompiladorCodice               compilador/ayudante

Incluye: librerías (qt6, escritorio, ...), ejemplos, plantillas,
manual y el intérprete.

Notas:
- La versión nativa de Windows (motor Rust, sin Python) es distinta;
  este paquete Linux usa el intérprete Python empaquetado.
- Para crear aplicaciones de escritorio usa codice_app o CodiceDesigner
  y la biblioteca qt6/escritorio; el IDE es CodiceIDE/codice_app.
- Si el sistema no tiene sudo, ejecuta el script como root o instala
  antes las dependencias indicadas en el inicio del build.
EOF

# 8) Tarball.
tar -czf "$OUT/CodiceLinux-$VERSION-x86_64.tar.gz" -C "$OUT" "CodiceLinux-$VERSION-x86_64"
echo "Listo: $OUT/CodiceLinux-$VERSION-x86_64.tar.gz"
echo "Instálalo con: tar -xzf ... && cd ... && ./instalar.sh"