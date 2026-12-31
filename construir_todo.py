# Construir todo (release de Windows)
"""
Genera los specs ligeros y construye los ejecutables con PyInstaller.

Uso:
    python construir_todo.py            # construye todo
    python construir_todo.py codice     # solo algunos (nombres sin .spec)

Requiere: Python 3, PyInstaller, PySide6 (o PySide6-Essentials) y reportlab.
Los specs se generan con rutas relativas (generar_specs.py); los ejecutables
quedan en build/dist y la entrega completa en build/entrega.
"""

import os
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(RAIZ, "build")
DIST = os.path.join(BUILD, "dist")
WORK = os.path.join(BUILD, "work")
ENTREGA = os.path.join(BUILD, "entrega")

# Orden importante: el instalador embebe los demas exes ya construidos.
SPECS = ["codice_app.spec", "codice.spec", "CodiceIDE.spec",
         "CodiceDesigner.spec", "DesinstaladorCodice.spec",
         "InstaladorCodice.spec"]


def main():
    elegidos = sys.argv[1:]
    subprocess.run([sys.executable, os.path.join(RAIZ, "generar_specs.py")],
                   check=True, cwd=RAIZ)
    os.makedirs(DIST, exist_ok=True)
    os.makedirs(ENTREGA, exist_ok=True)
    for spec in SPECS:
        if elegidos and os.path.splitext(spec)[0] not in elegidos:
            continue
        print("== Construyendo {} ==".format(spec))
        subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm",
                        "--distpath", DIST, "--workpath", WORK, spec],
                       check=True, cwd=RAIZ)
    exes = ["codice.exe", "codice_app.exe", "CodiceIDE.exe", "CodiceDesigner.exe",
            "DesinstaladorCodice.exe", "InstaladorCodice.exe"]
    for exe in exes:
        origen = os.path.join(DIST, exe)
        if os.path.isfile(origen):
            shutil.copy2(origen, os.path.join(ENTREGA, exe))
            print("Copiado a entrega: {} ({:.1f} MB)".format(
                exe, os.path.getsize(origen) / 1e6))
    for carpeta in ("librerias", "ejemplos", "assets", "plantillas", "interprete"):
        origen = os.path.join(RAIZ, carpeta)
        destino = os.path.join(ENTREGA, carpeta)
        if os.path.isdir(origen):
            if os.path.isdir(destino):
                shutil.rmtree(destino)
            shutil.copytree(origen, destino,
                            ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(os.path.join(RAIZ, "codice.py"), os.path.join(ENTREGA, "codice.py"))
    # Python portatil con PyInstaller: compilar sin Python del sistema.
    portatil = os.path.join(BUILD, "python_portatil")
    if os.path.isdir(portatil):
        destino = os.path.join(ENTREGA, "python_portatil")
        if os.path.isdir(destino):
            shutil.rmtree(destino)
        shutil.copytree(portatil, destino,
                        ignore=shutil.ignore_patterns("__pycache__"))
        print("Python portatil incluido en la entrega")
    os.makedirs(os.path.join(ENTREGA, "manual"), exist_ok=True)
    shutil.copy2(os.path.join(RAIZ, "manual", "MANUAL.pdf"),
                 os.path.join(ENTREGA, "manual", "MANUAL.pdf"))
    print("Release lista en {}".format(ENTREGA))


if __name__ == "__main__":
    main()
