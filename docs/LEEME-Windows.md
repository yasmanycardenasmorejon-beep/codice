# Codice 1.2.15 — Windows (compilacion)

Este paquete es el codigo fuente para Windows. No incluye un .exe ya
compilado porque no se pudo generar un binario Windows nativo desde este
equipo. Para obtener el ejecutable, compila en Windows o usa el workflow de
GitHub Actions.

## Requisitos

- Windows 10/11 con Python 3.10+ (`py -3`).
- Git (opcional si ya tienes la carpeta).
- Conexion para descargar dependencias.

## Compilar

Abre PowerShell o CMD en esta carpeta:

```bat
py -3 -m pip install --upgrade pip
py -3 -m pip install PyInstaller PySide6-Essentials reportlab Pillow
py construir_todo.py
```

La entrega queda en `build/entrega` con `codice.exe`, `CodiceIDE.exe`, etc.
Despues comprime esa carpeta y súbela a una Release.

## Ejecutar sin compilar

```bat
py codice.py --version
py codice.py ejemplos\01_hola_mundo.codice
```

Si tienes Python y las librerias del interprete, el codigo fuente funciona.
Para la interfaz grafica puede necesitar PySide6/Tkinter segun la app.
