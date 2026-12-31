# -*- coding: utf-8 -*-
"""Objetos de valor del lenguaje Codice: funciones, clases, instancias y modulos."""

import copy


class FuncionCodice:
    """Funcion definida por el usuario con su cierre (closure)."""

    def __init__(self, declaracion, entorno, es_metodo=False):
        self.declaracion = declaracion
        self.entorno = entorno
        self.es_metodo = es_metodo
        self.nombre = declaracion.nombre or "<funcion>"

    def __repr__(self):
        return "<funcion {}>".format(self.nombre)


class FuncionNativa:
    """Funcion escrita en Python y disponible para el lenguaje."""

    def __init__(self, nombre, funcion):
        self.nombre = nombre
        self.funcion = funcion

    def __repr__(self):
        return "<funcion integrada {}>".format(self.nombre)


class MetodoLigado:
    """Metodo de lista, texto o diccionario ligado a un objeto concreto."""

    def __init__(self, nombre, funcion, objeto):
        self.nombre = nombre
        self.funcion = funcion
        self.objeto = objeto

    def __repr__(self):
        return "<metodo {}>".format(self.nombre)


class ClaseCodice:
    def __init__(self, declaracion, entorno, base=None):
        self.declaracion = declaracion
        self.nombre = declaracion.nombre
        self.entorno = entorno
        self.base = base
        self.metodos = {}
        self.atributos_clase = {}
        for nodo in declaracion.metodos:
            if type(nodo).__name__ == "DeclaracionVariable":
                self.atributos_clase[nodo.nombre] = nodo.valor
            elif getattr(nodo, "nombre", None):
                self.metodos[nodo.nombre] = FuncionCodice(nodo, entorno, es_metodo=True)

    def buscar_metodo(self, nombre):
        if nombre in self.metodos:
            return self.metodos[nombre]
        if self.base is not None:
            return self.base.buscar_metodo(nombre)
        return None


class InstanciaCodice:
    def __init__(self, clase):
        self.clase = clase
        self.atributos = {}
        # Recorrer de la base a la subclase: la subclase tiene prioridad.
        cadena = []
        actual = clase
        while actual is not None:
            cadena.append(actual)
            actual = actual.base
        for actual in reversed(cadena):
            for nombre, valor in actual.atributos_clase.items():
                # Los mutables se copian para que cada instancia tenga su estado
                if isinstance(valor, (list, dict)):
                    valor = copy.deepcopy(valor)
                self.atributos[nombre] = valor

    def __repr__(self):
        return "<{}>".format(self.clase.nombre)


class ModuloCodice:
    def __init__(self, nombre, entorno_o_valores):
        self.nombre = nombre
        if isinstance(entorno_o_valores, dict):
            # Compatibilidad: vista fija basada en dict
            self._entorno = None
            self._valores = entorno_o_valores
        else:
            # Vista viva: las funciones del modulo y el acceso a atributos
            # comparten el mismo entorno (estado coherente)
            self._entorno = entorno_o_valores
            self._valores = None

    @property
    def valores(self):
        if self._entorno is not None:
            return self._entorno.valores
        return self._valores
    
    def __getattr__(self, name):
        # If attribute not found, check the values
        if name == 'valores':
            return super().__getattribute__('valores')
        try:
            return self.valores[name]
        except (AttributeError, KeyError):
            raise AttributeError(f"Modulo '{self.nombre}' no tiene '{name}'")

    def __repr__(self):
        return "<modulo {}>".format(self.nombre)
