# -*- coding: utf-8 -*-
"""Genera los specs de PyInstaller con rutas relativas y sin peso muerto.

Problemas que corrige de los specs anteriores:
- Rutas absolutas obsoletas (C:/Users/YazLyz/...) -> relativas a SPECPATH.
- collect_all('PySide6') empaquetaba QtWebEngine/Qt3D/Qml/Charts enteros
  (~250 MB) hasta en el CLI -> hooks estandar + excludes de modulos no usados.
- collect_all('reportlab') -> hook estandar.
- CodiceIDE.exe era una copia del disenador -> spec propio con editor_codice.py.
- CodiceDesigner embebia codice_app.exe (exe dentro de exe) -> el runtime
  congelado busca codice.exe/codice_app.exe junto al ejecutable (entrega).
- upx sobre DLLs Qt (riesgo AV) -> desactivado; optimize=1.

Uso: python generar_specs.py   (escribe los .spec en la raiz del proyecto)
"""
import os

RAIZ = os.path.dirname(os.path.abspath(__file__))

# Modulos del interprete que se importan de forma perezosa en runtime
# (importlib.import_module): PyInstaller no los ve, hay que declararlos.
INTERPRETE = [
    "interprete", "interprete.nucleo", "interprete.interprete",
    "interprete.parser", "interprete.lexer", "interprete.entorno",
    "interprete.valores", "interprete.errores", "interprete.sql",
    "interprete.pdf", "interprete.gui",
]

# Qt que el motor NO usa (qt.py solo importa QtCore/QtGui/QtWidgets).
QT_EXCLUDES = [
    "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick",
    "PySide6.Qt3DCore", "PySide6.Qt3DRender", "PySide6.Qt3DInput", "PySide6.Qt3DLogic",
    "PySide6.Qt3DAnimation", "PySide6.Qt3DExtras", "PySide6.QtQuick", "PySide6.QtQuickWidgets",
    "PySide6.QtQuick3D", "PySide6.QtQml", "PySide6.QtQmlCore", "PySide6.QtCharts",
    "PySide6.QtDataVisualization", "PySide6.QtMultimedia", "PySide6.QtMultimediaWidgets",
    "PySide6.QtBluetooth", "PySide6.QtNfc", "PySide6.QtPositioning", "PySide6.QtLocation",
    "PySide6.QtSensors", "PySide6.QtSerialPort", "PySide6.QtSerialBus",
    "PySide6.QtRemoteObjects", "PySide6.QtScxml", "PySide6.QtStateMachine",
    "PySide6.QtTextToSpeech", "PySide6.QtPdf", "PySide6.QtPdfWidgets",
    "PySide6.QtHttpServer", "PySide6.QtWebSockets", "PySide6.QtWebChannel",
    "PySide6.QtNetworkAuth", "PySide6.QtSpatialAudio", "PySide6.QtGraphs",
    "PySide6.QtDesigner", "PySide6.QtHelp", "PySide6.QtUiTools", "PySide6.QtTest",
]

PLANTILLA = """# -*- mode: python ; coding: utf-8 -*-
# Generado por generar_specs.py -- no editar a mano.
import os

RAIZ = SPECPATH

datas = {datas}
binaries = []
hiddenimports = {hiddenimports!r}
{coleccion}
a = Analysis(
    [{entrada}],
    pathex=[RAIZ{pathex_extra}],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes={excludes!r},
    noarchive=False,
    optimize=1,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name={nombre!r},
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console={console},
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(RAIZ, 'assets', 'icono.ico'),
    onefile=True,
)
"""


def _r(*partes):
    """Ruta relativa a SPECPATH (se evalua dentro del spec)."""
    return "os.path.join(RAIZ, {})".format(", ".join(repr(p) for p in partes))


def datas_de(*carpetas):
    pares = []
    for c in carpetas:
        if isinstance(c, tuple):
            src, dst = c
        else:
            src, dst = c, c
        pares.append("({}, {})".format(_r(*src.split("/")), repr(dst)))
    return "[{}]".format(", ".join(pares))


def escribir(nombre_spec, entrada, nombre, datas, hiddenimports, excludes,
             console=True, pathex_extra="", coleccion=None):
    lineas_coleccion = ""
    if coleccion:
        lineas_coleccion = (
            "from PyInstaller.utils.hooks import collect_all\n"
            "_d, _b, _h = collect_all({!r})\n"
            "datas = datas + _d\n"
            "binaries = _b\n"
            "hiddenimports = hiddenimports + _h\n"
        ).format(coleccion)
    texto = PLANTILLA.format(
        datas=datas, hiddenimports=hiddenimports, entrada=entrada,
        pathex_extra=pathex_extra, excludes=excludes, nombre=nombre,
        console=console, coleccion=lineas_coleccion)
    with open(os.path.join(RAIZ, nombre_spec), "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)
    print("generado:", nombre_spec)


def main():
    comunes = [("librerias", "librerias"), ("ejemplos", "ejemplos"), ("assets", "assets")]
    # El vsix de la extension de VS Code es opcional: se empaqueta solo si existe,
    # para que el IDE compile/ejecute incluso si falta ese binario.
    vsix = "extensiones/vscode-codice/release/codice-lenguaje-1.2.15.vsix"
    extras_codice = ([ (vsix, vsix) ] if os.path.isdir(os.path.join(RAIZ, "extensiones", "vscode-codice", "release")) else [])
    qt = INTERPRETE + ["interprete.qt", "PySide6.QtCore", "PySide6.QtGui", "PySide6.QtWidgets", "PySide6.QtNetwork", "PySide6.QtSql", "PySide6.QtXml"]

    # CLI y runtime de apps: console / windowed, con Qt minimo y reportlab.
    escribir("codice.spec", _r("codice.py"), "codice",
             datas_de(*comunes), qt, QT_EXCLUDES, console=True)
    escribir("codice_app.spec", _r("codice.py"), "codice_app",
             datas_de(*comunes), qt, QT_EXCLUDES, console=False)

    # IDE real: editor Tkinter, pero incluye PySide6 (perezoso) para que su
    # interprete embebido pueda ejecutar ejemplos qt6 con F5.
    escribir("CodiceIDE.spec", _r("ide", "editor_codice.py"), "CodiceIDE",
             datas_de(*comunes, *extras_codice),
                          qt + ["PIL", "PIL.Image", "PIL.ImageTk"],
             QT_EXCLUDES, console=False)

    # Disenador: sin exe embebido; el runtime va junto al exe en la entrega.
    escribir("CodiceDesigner.spec", _r("ide", "disenador_lanzador.py"), "CodiceDesigner",
             datas_de(("ide/disenador_codice.py", "."), ("plantillas", "plantillas"), *comunes),
             qt, QT_EXCLUDES, console=False,
             pathex_extra=", " + _r("ide"))

    # Compilador autonomo: PyInstaller congelado para compilar sin Python.
    escribir("CompiladorCodice.spec", _r("ide", "compilador_ayudante.py"),
             "CompiladorCodice", datas_de(), [],
             ["PySide6", "tkinter", "reportlab", "PIL"], console=True,
             pathex_extra=", " + _r("ide"), coleccion="PyInstaller")

    # Desinstalador: solo Tkinter.
    escribir("DesinstaladorCodice.spec", _r("instalador", "desinstalador_gui.py"),
             "DesinstaladorCodice", datas_de(("assets", "assets")),
             [], ["PySide6"], console=False,
             pathex_extra=", " + _r("instalador"))

    # Instalador: embebe los exes YA ligeros (antes 1.4 GB por exes anidados).
    exes = [("build/dist/codice.exe", "."), ("build/dist/codice_app.exe", "."),
            ("build/dist/CodiceIDE.exe", "."),
            ("build/dist/CodiceDesigner.exe", "."),
            ("build/dist/CompiladorCodice.exe", "."),
            ("build/dist/DesinstaladorCodice.exe", "."),
            ("interprete", "interprete"), ("codice.py", "."),
            ("plantillas", "plantillas"),
            ("build/python_portatil", "python_portatil")]
    escribir("InstaladorCodice.spec", _r("instalador", "instalador_gui.py"),
             "InstaladorCodice",
             datas_de(*exes, *comunes, ("manual", "manual")),
             [], ["PySide6"], console=False,
             pathex_extra=", " + _r("instalador"))


if __name__ == "__main__":
    main()
