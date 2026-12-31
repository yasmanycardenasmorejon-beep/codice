# -*- coding: utf-8 -*-
"""Lanzador de Codice Designer (empaquetado por PyInstaller)."""

import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    BASE = sys._MEIPASS
sys.path.insert(0, os.path.dirname(BASE))

from interprete.errores import ErrorCodice  # noqa: E402
from interprete.nucleo import ejecutar_archivo  # noqa: E402


def main():
    ruta = os.path.join(BASE, "disenador_codice.py")
    if not os.path.isfile(ruta):
        ruta = os.path.join(os.path.dirname(BASE), "ide", "disenador_codice.py")
    if not os.path.isfile(ruta):
        sys.stdout.write("No se encontro el disenador.\n")
        return 1
    try:
        ejecutar_archivo(ruta, argumentos=sys.argv[1:])
    except ErrorCodice as e:
        sys.stdout.write(e.texto() + "\n")
        return 1
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
