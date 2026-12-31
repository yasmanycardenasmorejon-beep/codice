# -*- coding: utf-8 -*-
"""Logica de instalacion y actualizacion de Codice en Windows.

Instala en %LOCALAPPDATA%\\Codice, agrega la carpeta al PATH del usuario,
crea accesos directos y guarda la version en instalacion.txt.

La actualizacion (actualizar) sustituye solo los ejecutables del lenguaje
codice.exe, codice_app.exe, CodiceIDE.exe, CodiceDesigner.exe,
CompiladorCodice.exe, DesinstaladorCodice.exe y codice.py. No toca las
bibliotecas, ejemplos ni los datos del usuario; si un archivo no existe en
el paquete se deja el anterior. Las copias reintentan un numero limitado de
veces (por ejemplo, si un .exe esta abierto) y luego fallan con un mensaje
claro, sin bucles infinitos.
"""

import ctypes
import datetime
import os
import shutil
import subprocess
import sys
import time
import winreg

NOMBRE = "Codice"
VERSION = "1.2.15"

# Ejecutables que forman el lenguaje/aplicaciones y se actualizan juntos.
ELEMENTOS = ["codice.exe", "codice_app.exe", "CodiceIDE.exe", "CodiceDesigner.exe",
             "CompiladorCodice.exe", "DesinstaladorCodice.exe", "codice.py"]
# Alias aceptados en el paquete (por ejemplo IDE.EXE / CODICEDECIGNER.EXE).
ALIASES = {
    "CodiceIDE.exe": ["CodiceIDE.exe", "IDE.EXE", "ide.exe"],
    "CodiceDesigner.exe": ["CodiceDesigner.exe", "CODICEDECIGNER.EXE"],
    "codice.exe": ["codice.exe"],
    "codice_app.exe": ["codice_app.exe"],
    "CompiladorCodice.exe": ["CompiladorCodice.exe"],
    "DesinstaladorCodice.exe": ["DesinstaladorCodice.exe"],
    "codice.py": ["codice.py"],
}
CARPETAS = ["librerias", "ejemplos", "assets", "manual", "plantillas",
            "interprete", "python_portatil"]

INTENTOS_COPIA = 3
ESPERA_COPIA = 0.4


class ErrorInstalacion(Exception):
    pass


# ---------------------------------------------------------------- rutas
def carpeta_paquete():
    """Carpeta del ejecutable instalador si junto a el hay un lenguaje.

    Sirve para actualizar desde D:\\actualizacion sin recompilar.
    """
    if getattr(sys, "frozen", False):
        base = os.path.dirname(os.path.abspath(sys.executable))
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    if os.path.isfile(os.path.join(base, "codice.exe")):
        return base
    return None


def _carpeta_empaquetada():
    empaquetada = getattr(sys, "_MEIPASS", None) if getattr(sys, "frozen", False) else None
    if empaquetada:
        return empaquetada
    base = os.path.dirname(os.path.abspath(__file__))
    candidatos = [
        os.path.join(base, "dist"),
        os.path.join(os.path.dirname(base), "dist"),
        os.path.join(os.path.dirname(base), "build", "dist"),
        os.path.dirname(base),
    ]
    for c in candidatos:
        if os.path.isfile(os.path.join(c, "codice.exe")):
            return c
    return base


def carpeta_recursos():
    """Carpeta de donde salen los archivos a instalar (con datos completos)."""
    env = os.environ.get("CODICE_RECURSOS")
    if env and os.path.isfile(os.path.join(env, "codice.exe")):
        return env
    return _carpeta_empaquetada()


def version_paquete(origen=None):
    """Version del paquete: version.txt junto al ejecutable o VERSION."""
    if origen is None:
        origen = carpeta_paquete() or os.path.dirname(
            os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
    for nombre in ("version.txt", "VERSION"):
        ruta = os.path.join(origen, nombre)
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                texto = f.read().strip()
            if texto:
                return texto.split()[0]
        except OSError:
            continue
    return VERSION


def ruta_instalacion():
    local = os.environ.get("LOCALAPPDATA")
    if not local:
        local = os.path.join(os.path.expanduser("~"), "AppData", "Local")
    return os.path.join(local, "Codice")


def instalado():
    return os.path.isfile(os.path.join(ruta_instalacion(), "codice.exe"))


def version_instalacion():
    ruta = os.path.join(ruta_instalacion(), "instalacion.txt")
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


# Alias por compatibilidad
version_instalada = version_instalacion


# ---------------------------------------------------------------- PATH / accesos
def _path_entorno():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as clave:
            valor, tipo = winreg.QueryValueEx(clave, "Path")
            return valor, tipo
    except FileNotFoundError:
        return "", winreg.REG_EXPAND_SZ


def _guardar_path(valor, tipo):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0,
                        winreg.KEY_WRITE) as clave:
        winreg.SetValueEx(clave, "Path", 0, tipo, valor)
    try:
        ctypes.windll.user32.SendMessageW(0xFFFF, 0x001A, 0, "Environment")
    except Exception:
        pass


def agregar_path(carpeta):
    valor, tipo = _path_entorno()
    partes = [p.strip() for p in valor.split(";") if p.strip()]
    objetivo = os.path.normcase(os.path.abspath(carpeta))
    ya = any(os.path.normcase(os.path.abspath(p)) == objetivo for p in partes)
    if not ya:
        partes.append(carpeta)
        _guardar_path(";".join(partes), tipo)
    return not ya


def quitar_path(carpeta):
    valor, tipo = _path_entorno()
    objetivo = os.path.normcase(os.path.abspath(carpeta))
    partes = [p.strip() for p in valor.split(";") if p.strip()]
    filtradas = [p for p in partes
                 if os.path.normcase(os.path.abspath(p)) != objetivo]
    if len(filtradas) != len(partes):
        _guardar_path(";".join(filtradas), tipo)
        return True
    return False


def crear_acceso_directorio(ruta_exe, nombre, argumentos=""):
    escritorio = os.path.join(os.path.expanduser("~"), "Desktop")
    if not os.path.isdir(escritorio):
        escritorio = os.path.join(os.path.expanduser("~"), "Escritorio")
    destino = os.path.join(escritorio, nombre + ".lnk")
    try:
        comando = (
            "$s=(New-Object -COM WScript.Shell).CreateShortcut('{destino}');"
            "$s.TargetPath='{exe}';"
            "$s.Arguments='{argumentos}';"
            "$s.WorkingDirectory='{carpeta}';"
            "$s.IconLocation='{icono}';"
            "$s.Save()"
        ).format(destino=destino.replace("'", "''"),
                 exe=ruta_exe.replace("'", "''"),
                 argumentos=argumentos.replace("'", "''"),
                 carpeta=os.path.dirname(ruta_exe),
                 icono=os.path.join(os.path.dirname(ruta_exe), "assets", "icono.ico"))
        subprocess.run(["powershell", "-NoProfile", "-Command", comando],
                       check=True, capture_output=True)
        return True
    except Exception:
        return False


def crear_terminal_bat():
    escritorio = os.path.join(os.path.expanduser("~"), "Desktop")
    if not os.path.isdir(escritorio):
        escritorio = os.path.join(os.path.expanduser("~"), "Escritorio")
    ruta = os.path.join(escritorio, "Terminal de Codice.bat")
    contenido = (
        "@echo off\r\n"
        "title Terminal de Codice\r\n"
        "cd /d \"{carpeta}\"\r\n"
        "echo Terminal de Codice - escribe 'codice' para empezar\r\n"
        "echo.\r\n"
        "cmd /k\r\n"
    ).format(carpeta=ruta_instalacion())
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(contenido)
        return True
    except OSError:
        return False


# ---------------------------------------------------------------- copia
def _copiar_reintento(origen, destino, intentos=INTENTOS_COPIA, espera=ESPERA_COPIA):
    """Copia un archivo reintentando pocas veces (archivo abierto/bloqueado)."""
    ultimo = None
    for intento in range(1, intentos + 1):
        try:
            shutil.copy2(origen, destino)
            return
        except (PermissionError, OSError) as e:
            ultimo = e
            if intento < intentos:
                time.sleep(espera)
    raise ErrorInstalacion(
        "No se pudo copiar {}\n"
        "Cierra la ventana o el programa que esta usando ese archivo y vuelve a intentar.\n"
        "({})".format(destino, ultimo))


def copiar_arbol(origen, destino, progreso=None):
    if not os.path.isdir(origen):
        return
    total = sum(len(archivos) for _, _, archivos in os.walk(origen))
    hechos = 0
    for raiz, _, archivos in os.walk(origen):
        relativo = os.path.relpath(raiz, origen)
        carpeta_destino = destino if relativo == "." else \
            os.path.join(destino, relativo)
        os.makedirs(carpeta_destino, exist_ok=True)
        for archivo in archivos:
            _copiar_reintento(os.path.join(raiz, archivo),
                              os.path.join(carpeta_destino, archivo))
            hechos += 1
            if progreso:
                progreso(hechos, total)


def _anotar(texto):
    try:
        ruta = os.path.join(ruta_instalacion(), "instalacion.log")
        with open(ruta, "a", encoding="utf-8") as f:
            f.write("{} {}\n".format(datetime.datetime.now().isoformat(timespec="seconds"), texto))
    except OSError:
        pass


# ---------------------------------------------------------------- instalacion
def _instalar_desde(origen, pasos, actualizar=False):
    destino = ruta_instalacion()
    version = version_paquete(origen)
    total = 5 if actualizar else 6

    if actualizar and not instalado():
        raise ErrorInstalacion(
            "Aun no hay Códice instalado en {}\nUsa el boton Instalar primero.".format(destino))

    pasos(0, total, "Preparando{}...".format(" la actualizacion" if actualizar else " la instalacion"))
    os.makedirs(destino, exist_ok=True)

    if actualizar:
        pasos(1, total, "Actualizando ejecutables del lenguaje...")
        actualizados = 0
        omitidos = []
        for elemento in ELEMENTOS:
            fuente = None
            for alias in ALIASES.get(elemento, [elemento]):
                candidato = os.path.join(origen, alias)
                if os.path.isfile(candidato):
                    fuente = candidato
                    break
            if fuente is None:
                omitidos.append(elemento)
                continue
            _copiar_reintento(fuente, os.path.join(destino, elemento))
            actualizados += 1
        pasos(2, total, "Actualizando accesos directos...")
        agregar_path(destino)
        crear_acceso_directorio(os.path.join(destino, "CodiceIDE.exe"), "Codice")
        crear_acceso_directorio(os.path.join(destino, "CodiceDesigner.exe"),
                                "Codice Designer")
        crear_acceso_directorio(os.path.join(destino, "codice.exe"), "CodiceOS",
                                "codice.py")
        crear_terminal_bat()
        pasos(3, total, "Escribiendo version...")
        with open(os.path.join(destino, "instalacion.txt"), "w",
                  encoding="utf-8") as f:
            f.write("{} {}\n".format(version, datetime.date.today().isoformat()))
        pasos(4, total, "Listo.")
        _anotar("actualizacion a {} ({} ejecutables, {} omitidos)".format(
            version, actualizados, len(omitidos)))
        return True

    pasos(1, total, "Copiando programas...")
    for elemento in ELEMENTOS:
        ruta_origen = os.path.join(origen, elemento)
        if os.path.isfile(ruta_origen):
            _copiar_reintento(ruta_origen, os.path.join(destino, elemento))

    pasos(2, total, "Copiando bibliotecas...")
    for carpeta in CARPETAS:
        origen_c = os.path.join(origen, carpeta)
        if os.path.isdir(origen_c):
            destino_c = os.path.join(destino, carpeta)
            if os.path.isdir(destino_c):
                shutil.rmtree(destino_c, ignore_errors=True)
            copiar_arbol(origen_c, destino_c)

    pasos(3, total, "Registrando en el sistema...")
    agregar_path(destino)
    crear_acceso_directorio(os.path.join(destino, "CodiceIDE.exe"), "Codice")
    crear_acceso_directorio(os.path.join(destino, "CodiceDesigner.exe"),
                            "Codice Designer")
    crear_acceso_directorio(os.path.join(destino, "codice.exe"), "CodiceOS",
                            "codice.py")
    crear_terminal_bat()

    pasos(4, total, "Escribiendo registro...")
    with open(os.path.join(destino, "instalacion.txt"), "w",
              encoding="utf-8") as f:
        f.write("{} {}\n".format(version, datetime.date.today().isoformat()))

    pasos(5, total, "Instalacion completa.")
    _anotar("instalacion {}".format(version))
    return True


def instalar(pasos, origen=None):
    """Instala Codice. Por defecto usa los recursos empaquetados."""
    return _instalar_desde(origen or carpeta_recursos(), pasos, actualizar=False)


def actualizar(origen=None, pasos=None):
    """Actualiza los ejecutables del lenguaje desde 'origen' (o la carpeta del instalador)."""
    if pasos is None:
        def consola(p, t, txd):
            print("[{}/{}] {}".format(p, t, txd))
        pasos = consola
    if origen is None:
        origen = carpeta_paquete() or carpeta_recursos()
    if not os.path.isfile(os.path.join(origen, "codice.exe")) and \
            not any(os.path.isfile(os.path.join(origen, a)) for a in ALIASES["CodiceIDE.exe"]):
        raise ErrorInstalacion(
            "No se encontro el lenguaje en {}\n"
            "Deja ahí codice.exe (o IDE.EXE / CODICEDECIGNER.EXE) y vuelve a intentar.".format(origen))
    return _instalar_desde(origen, pasos, actualizar=True)


def desinstalar(pasos):
    destino = ruta_instalacion()
    pasos(0, 3, "Quitando del sistema...")
    quitar_path(destino)

    pasos(1, 3, "Borrando accesos directos...")
    escritorio = os.path.join(os.path.expanduser("~"), "Desktop")
    if not os.path.isdir(escritorio):
        escritorio = os.path.join(os.path.expanduser("~"), "Escritorio")
    for nombre in ("Codice.lnk", "Codice Designer.lnk", "CodiceOS.lnk",
                   "Terminal de Codice.bat"):
        ruta = os.path.join(escritorio, nombre)
        if os.path.isfile(ruta):
            try:
                os.remove(ruta)
            except OSError:
                pass

    pasos(2, 3, "Borrando archivos...")
    if os.path.isdir(destino):
        shutil.rmtree(destino, ignore_errors=True)

    pasos(3, 3, "Desinstalacion completa.")
    _anotar("desinstalacion")
    return True
