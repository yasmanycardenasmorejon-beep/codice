# -*- coding: utf-8 -*-
"""Manejo de errores del lenguaje Códice y registro de fallos."""

import os


class ErrorCodice(Exception):
    """Error base del lenguaje Códice."""

    def __init__(self, tipo, mensaje, linea=None, columna=None):
        super().__init__(mensaje)
        self.tipo = tipo
        self.mensaje = mensaje
        self.linea = linea
        self.columna = columna
        self.sugerencia = None

    def texto(self):
        ubicacion = ""
        if self.linea is not None:
            ubicacion = " (linea {}".format(self.linea)
            if self.columna is not None:
                ubicacion += ", columna {}".format(self.columna)
            ubicacion += ")"
        return "{}: {}{}".format(self.tipo, self.mensaje, ubicacion)


class ErrorLexico(ErrorCodice):
    def __init__(self, mensaje, linea, columna):
        super().__init__("Error de sintaxis", mensaje, linea, columna)


class ErrorSintactico(ErrorCodice):
    def __init__(self, mensaje, linea=None, columna=None):
        super().__init__("Error de sintaxis", mensaje, linea, columna)


class ErrorEjecucion(ErrorCodice):
    def __init__(self, mensaje, linea=None, columna=None):
        super().__init__("Error en tiempo de ejecucion", mensaje, linea, columna)


class ErrorNoEncontrado(ErrorCodice):
    def __init__(self, nombre, linea=None, columna=None):
        super().__init__(
            "Error en tiempo de ejecucion",
            "No existe nada llamado '{}'".format(nombre),
            linea, columna,
        )


class ErrorTipo(ErrorCodice):
    def __init__(self, mensaje, linea=None, columna=None):
        super().__init__("Error de tipo", mensaje, linea, columna)


class ErrorNombre(ErrorCodice):
    def __init__(self, nombre, linea=None, columna=None):
        super().__init__(
            "Error en tiempo de ejecucion",
            "No existe nada llamado '{}'".format(nombre),
            linea, columna,
        )


class ErrorArchivo(ErrorCodice):
    def __init__(self, ruta):
        super().__init__(
            "Error de archivo",
            "No se encontro el archivo '{}'".format(ruta),
        )


# ------------------------------------------------------------------
# Registro de fallos y reporte extenso en consola
# ------------------------------------------------------------------
REGISTRO = []

SUGERENCIAS = (
    ("no existe nada llamado", "Revisa el nombre: puede estar mal escrito o no declararse con 'variable'."),
    ("no se declaro", "Declara la variable con 'variable nombre = valor' antes de usarla."),
    ("no pertenece al lenguaje", "Ese caracter no existe en Códice: usa letras, numeros, _ o los signos permitidos."),
    ("se esperaba", "Revisa la sintaxis de esa linea: suele faltar una coma, un parentesis o una palabra 'fin'."),
    ("se encontro algo inesperado", "Revisa la linea y las anteriores; probablemente falta un 'fin' o un signo de cierre."),
    ("falta", "Puede faltar una palabra 'fin', una coma, un parentesis o una llave."),
    ("division entre cero", "Revisa el denominador antes de dividir."),
    ("indice", "Revisa que el indice este dentro del rango de la lista."),
    ("clave", "Esa clave no existe en el diccionario; comprueba con 'si clave en diccionario'."),
    ("no se pudo", "Revisa el mensaje: puede tratarse de un archivo, una ruta o la conexion."),
    ("argumentos", "Revisa el numero y el orden de los argumentos de la llamada."),
    ("atributo", "Ese objeto no tiene ese atributo o metodo; revisa el nombre."),
    ("modulo", "Revisa que el modulo exista en la carpeta 'librerias' y que el nombre este bien escrito."),
)


def sugerencia_para(error):
    """Devuelve una sugerencia segun el tipo y el mensaje del error."""
    mensaje = str(getattr(error, "mensaje", "")).lower()
    for clave, consejo in SUGERENCIAS:
        if clave in mensaje:
            return consejo
    if isinstance(error, ErrorTipo):
        return "Revisa los tipos: numero, texto, lista, diccionario o logico."
    if isinstance(error, (ErrorSintactico, ErrorLexico)):
        return "Revisa la linea indicada y las anteriores; probablemente falte un 'fin' o un signo."
    if isinstance(error, ErrorArchivo):
        return "Comprueba que el archivo existe y que la ruta esta bien escrita."
    return "Lee el mensaje con atencion y revisa la linea indicada."


def formatear_error(error, lineas=None):
    """Construye un reporte extenso del fallo para la consola."""
    tipo = getattr(error, "tipo", "Error")
    mensaje = getattr(error, "mensaje", str(error))
    linea = getattr(error, "linea", None)
    columna = getattr(error, "columna", None)
    sugerencia = getattr(error, "sugerencia", None) or sugerencia_para(error)
    separador = "=" * 60
    partes = [separador, "FALLO  ·  {}".format(tipo)]
    if linea is not None:
        ubicacion = "Ubicacion: linea {}".format(linea)
        if columna is not None:
            ubicacion += ", columna {}".format(columna)
        partes.append(ubicacion)
    if lineas and linea is not None and 1 <= linea <= len(lineas):
        codigo = lineas[linea - 1]
        partes.append("Codigo:")
        partes.append("    " + codigo)
        if columna is not None:
            partes.append("    " + " " * max(0, columna - 1) + "^")
    partes.append("Mensaje:    {}".format(mensaje))
    partes.append("Sugerencia: {}".format(sugerencia))
    partes.append(separador)
    return "\n".join(partes)


def registrar_fallo(error, lineas=None):
    REGISTRO.append(formatear_error(error, lineas))


def vaciar_registro():
    REGISTRO[:] = []


def guardar_registro(ruta="errores.log"):
    """Guarda todos los fallos en un archivo de texto."""
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("Registro de fallos de Codice\n")
        f.write("Generado: {}\n\n".format(obtener_marca()))
        if not REGISTRO:
            f.write("Sin fallos.\n")
        for numero, fallo in enumerate(REGISTRO, 1):
            f.write("Fallo {}\n{}\n\n".format(numero, fallo))
    return ruta


def obtener_marca():
    try:
        import datetime
        return datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    except Exception:
        return ""


# ---- Senales internas del interprete (no son errores del lenguaje) ----

class SenalRetorno(Exception):
    def __init__(self, valor):
        super().__init__()
        self.valor = valor


class SenalRomper(Exception):
    pass


class SenalContinuar(Exception):
    pass


class LanzarCodice(Exception):
    """Excepcion lanzada por el usuario con 'lanzar(...)' o por 'error(...)'."""

    def __init__(self, valor):
        super().__init__()
        self.valor = valor
        self.linea = None
        self.columna = None
