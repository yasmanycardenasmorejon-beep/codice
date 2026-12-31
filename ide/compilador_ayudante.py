# -*- coding: utf-8 -*-
"""Compilador autonomo de Codice: ejecuta PyInstaller desde un exe congelado.

Recibe la ruta de un JSON con la lista de argumentos de PyInstaller.
Permite compilar aplicaciones Codice sin tener Python instalado.
"""
import json
import sys


def main():
    if len(sys.argv) < 2:
        print("Uso: CompiladorCodice.exe <argumentos.json>")
        return 2
    with open(sys.argv[1], encoding="utf-8") as f:
        argumentos = json.load(f)
    from PyInstaller.__main__ import run
    run(argumentos)
    return 0


if __name__ == "__main__":
    sys.exit(main())
