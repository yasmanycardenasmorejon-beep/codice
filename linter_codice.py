# -*- coding: utf-8 -*-
"""Chequeo basico de sintaxis y nombres para resaltar errores en el IDE."""


def analizar_codigo(codigo, integradas=(), claves=()):
    """Devuelve (errores, nombres_usuario).

    Cada error es (linea, columna_0, longitud, mensaje, tipo).
    Los nombres definidos en el archivo se devuelven para el autocompletado.
    """
    from interprete.parser import Nodo, parsear
    from interprete.errores import ErrorCodice

    errores = []
    definidos = set(integradas) | set(claves)
    usuarios = {}

    def add(nombre, tipo="variable"):
        if not nombre:
            return
        definidos.add(nombre)
        anterior = usuarios.get(nombre)
        if anterior != "funcion" and anterior != "clase":
            usuarios[nombre] = tipo

    try:
        sentencias = parsear(codigo)
    except ErrorCodice as e:
        linea = getattr(e, "linea", None) or 1
        columna = getattr(e, "columna", None) or 1
        errores.append((linea, max(0, columna - 1), 1, e.texto(), "sintaxis"))
        return errores, usuarios

    def procesar(n):
        tipo = type(n).__name__
        if tipo == "DeclaracionVariable":
            add(n.nombre, "variable")
        elif tipo == "Asignacion":
            add(n.nombre, "variable")
        elif tipo == "Funcion":
            add(n.nombre, "funcion")
            for parametro, _por_defecto in n.parametros:
                add(parametro, "variable")
        elif tipo == "Clase":
            add(n.nombre, "clase")
        elif tipo == "ParaCada":
            add(n.variable, "variable")
        elif tipo == "ParaRango":
            add(n.variable, "variable")
        elif tipo == "Importar":
            if n.alias:
                add(n.alias, "variable")
            else:
                import os
                add(os.path.basename(str(n.ruta)), "variable")
        elif tipo == "Intentar":
            if n.nombre_error:
                add(n.nombre_error, "variable")

    def recorrer(valor, chequear=False):
        if isinstance(valor, Nodo):
            if chequear:
                tipo = type(valor).__name__
                if tipo == "Identificador":
                    if valor.nombre not in definidos:
                        errores.append((valor.linea, max(0, valor.columna - 1),
                                        len(valor.nombre),
                                        "No existe '{}'".format(valor.nombre),
                                        "undefined"))
                elif tipo == "Instanciar":
                    if valor.nombre not in definidos:
                        errores.append((valor.linea, max(0, valor.columna - 1),
                                        len(valor.nombre),
                                        "La clase '{}' no existe".format(valor.nombre),
                                        "undefined"))
            else:
                procesar(valor)
            for atributo in vars(valor).values():
                recorrer(atributo, chequear)
        elif isinstance(valor, (list, tuple)):
            for elemento in valor:
                recorrer(elemento, chequear)
        elif isinstance(valor, dict):
            for elemento in valor.values():
                recorrer(elemento, chequear)

    recorrer(sentencias, False)
    recorrer(sentencias, True)
    return errores, usuarios
