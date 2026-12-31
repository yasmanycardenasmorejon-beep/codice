# -*- coding: utf-8 -*-
"""Entorno de variables (ambito) del lenguaje Codice."""

from interprete.errores import ErrorNombre


class Entorno:
    __slots__ = ("valores", "padre", "definir_si_falta")

    def __init__(self, padre=None):
        self.valores = {}
        self.padre = padre
        # En el nivel superior de un modulo, asignar un nombre nuevo lo
        # define en el modulo en vez de buscarlo en los padres.
        self.definir_si_falta = False

    def definir(self, nombre, valor):
        self.valores[nombre] = valor

    def existe(self, nombre):
        env = self
        while env is not None:
            if nombre in env.valores:
                return True
            env = env.padre
        return False

    def obtener(self, nombre, linea=None, columna=None):
        env = self
        while env is not None:
            valores = env.valores
            if nombre in valores:
                return valores[nombre]
            env = env.padre
        error = ErrorNombre(nombre, linea, columna)
        error.linea = linea
        error.columna = columna
        raise error

    def asignar(self, nombre, valor, linea=None, columna=None):
        env = self
        while env is not None:
            if nombre in env.valores:
                env.valores[nombre] = valor
                return
            env = env.padre
        # Asignar declara el nombre en el ambito actual si aun no existe
        # (el lenguaje es dinamico: x = 1 declara x, tambien dentro de
        # bucles, condicionales y funcion try).
        self.valores[nombre] = valor
