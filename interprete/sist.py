# -*- coding: utf-8 -*-
"""Módulo sistema y dispositivos del lenguaje Codice.

Provee acceso a archivos, carpetas, red, tiempo, proceso, memoria, entorno,
impresora, teclado, pantalla, dispositivos de E/S y comunicacion serial.
Las funciones se instalan en el interprete como metodos _b_.
"""

import os
import threading
import sys
import time
import platform
import shutil
import csv
import json
import urllib.request
import urllib.parse
import socket
import hashlib
import datetime
import random as _random

try:
    import psutil
except Exception:
    psutil = None

try:
    import serial
except Exception:
    serial = None

try:
    import pyttsx3
except Exception:
    pyttsx3 = None

try:
    import keyboard
except Exception:
    keyboard = None

try:
    import winsound
except Exception:
    winsound = None

try:
    from PIL import ImageGrab
except Exception:
    ImageGrab = None
    Image = None

from interprete.errores import ErrorEjecucion
from interprete.valores import FuncionNativa

# Caché del contador de veces que se accede a periféricos exclusivos.
_win32_available = None
_linux_available = None
_macos_available = None
_serialized = threading.Lock()


def _si_win32():
    global _win32_available
    if _win32_available is None:
        try:
            import ctypes
            _win32_available = True
        except Exception:
            _win32_available = False
    return _win32_available


def _si_linux():
    global _linux_available
    if _linux_available is None:
        try:
            import fcntl
            _linux_available = True
        except Exception:
            _linux_available = False
    return _linux_available


def _si_macos():
    global _macos_available
    if _macos_available is None:
        try:
            import ctypes
            _macos_available = True
        except Exception:
            _macos_available = False
    return _macos_available


def _tomar_entrada(mensaje="", rango=None, longitud=1):
    """Lee una linea o un solo caracter del usuario."""
    interp = obtener_interprete_activo()
    if interp is not None:
        return interp.leer(texto(mensaje))
    return input(mensaje) if mensaje else input()


def _pausar():
    return _tomar_entrada("Presiona Enter para continuar...")


def _saludar(nombre=""):
    interp = obtener_interprete_activo()
    if interp is not None:
        interp.escribir("Hola, {}! Bienvenido a Codice.\n".format(nombre or "amigo"))
        return None
    print("Hola, {}! Bienvenido a Codice.".format(nombre or "amigo"))
    return None


def _imprimir(*valores):
    interp = obtener_interprete_activo()
    if interp is not None:
        interp.escribir(" ".join(_texto(v) for v in valores))
        return None
    print(*valores)
    return None


def _escribir(*valores):
    interp = obtener_interprete_activo()
    if interp is not None:
        interp.escribir("".join(_texto(v) for v in valores))
        return None
    return print(*valores)


def _listar_archivos(ruta="."):
    interp = obtener_interprete_activo()
    if interp is not None:
        try:
            items = sorted(os.listdir(ruta))
            return items
        except OSError as e:
            raise ErrorEjecucion("No se pudo listar: {}".format(e))
    return sorted(os.listdir(ruta))


def _crear_carpeta(ruta):
    interp = obtener_interprete_activo()
    if interp is not None:
        try:
            os.makedirs(ruta, exist_ok=True)
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo crear: {}".format(e))
    os.makedirs(ruta, exist_ok=True)
    return True


def _eliminar_ruta(ruta):
    interp = obtener_interprete_activo()
    if interp is not None:
        try:
            if os.path.isdir(ruta) and not os.path.islink(ruta):
                shutil.rmtree(ruta)
            else:
                os.remove(ruta)
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo eliminar: {}".format(e))
    if os.path.isdir(ruta) and not os.path.islink(ruta):
        shutil.rmtree(ruta)
    else:
        os.remove(ruta)
    return True


def _copiar_archivo(origen, destino):
    interp = obtener_interprete_activo()
    if interp is not None:
        try:
            shutil.copy2(origen, destino)
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo copiar: {}".format(e))
    shutil.copy2(origen, destino)
    return True


def _mover_archivo(origen, destino):
    interp = obtener_interprete_activo()
    if interp is not None:
        try:
            shutil.move(origen, destino)
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo mover: {}".format(e))
    shutil.move(origen, destino)
    return True


def _archivo_existe(ruta):
    interp = obtener_interprete_activo()
    if interp is not None:
        return os.path.exists(ruta)
    return os.path.exists(ruta)


def _es_carpeta(ruta):
    interp = obtener_interprete_activo()
    if interp is not None:
        return os.path.isdir(ruta)
    return os.path.isdir(ruta)


def _tamaño_archivo(ruta):
    interp = obtener_interprete_activo()
    if interp is not None:
        try:
            return os.path.getsize(ruta)
        except OSError as e:
            raise ErrorEjecucion("No se pudo obtener tamanio: {}".format(e))
    return os.path.getsize(ruta)


def _ruta_actual():
    interp = obtener_interprete_activo()
    if interp is not None:
        return os.getcwd()
    return os.getcwd()


def _cambiar_carpeta(ruta):
    interp = obtener_interprete_activo()
    if interp is not None:
        try:
            os.chdir(ruta)
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo cambiar: {}".format(e))
    os.chdir(ruta)
    return True


def _ruta_ejecutable():
    interp = obtener_interprete_activo()
    if interp is not None:
        return os.path.dirname(os.path.abspath(sys.executable)) if getattr(sys, "frozen", False) else os.getcwd()
    return os.path.dirname(os.path.abspath(sys.executable)) if getattr(sys, "frozen", False) else os.getcwd()


def _plataforma():
    return platform.system()


def _fecha_hora():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _fecha_actual():
    return datetime.date.today().isoformat()


def _esperar(segundos):
    time.sleep(float(segundos))


def _aleatorio(a=0.0, b=1.0):
    interp = obtener_interprete_activo()
    if interp is not None and hasattr(interp, "randfloat"):
        return interp.randfloat(float(a), float(b))
    return random.uniform(float(a), float(b))


def _entero_aleatorio(a, b):
    interp = obtener_interprete_activo()
    if interp is not None and hasattr(interp, "randint"):
        return interp.randint(int(a), int(b))
    return random.randint(int(a), int(b))


def _conectar_serie(puerto="/dev/ttyUSB0", velocidad=9600):
    interp = obtener_interprete_activo()
    if interp is not None and serial is not None:
        return serial.Serial(puerto, velocidad)
    if serial is None:
        raise ErrorEjecucion("No hay soporte de serial en este sistema")
    raise ErrorEjecucion("No se pudo conectar a la serie")


def _enviar_serie(ser, datos):
    interp = obtener_interprete_activo()
    if interp is not None and isinstance(ser, serial.Serial):
        ser.write(bytearray(datos))
        return None
    raise ErrorEjecucion("Objeto de serie invalido")


def _leer_serie(ser, longitud=1):
    interp = obtener_interprete_activo()
    if interp is not None and isinstance(ser, serial.Serial):
        return list(ser.read(longitud))
    if serial is None:
        raise ErrorEjecucion("No hay soporte de serial")
    raise ErrorEjecucion("Objeto de serie invalido")


def _aparato_grabacion(tipo="mic"):
    interp = obtener_interprete_activo()
    if interp is not None:
        engine = pyttsx3.init()
        engine.setProperty("rate", 120)
        engine.setProperty("volume", 1.0)
        return engine
    if pyttsx3 is None:
        raise ErrorEjecucion("No se encontro la libreria de sintesis de voz")
    raise ErrorEjecucion("No se pudo iniciar el apparato")


def _apagar(encender=True):
    interp = obtener_interprete_activo()
    if interp is not None:
        if _si_win32():
            try:
                import ctypes
                if ctypes.windll.ws2_32.WSASocketA(0, 0, 0, None, 0, 0) >= 0:
                    pass
            except Exception:
                pass
        return None
    if encender:
        print("Sistema encendido.")
    else:
        print("Apagando...")
    return None


def _reiniciar(segundos=2):
    interp = obtener_interprete_activo()
    if interp is not None:
        print("Reiniciando en {} segundos...".format(segundos))
        time.sleep(segundos)
        if _si_win32():
            try:
                os.system("shutdown /r /t 0")
            except Exception:
                pass
        return None
    time.sleep(segundos)
    if _si_win32():
        try:
            os.system("shutdown /r /t 0")
        except Exception:
            pass
    return None


def obtener_interprete_activo():
    """Devuelve el interprete del hilo que lo uso, o None."""
    try:
        from interprete.interprete import _interprete_actual
        return _interprete_actual()
    except Exception:
        return None


def _instalar_modulos_sist(g):
    """Instala los metodos del modulo sist en el entorno global g."""
    g.definir("imprimir", FuncionNativa("imprimir", _imprimir))
    g.definir("escribir", FuncionNativa("escribir", _escribir))
    g.definir("leer", FuncionNativa("leer", _tomar_entrada))
    g.definir("listar_archivos", FuncionNativa("listar_archivos", _listar_archivos))
    g.definir("crear_carpeta", FuncionNativa("crear_carpeta", _crear_carpeta))
    g.definir("eliminar_ruta", FuncionNativa("eliminar_ruta", _eliminar_ruta))
    g.definir("copiar_archivo", FuncionNativa("copiar_archivo", _copiar_archivo))
    g.definir("mover_archivo", FuncionNativa("mover_archivo", _mover_archivo))
    g.definir("archivo_existe", FuncionNativa("archivo_existe", _archivo_existe))
    g.definir("es_carpeta", FuncionNativa("es_carpeta", _es_carpeta))
    g.definir("tamaño_archivo", FuncionNativa("tamaño_archivo", _tamaño_archivo))
    g.definir("ruta_actual", FuncionNativa("ruta_actual", _ruta_actual))
    g.definir("cambiar_carpeta", FuncionNativa("cambiar_carpeta", _cambiar_carpeta))
    g.definir("ruta_ejecutable", FuncionNativa("ruta_ejecutable", _ruta_ejecutable))
    g.definir("plataforma", FuncionNativa("plataforma", _plataforma))
    g.definir("fecha_hora", FuncionNativa("fecha_hora", _fecha_hora))
    g.definir("fecha_actual", FuncionNativa("fecha_actual", _fecha_actual))
    g.definir("esperar", FuncionNativa("esperar", _esperar))
    g.definir("aleatorio", FuncionNativa("aleatorio", _aleatorio))
    g.definir("entero_aleatorio", FuncionNativa("entero_aleatorio", _entero_aleatorio))
    g.definir("apagar", FuncionNativa("apagar", _apagar))
    g.definir("reiniciar", FuncionNativa("reiniciar", _reiniciar))
    g.definir("saludar", FuncionNativa("saludar", _saludar))
    # builtins já instalados pelo interprete principal

def obtener_interprete_activo():
    """Retorna o interprete do thread atual, se disponivel."""
    try:
        from interprete.interprete import _interprete_atual
        return _interprete_atual()
    except Exception:
        return None
