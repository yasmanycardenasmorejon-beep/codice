# -*- coding: utf-8 -*-
"""Lenguaje Codice: un lenguaje de programacion completamente en espanol."""

from interprete.nucleo import VERSION, NOMBRE, ejecutar_codigo, ejecutar_archivo, ejecutar_repl
from interprete.interprete import Interprete, texto, representar, tipo_nombre, es_verdadero
from interprete import errores  # noqa: F401  (módulo de errores)
from interprete.errores import ErrorCodice  # noqa: F401

__all__ = [
    "VERSION", "NOMBRE", "Interprete", "ejecutar_codigo", "ejecutar_archivo",
    "ejecutar_repl", "texto", "representar", "tipo_nombre", "es_verdadero",
    "ErrorCodice",
]
