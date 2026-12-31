# -*- coding: utf-8 -*-
"""Graficas para Codice.

API de las pruebas:
  - grafica(titulo): crea una grafica
  - g.titulo([texto]), g.tipo(), g.tipo_trazado(tipo), g.etiqueta_x(texto),
    g.etiqueta_y(texto), g.serie(nombre, valores), g.datos()
  - guardar_grafica(ruta): guarda la ultima grafica
"""
import os
import struct
import zlib

from interprete.errores import ErrorEjecucion
from interprete.valores import FuncionNativa

_ULTIMA_GRAFICA = None


def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))


def _png_simple(titulo, series, tipo="barras"):
    """PNG RGB minimo (320x240) con barras o un punto de control."""
    w, h = 320, 240
    pix = bytearray([255]) * (w * h * 3)
    # fondo blanco; se dibujan barras con la primera serie
    nombres = list(series.keys()) if series else []
    valores = list(series.values())[0] if series else []
    if not valores:
        valores = [0]
    maxv = max([abs(float(v)) for v in valores] + [1])
    ancho_barra = max(2, (w - 40) // max(1, len(valores)) - 4)
    for i, v in enumerate(valores):
        x = 20 + i * ((w - 40) // max(1, len(valores)))
        alto = int((float(v) / maxv) * (h - 80)) if maxv else 0
        y = h - 40 - alto
        for xx in range(x, min(x + ancho_barra, w - 10)):
            for yy in range(max(20, y), h - 40):
                off = (yy * w + xx) * 3
                pix[off:off + 3] = bytes([30, 90, 200])
    # filas: un byte de filtro (0) + RGB
    raw = bytearray()
    for yy in range(h):
        raw.append(0)
        start = yy * w * 3
        raw.extend(pix[start:start + w * 3])
    return (b"\x89PNG\r\n\x1a\n" +
            _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            _chunk(b"IEND", b""))


class _TextGrafica:
    def __init__(self, titulo="Grafica"):
        self._titulo = titulo
        self._tipo = "barras"
        self._etiqueta_x = ""
        self._etiqueta_y = ""
        self._serias = {}
        self._datos = []

    def titulo(self, valor=None):
        if valor is None:
            return self._titulo
        self._titulo = valor
        return None

    def tipo(self, valor=None):
        if valor is None:
            return self._tipo
        self._tipo = valor
        return None

    def tipo_trazado(self, tipo="barras"):
        self._tipo = tipo
        return None

    def etiqueta_x(self, etiqueta):
        self._etiqueta_x = etiqueta
        return None

    def etiqueta_y(self, etiqueta):
        self._etiqueta_y = etiqueta
        return None

    def serie(self, nombre, valores):
        self._serias[nombre] = list(valores)
        self._datos.extend(valores)
        return None

    def agregar(self, serie, valores, etiquetas=None):
        self.serie(serie, valores)
        return None

    def datos(self):
        return list(self._datos)

    def guardar(self, ruta):
        global _ULTIMA_GRAFICA
        _ULTIMA_GRAFICA = self
        with open(ruta, "wb") as f:
            f.write(_png_simple(self._titulo, self._serias, self._tipo))
        return True

    def mostrar(self):
        print("--- " + self._titulo + " ---")
        print("Tipo:", self._tipo)
        print("Datos:", self._datos)
        print("Series:", self._serias)
        return None


def _crear_grafica(titulo="Grafica"):
    global _ULTIMA_GRAFICA
    _ULTIMA_GRAFICA = _TextGrafica(titulo)
    return _ULTIMA_GRAFICA


def _guardar_grafica(ruta):
    grafica = _ULTIMA_GRAFICA
    if grafica is None:
        grafica = _crear_grafica("Grafica")
    return grafica.guardar(ruta)


def _ver_grafica(ruta=None):
    if ruta and os.path.exists(ruta):
        return True
    return False


def _instalar_modulos(g):
    g.definir("grafica", FuncionNativa("grafica", _crear_grafica))
    g.definir("graficar", FuncionNativa("graficar", _ver_grafica))
    g.definir("guardar_grafica", FuncionNativa("guardar_grafica", _guardar_grafica))
