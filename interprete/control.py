# -*- coding: utf-8 -*-
"""Controles de interfaz para o Codice.

Proporciona:
  - formulario(titulo, ancho, alto): crea unha pantalla de formulario
  - botón(x, y, texto, accion): crea un botón
  - etiqueta(x, y, texto): crea unha etiqueta
  - campo_texto(x, y, ancho, altura): crea un campo de texto
  - lista_sel(x, y, ancho, altura, opciones): crea unha lista selectiva
  - combo(x, y, ancho, opciones): crea unha combinada
  - casilla(x, y, texto): crea unha casilla de checked
  - escala(x, y, min, max): crea unha barra de escala
  - presentar(pantalla): amosa a pantalla
  - cerrar(pantalla): ciarte a pantalla
"""

import os
import json
import tempfile

try:
    from PySide6 import QtWidgets, QtCore
    _HAS_PYSIDE6 = True
except Exception:
    _HAS_PYSIDE6 = False

from interprete.errores import ErrorEjecucion
from interprete.valores import FuncionNativa


def _obtener_interprete_atual():
    try:
        from interprete.interprete import _interprete_atual
        return _interprete_atual()
    except Exception:
        return None


class _ControlBase:
    """Clase base para todos os controles."""
    pass


class _Label(_ControlBase):
    def __init__(self, x, y, texto="Texto"):
        self.x = x
        self.y = y
        self.texto = texto
        self.visible = True


class _Button(_ControlBase):
    def __init__(self, x, y, texto="Botón", accion=None):
        self.x = x
        self.y = y
        self.texto = texto
        self.accion = accion
        self.visible = True


class _TextInput(_ControlBase):
    def __init__(self, x, y, ancho=200, altura=25):
        self.x = x
        self.y = y
        self.ancho = ancho
        self.altura = altura
        self.valor = ""


class _Combo(_ControlBase):
    def __init__(self, x, y, ancho=200, opciones=None):
        self.x = x
        self.y = y
        self.ancho = ancho
        self.opciones = opciones or []
        self.valor = None


class _ListBox(_ControlBase):
    def __init__(self, x, y, ancho=200, altura=100, opciones=None):
        self.x = x
        self.y = y
        self.ancho = ancho
        self.altura = altura
        self.opciones = opciones or []
        self.valor = None


class _CheckBox(_ControlBase):
    def __init__(self, x, y, texto="Opción"):
        self.x = x
        self.y = y
        self.texto = texto
        self.valor = True


class _Scale(_ControlBase):
    def __init__(self, x, y, min_val=0, max_val=100):
        self.x = x
        self.y = y
        self.min = min_val
        self.max = max_val
        self.valor = min_val


class _Panel(_ControlBase):
    def __init__(self, titulo="Panel", ancho=500, alto=400):
        self.titulo = titulo
        self.ancho = ancho
        self.alto = alto
        self.controles = []
        self.x = 0
        self.y = 0


class Formulario:
    """Formulario de interfaz con controles."""

    def __init__(self, titulo="Formulario", ancho=600, alto=400):
        self.titulo = titulo
        self.ancho = ancho
        self.alto = alto
        self.controles = []
        self.botones = []
        self.etiquetas = []
        self.campos = []
        self.listas = []
        self.comprobados = []
        self.escalas = []
        self._existe = True
        self._on_close = None

    def etiqueta(self, x, y, texto):
        """Engade unha etiqueta."""
        self.etiquetas.append({'x': x, 'y': y, 'texto': texto})
        return self

    def boton(self, x, y, texto, accion=None):
        """Engade un botón."""
        boton = _Button(x, y, texto, accion)
        self.botones.append(boton)
        self.controles.append(boton)
        return boton

    def campo_texto(self, x, y, ancho=200, altura=25):
        """Engade un campo de texto."""
        campo = _TextInput(x, y, ancho, altura)
        self.campos.append(campo)
        self.controles.append(campo)
        return campo

    def lista(self, x, y, ancho=200, altura=100, opciones=None):
        """Engade unha lista selectiva."""
        lista = _ListBox(x, y, ancho, altura, opciones)
        self.listas.append(lista)
        self.controles.append(lista)
        return lista

    def combo(self, x, y, ancho=200, opciones=None):
        """Engade unha combinada."""
        combo = _Combo(x, y, ancho, opciones)
        self.comprobados.append(combo)
        self.controles.append(combo)
        return combo

    def casilla(self, x, y, texto="Opción"):
        """Engade unha casilla de checked."""
        chk = _CheckBox(x, y, texto)
        self.comprobados.append(chk)
        self.controles.append(chk)
        return chk

    def escala(self, x, y, min_val=0, max_val=100):
        """Engade unha barra de escala."""
        scale = _Scale(x, y, min_val, max_val)
        self.escalas.append(scale)
        self.controles.append(scale)
        return scale

    def presentar(self):
        """Amosa o formulario."""
        if not _HAS_PYSIDE6:
            raise ErrorEjecucion("PySide6 non está dispoñible. Instalar con: pip install PySide6")
        app = QtWidgets.QApplication.instance()
        if app is None:
            app = QtWidgets.QApplication([])
        ventana = QtWidgets.QWidget()
        ventana.setWindowTitle(self.titulo)
        ventana.resize(self.ancho, self.alto)
        layout = QtWidgets.QVBoxLayout(ventana)
        for etq in self.etiquetas:
            lbl = QtWidgets.QLabel(etq['texto'])
            layout.addWidget(lbl)
        for boton in self.botones:
            boton_widget = QtWidgets.QPushButton(boton.texto)
            if boton.accion:
                boton_widget.clicked.connect(boton.accion)
            layout.addWidget(boton_widget)
        for campo in self.campos:
            txt = QtWidgets.QLineEdit()
            txt.setGeometry(campo.x, campo.y, campo.ancho, campo.altura)
            layout.addWidget(txt)
        ventana.show()
        self._existe = True
        return ventana

    def emitir(self, dentro):
        """Emite un evento do formulario."""
        interp = _obtener_interprete_atual()
        if interp is not None:
            interp.ejecutar(dentro, interp.entorno_global)
        return None

    def colgar(self):
        """Lambori a ventá."""
        interp = _obtener_interprete_atual()
        if interp is not None:
            interp.ejecutar('self.colgar()', interp.entorno_global)
        return None

    def closeEvent(self, evento):
        self._existe = False
        return None

    def close(self):
        self._existe = False
        return None

    def destroy(self):
        self._existe = False
        return None

    def tamano(self):
        return {'ancho': self.ancho, 'alto': self.alto}

    def mostrar(self):
        self.presentar()
        return None



def _formulario(titulo="Formulario", ancho=600, alto=400):
    """Cria un novo formulario."""
    interp = _obtener_interprete_atual()
    if interp is not None:
        return Formulario(titulo, ancho, alto)
    return Formulario(titulo, ancho, alto)


def _presentar(pantalla):
    """Amosa un formulario."""
    if not isinstance(pantalla, Formulario):
        raise ErrorEjecucion("O primeiro argumento debe ser un formulario")
    return pantalla.presentar()


def _cerrar(pantalla):
    """Cierra un formulario."""
    if not isinstance(pantalla, Formulario):
        raise ErrorEjecucion("O primeiro argumento debe ser un formulario")
    pantalla.close()
    return True


def _instalar_modulos(g):
    g.definir("formulario", FuncionNativa("formulario", _formulario))
    g.definir("presentar", FuncionNativa("presentar", _presentar))
    g.definir("cerrar", FuncionNativa("cerrar", _cerrar))
