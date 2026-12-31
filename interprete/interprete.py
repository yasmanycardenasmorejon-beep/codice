# -*- coding: utf-8 -*-
"""Evaluador del lenguaje Codice.

Recorre el arbol de sintaxis y ejecuta los programas, con todas las
funciones integradas (biblioteca base) en espanol.
"""

import datetime
import inspect
import json
import math
import copy
import os
import random
import re
import shutil
import subprocess
import sys
import time
import zipfile

from interprete.entorno import Entorno
from interprete.errores import (
    ErrorCodice, ErrorEjecucion, ErrorTipo, ErrorArchivo,
    LanzarCodice, SenalContinuar, SenalRetorno, SenalRomper,
)

# Global variable to track the currently active interpreter
_interprete_actual = None


def _interprete_atual():
    """Devuelve el interprete actualmente activo, o None si no hay ninguno."""
    return _interprete_actual
from interprete.valores import (
    ClaseCodice, FuncionCodice, FuncionNativa, InstanciaCodice,
    MetodoLigado, ModuloCodice,
)
from interprete.parser import Atributo


# ------------------------------------------------------------------
# Utilidades de valores
# ------------------------------------------------------------------

# Cache de firmas de funciones nativas (evita inspect.signature por llamada)
_FIRMAS_CACHE = {}


class _FuncionPerezosa:
    """Funcion nativa cuyo modulo solo se importa en la primera llamada.

    Mantiene el arranque ligero: tkinter, PySide6 y reportlab no se cargan
    si el programa no usa GUI ni PDF.
    """
    __slots__ = ("modulo", "nombre", "interp", "_fn")

    def __init__(self, modulo, nombre, interp=None):
        self.modulo = modulo
        self.nombre = nombre
        self.interp = interp
        self._fn = None

    def resolver(self):
        if self._fn is None:
            import importlib
            from functools import partial
            mod = importlib.import_module("." + self.modulo, __package__)
            fn = getattr(mod, self.nombre)
            if self.interp is not None:
                fn = partial(fn, self.interp)
            self._fn = fn
        return self._fn


def _sql_conectar(ruta):
    from interprete.sql import ConexionSQL
    return ConexionSQL(texto(ruta))


def _crear_reporte(ruta, titulo="", pagina="carta"):
    from interprete.pdf import ReportePDF
    return ReportePDF(texto(ruta), texto(titulo), texto(pagina))


# ---- reportes de datos (funciones nativas: reporte_datos, reporte_lista) ----

def _reporte_datos(titulo, filas=None, ruta=None):
    """Genera un reporte PDF (tabla) a partir de los datos en filas.
    filas: lista de filas; la primera fila se usa como encabezados.
    Devuelve la ruta del archivo PDF generado.
    """
    from interprete.pdf import ReportePDF
    if filas is None:
        filas = []
    if ruta is None:
        ruta = os.path.join(
            os.getcwd(),
            "reporte_datos_{}.pdf".format(
                datetime.datetime.now().strftime("%Y%m%d_%H%M%S")))
    try:
        reporte = ReportePDF(ruta, str(titulo))
    except Exception as e:
        raise ErrorEjecucion("No se pudo crear el reporte: {}".format(e))
    if filas:
        encabezados = filas[0]
        datos = filas[1:]
        reporte.titulo(str(titulo))
        reporte.linea()
        reporte.tabla([list(encabezados)] + [list(fila) for fila in datos])
        reporte.linea()
    try:
        reporte.guardar()
    except Exception as e:
        raise ErrorEjecucion(
            "No se pudo guardar el reporte en '{}': {}".format(ruta, e))
    return ruta


def _reporte_lista(titulo, elementos, ruta=None):
    """Genera un reporte PDF (lista de elementos / viñetas) a partir de los datos.
    Devuelve la ruta del archivo PDF generado.
    """
    from interprete.pdf import ReportePDF
    if elementos is None:
        elementos = []
    if ruta is None:
        ruta = os.path.join(
            os.getcwd(),
            "reporte_lista_{}.pdf".format(
                datetime.datetime.now().strftime("%Y%m%d_%H%M%S")))
    try:
        reporte = ReportePDF(ruta, str(titulo))
    except Exception as e:
        raise ErrorEjecucion("No se pudo crear el reporte: {}".format(e))
    if elementos:
        reporte.titulo(str(titulo))
        reporte.linea()
        for elemento in elementos:
            reporte.parrafo("- " + representar(elemento))
    try:
        reporte.guardar()
    except Exception as e:
        raise ErrorEjecucion(
            "No se pudo guardar el reporte en '{}': {}".format(ruta, e))
    return ruta


# Operadores logicos (se comprueban antes de evaluar ambos operandos)
_OPS_LOGICOS = frozenset(("y", "tambien", "tampoco", "entonces", "o"))

# Patron de separador de miles: 1,234 / 1,234,567.89
_MILES_RE = re.compile(r"[+-]?\d{1,3}(,\d{3})+(\.\d+)?$")


def _convertir_numero(s):
    """Convierte texto a numero respetando la coma decimal espanola.

    '1,5' -> 1.5 (coma decimal); '1,234' -> 1234 (separador de miles).
    """
    s = s.strip()
    if "," in s and "." in s and s.rfind(",") > s.rfind("."):
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        if _MILES_RE.match(s):
            s = s.replace(",", "")
        else:
            s = s.replace(",", ".")
    f = float(s)
    return int(f) if f.is_integer() else f

def es_verdadero(valor):
    if valor is None or valor is False:
        return False
    if isinstance(valor, bool):
        return True
    if isinstance(valor, (int, float)):
        return valor != 0
    if isinstance(valor, (str, list, dict)):
        return len(valor) > 0
    return True


def _texto_numero(x):
    if isinstance(x, float):
        redondeado = round(x, 12)
        if redondeado.is_integer() and abs(redondeado) < 1e16:
            return "{}.0".format(int(redondeado))
        return repr(redondeado)
    return str(x)


def representar(valor):
    """Representacion de un valor tal como se muestra al imprimir."""
    if valor is None:
        return "nulo"
    if isinstance(valor, bool):
        return "verdadero" if valor else "falso"
    if isinstance(valor, (int, float)):
        return _texto_numero(valor)
    if isinstance(valor, str):
        return valor
    if isinstance(valor, list):
        return "[" + ", ".join(_repr_interno(v) for v in valor) + "]"
    if isinstance(valor, dict):
        return "{" + ", ".join(
            "{}: {}".format(_repr_interno(k), _repr_interno(v)) for k, v in valor.items()
        ) + "}"
    if isinstance(valor, InstanciaCodice):
        return "<{}>".format(valor.clase.nombre)
    if isinstance(valor, ClaseCodice):
        return "<clase {}>".format(valor.nombre)
    if isinstance(valor, FuncionCodice):
        return "<funcion {}>".format(valor.nombre)
    if isinstance(valor, FuncionNativa):
        return "<funcion integrada {}>".format(valor.nombre)
    if isinstance(valor, ModuloCodice):
        return "<modulo {}>".format(valor.nombre)
    if isinstance(valor, datetime.datetime):
        return valor.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(valor, datetime.date):
        return valor.strftime("%Y-%m-%d")
    if isinstance(valor, MetodoLigado):
        return "<metodo {}>".format(valor.nombre)
    return str(valor)


def _repr_interno(valor):
    if isinstance(valor, str):
        return '"' + valor.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return representar(valor)


def tipo_nombre(valor):
    if valor is None:
        return "nulo"
    if isinstance(valor, bool):
        return "logico"
    if isinstance(valor, (int, float)):
        return "numero"
    if isinstance(valor, str):
        return "texto"
    if isinstance(valor, list):
        return "lista"
    if isinstance(valor, dict):
        return "diccionario"
    if isinstance(valor, InstanciaCodice):
        return "instancia"
    if isinstance(valor, ClaseCodice):
        return "clase"
    if isinstance(valor, (FuncionCodice, FuncionNativa, MetodoLigado)):
        return "funcion"
    if isinstance(valor, ModuloCodice):
        return "modulo"
    if type(valor).__name__ in ("ConexionSQL", "ReportePDF", "VentanaCodice"):
        return "objeto"
    if isinstance(valor, datetime.datetime):
        return "fecha"
    if isinstance(valor, datetime.date):
        return "fecha"
    return "valor"


# ------------------------------------------------------------------
# Metodos de listas, textos y diccionarios
# ------------------------------------------------------------------

def _iterable(valor, nodo=None):
    if isinstance(valor, (list, str, dict)):
        return valor
    raise ErrorTipo("Se esperaba una lista, un texto o un diccionario", None, None)


METODOS_LISTA = {
    "agregar": lambda l, x: l.append(x),
    "insertar": lambda l, i, x: l.insert(int(i), x),
    "quitar": lambda l: l.pop() if l else None,
    "quitar_en": lambda l, i: l.pop(int(i)),
    "invertir": lambda l: l.reverse(),
    "ordenar": lambda l: l.sort(),
    "mezclar": lambda l: random.shuffle(l),
    "limpiar": lambda l: l.clear(),
    "longitud": lambda l: len(l),
    "copiar": lambda l: list(l),
    "indice": lambda l, x: l.index(x) if x in l else -1,
    "contiene": lambda l, x: x in l,
    "primero": lambda l: l[0] if l else None,
    "ultimo": lambda l: l[-1] if l else None,
    "rebanar": lambda l, a, b=None: l[int(a):int(b) if b is not None else None],
    "concatenar": lambda l, o: l + list(o),
    "unir": lambda l, sep="": sep.join(texto(x) for x in l),
    "sin_repetidos": lambda l: list(dict.fromkeys(l)),
    "mapear": None,
    "filtrar": None,
    "reducir": None,
    "ordenar_por": None,
    "cada_uno": None,
    "contar": None,
    "indice_de": lambda l, x: l.index(x) if x in l else -1,
    "vaciar": lambda l: l.clear(),
    "eliminar": lambda l, x: l.remove(x) if x in l else None,
    "tamanio": lambda l: len(l),
    "juntar": lambda l, sep="": sep.join(texto(x) for x in l),
    "quitar": lambda l, x=None: (l.pop() if not l else None) if x is None else (l.remove(x) if x in l else None),
}

METODOS_FUNCIONALES = {"mapear", "filtrar", "reducir", "ordenar_por", "cada_uno", "contar", "rebanar"}

METODOS_TEXTO = {
    "mayusculas": lambda s: s.upper(),
    "minusculas": lambda s: s.lower(),
    "titulo": lambda s: s.title(),
    "capitalizar": lambda s: s.capitalize(),
    "largo": lambda s: len(s),
    "longitud": lambda s: len(s),
    "subtexto": lambda s, a, b=None: s[int(a):int(b) if b is not None else None],
    "separar": lambda s, sep=None: s.split(sep) if sep is not None else s.split(),
    "reemplazar": lambda s, a, b: s.replace(a, b),
    "contiene": lambda s, x: x in s,
    "empieza_con": lambda s, x: s.startswith(x),
    "termina_con": lambda s, x: s.endswith(x),
    "indice": lambda s, x: s.find(x),
    "quitar_espacios": lambda s: s.strip(),
    "quitar_espacios_izquierda": lambda s: s.lstrip(),
    "quitar_espacios_derecha": lambda s: s.rstrip(),
    "repetir": lambda s, n: s * int(n),
    "invertir": lambda s: s[::-1],
    "es_numerico": lambda s: bool(re.fullmatch(r"-?\d+(\.\d+)?", s.strip())),
    "es_mayusculas": lambda s: s.isupper(),
    "es_minusculas": lambda s: s.islower(),
    "rellenar_izquierda": lambda s, n, relleno=" ": s.rjust(int(n), relleno[:1]),
    "rellenar_derecha": lambda s, n, relleno=" ": s.ljust(int(n), relleno[:1]),
    "centrar": lambda s, n, relleno=" ": s.center(int(n), relleno[:1]),
    "ocultar": lambda s, mascara="*": mascara * len(s),
    "formatear": lambda s, *args: s.format(*args),
    "limpiar": lambda s: s.strip(),
    "dividir": lambda s, sep=None: s.split(sep) if sep is not None else s.split(),
    "esta_vacia": lambda s: len(s) == 0,
    "indice_de": lambda s, x: s.find(x),
    "contiene_texto": lambda s, x: x in s,
}

METODOS_DICCIONARIO = {
    "claves": lambda d: list(d.keys()),
    "valores": lambda d: list(d.values()),
    "largo": lambda d: len(d),
    "longitud": lambda d: len(d),
    "tiene": lambda d, k: k in d,
    "combinar": lambda d, o: {**d, **dict(o)},
    "quitar": lambda d, k: d.pop(k, None),
    "limpiar": lambda d: d.clear(),
    "copiar": lambda d: dict(d),
    "fusionar": lambda d, o: {**dict(o), **d},
    "obtener": lambda d, k, defecto=None: d.get(k, defecto),
    "vaciar": lambda d: d.clear(),
    "poner": lambda d, k, v: d.__setitem__(k, v),
    "esta": lambda d, k: k in d,
    "llaves": lambda d: list(d.keys()),
}

METODOS_NUMERO = {
    "redondear": lambda n, decimales=0: round(n, int(decimales)),
    "absoluto": lambda n: abs(n),
    "entero": lambda n: int(n),
    "decimal": lambda n: float(n),
    "es_entero": lambda n: float(n).is_integer(),
    "es_positivo": lambda n: n > 0,
    "es_negativo": lambda n: n < 0,
}


class Interprete:
    def __init__(self, salida=None, entrada=None, ruta_script=None):
        self.entorno_global = Entorno()
        self.entorno_global.definir_si_falta = True
        self.salida_funcion = salida
        self.entrada_funcion = entrada
        self.ruta_script = ruta_script
        self.argumentos = []
        self.cache_modulos = {}
        self.cancelacion = False
        self.contador = 0
        self.ultimo_valor = None
        self._modulos_python = {}
        self._despacho = {}
        self._instalar_builtins()
        # Foto de las builtins para aislar los modulos del entorno del usuario
        self._entorno_builtins = Entorno()
        self._entorno_builtins.valores = dict(self.entorno_global.valores)
        # Register as the currently active interpreter
        global _interprete_actual
        _interprete_actual = self

    # ---- salida y entrada ----
    def escribir(self, texto_):
        if self.salida_funcion is not None:
            try:
                self.salida_funcion(texto_)
            except Exception:
                pass
        else:
            sys.stdout.write(texto_)
            sys.stdout.flush()

    def leer(self, mensaje=""):
        if self.entrada_funcion is not None:
            return self.entrada_funcion(mensaje)
        if mensaje:
            sys.stdout.write(mensaje)
            sys.stdout.flush()
        return input()

    # ---- base de archivos y librerias ----
    def carpeta_base(self):
        if getattr(sys, "frozen", False):
            if hasattr(sys, "_MEIPASS"):
                return sys._MEIPASS
            return os.path.dirname(os.path.abspath(sys.executable))
        if self.ruta_script:
            return os.path.dirname(os.path.abspath(self.ruta_script))
        return os.path.dirname(os.path.abspath(__file__))

    def carpetas_busqueda(self):
        base = self.carpeta_base()
        actual = os.path.dirname(os.path.abspath(__file__))
        candidatos = [
            os.path.join(base, "librerias"),
            os.path.join(os.path.dirname(actual), "librerias"),
            os.path.join(os.path.expanduser("~"), ".codice", "librerias"),
            os.path.join(os.path.expanduser("~"), "Codice", "librerias"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Codice", "librerias"),
        ]
        if getattr(sys, "frozen", False):
            candidatos.append(os.path.join(os.path.dirname(os.path.abspath(sys.executable)), "librerias"))
        return candidatos

    def carpeta_librerias(self):
        for c in self.carpetas_busqueda():
            if os.path.isdir(c):
                return c
        return self.carpetas_busqueda()[0]

    # ---- builtins ----
    def _instalar_builtins(self):
        g = self.entorno_global
        def nat(nombre, fn):
            g.definir(nombre, FuncionNativa(nombre, fn))

        nat("imprimir", self._b_imprimir)
        nat("escribir", self._b_escribir)
        nat("leer", self._b_leer)
        nat("tipo", self._b_tipo)
        nat("texto", self._b_texto)
        nat("numero", self._b_numero)
        nat("entero", self._b_entero)
        nat("decimal", self._b_decimal)
        nat("logico", self._b_logico)
        nat("longitud", self._b_longitud)
        nat("rango", self._b_rango)
        nat("lista", self._b_lista)
        nat("diccionario", self._b_diccionario)
        nat("absoluto", self._b_absoluto)
        nat("redondear", self._b_redondear)
        nat("maximo", self._b_maximo)
        nat("minimo", self._b_minimo)
        nat("suma", self._b_suma)
        nat("producto", self._b_producto)
        nat("raiz", self._b_raiz)
        nat("potencia", self._b_potencia)
        nat("exponencial", self._b_exponencial)
        nat("logaritmo", self._b_logaritmo)
        nat("log", self._b_logaritmo)
        nat("pi", self._b_pi)
        nat("e", self._b_e)
        nat("exp", self._b_exponencial)
        nat("truncar", self._b_truncar)
        nat("cuadrado", self._b_cuadrado)
        nat("cubo", self._b_cubo)
        nat("elevado", self._b_elevado)
        nat("imprimir_sin_salto", self._b_imprimir_sin_salto)
        nat("extension", self._b_extension)
        nat("seno", self._b_seno)
        nat("coseno", self._b_coseno)
        nat("tangente", self._b_tangente)
        nat("aleatorio", self._b_aleatorio)
        nat("entero_aleatorio", self._b_entero_aleatorio)
        nat("ahora", self._b_ahora)
        nat("hoy", self._b_hoy)
        nat("reloj", self._b_reloj)
        nat("tiempo", self._b_tiempo)
        nat("esperar", self._b_esperar)
        nat("salir", self._b_salir)
        nat("error", self._b_error)
        nat("plataforma", self._b_plataforma)
        nat("ruta_ejecutable", self._b_ruta_ejecutable)
        nat("argumentos_programa", self._b_argumentos)
        # Alias interno para que las librerias puedan llamar a la builtin
        # aunque definan una funcion con el mismo nombre (sombreado).
        nat("_argumentos_programa_nativo", self._b_argumentos)
        nat("argumentos_programa_nativo", self._b_argumentos)
        nat("variables_entorno", self._b_variables_entorno)
        # Alias interno para que las librerias puedan llamar a la builtin
        # aunque definan una funcion con el mismo nombre (sombreado).
        nat("_variables_entorno_nativa", self._b_variables_entorno)
        nat("obtener_variable_entorno", self._b_obtener_entorno)
        nat("ejecutar", self._b_ejecutar)
        nat("ejecutar_app", self._b_ejecutar_app)
        nat("leer_archivo", self._b_leer_archivo)
        nat("escribir_archivo", self._b_escribir_archivo)
        nat("anexar_archivo", self._b_anexar_archivo)
        nat("existe_archivo", self._b_existe_archivo)
        nat("es_carpeta", self._b_es_carpeta)
        nat("crear_carpeta", self._b_crear_carpeta)
        nat("eliminar_archivo", self._b_eliminar_archivo)
        nat("eliminar_carpeta", self._b_eliminar_carpeta)
        nat("copiar_archivo", self._b_copiar_archivo)
        nat("mover_archivo", self._b_mover_archivo)
        nat("listar_carpeta", self._b_listar_carpeta)
        nat("ruta_actual", self._b_ruta_actual)
        nat("cambiar_carpeta", self._b_cambiar_carpeta)
        nat("_cambiar_carpeta_nativa", self._b_cambiar_carpeta)
        nat("buscar_archivos", self._b_buscar_archivos)
        nat("red_obtener", self._b_red_obtener)
        nat("red_descargar", self._b_red_descargar)
        nat("red_json", self._b_red_json)
        nat("red_servidor", self._b_red_servidor)
        nat("comprimir", self._b_comprimir)
        nat("descomprimir", self._b_descomprimir)
        nat("listar_zip", self._b_listar_zip)
        nat("ia_clave", self._b_ia_clave)
        nat("ia_preguntar", self._b_ia_preguntar)
        nat("ia_analizar", self._b_ia_analizar)
        nat("ruta_base", self._b_ruta_base)
        nat("combinar_ruta", self._b_combinar_ruta)
        nat("nombre_archivo", self._b_nombre_archivo)
        nat("extension_archivo", self._b_extension_archivo)
        nat("carpeta_padre", self._b_carpeta_padre)
        nat("ruta_completa", self._b_ruta_completa)
        nat("tamano_archivo", self._b_tamano_archivo)
        nat("crear_fecha", self._b_crear_fecha)
        nat("crear_fecha_hora", self._b_crear_fecha_hora)
        nat("sumar_dias", self._b_sumar_dias)
        nat("restar_dias", self._b_restar_dias)
        nat("diferencia_dias", self._b_diferencia_dias)
        nat("dia_semana", self._b_dia_semana)
        nat("dia_anio", self._b_dia_anio)
        nat("semana_anio", self._b_semana_anio)
        nat("limpiar_pantalla", self._b_limpiar_pantalla)
        nat("json_codificar", self._b_json_codificar)
        nat("json_decodificar", self._b_json_decodificar)
        nat("coincide", self._b_coincide)
        nat("extraer", self._b_extraer)
        nat("reemplazar", self._b_reemplazar)

        # ---- interop con Python, bytes, hashes, concurrencia y red ----
        nat("python_modulo", self._b_python_modulo)
        nat("python_crear", self._b_python_crear)
        nat("python_llamar", self._b_python_llamar)
        nat("python_atributo", self._b_python_atributo)
        nat("paralelo", self._b_paralelo)
        nat("a_hex", self._b_a_hex)
        nat("hex_a_texto", self._b_hex_a_texto)
        nat("base64_codificar", self._b_base64_codificar)
        nat("base64_decodificar", self._b_base64_decodificar)
        nat("hash_texto", self._b_hash_texto)
        nat("hmac_texto", self._b_hmac_texto)
        nat("texto_a_bytes", self._b_texto_a_bytes)
        nat("bytes_a_texto", self._b_bytes_a_texto)
        nat("token_seguro", self._b_token_seguro)
        nat("red_enviar", self._b_red_enviar)
        nat("analizar_codigo", self._b_analizar_codigo)
        nat("traducir_texto", self._b_traducir_texto)
        nat("traducir_archivo", self._b_traducir_archivo)
        nat("traduccion_lenguaje", self._b_traduccion_lenguaje)

        # ---- bases de datos, reportes PDF y aplicaciones de escritorio ----
        # Los modulos pesados (tkinter, PySide6, reportlab) se importan solo
        # en la primera llamada real (ver _FuncionPerezosa).
        nat("sql_conectar", _sql_conectar)
        nat("sql_ejecutar", lambda c, sql, parametros=[]: c.ejecutar(texto(sql), parametros))
        nat("sql_consultar", lambda c, sql, parametros=[]: c.consultar(texto(sql), parametros))
        nat("sql_muchos", lambda c, sql, filas: c.muchos(texto(sql), filas))
        nat("sql_tablas", lambda c: c.tablas())
        nat("sql_columnas", lambda c, tabla: c.columnas(texto(tabla)))
        nat("sql_ultimo_id", lambda c: c.ultimo_id())
        nat("sql_filas_afectadas", lambda c: c.filas_afectadas())
        nat("sql_comenzar", lambda c: c.comenzar())
        nat("sql_confirmar", lambda c: c.confirmar())
        nat("sql_deshacer", lambda c: c.deshacer())
        nat("sql_cerrar", lambda c: c.cerrar())

        nat("crear_reporte", _crear_reporte)

        # ---- reportes de datos (calculo e impresion de reportes a partir
        # de datos propios: funciones nativas 'reporte_datos' y 'reporte_lista') ----
        nat("reporte_datos", _reporte_datos)
        nat("reporte_lista", _reporte_lista)

        funciones_gui = [
            "ventana", "ventana_cerrar", "ventana_titulo", "ventana_mostrar",
            "ventana_ejecutar", "ventana_icono", "etiqueta", "marco", "boton",
            "entrada", "area_texto", "lista", "barra", "pestanas",
            "pestana_anadir", "casilla", "opcion", "escala", "lienzo",
            "menu", "menu_item", "texto_de", "establecer_texto",
            "lista_elementos", "lista_establecer", "lista_seleccion",
            "barra_valor", "casilla_estado", "mensaje", "aviso", "error_gui",
            "preguntar", "pedir_texto", "pedir_numero", "pedir_entero",
            "pedir_archivo", "guardar_archivo", "elegir_color", "temporizador",
            "temporizador_cancelar", "lienzo_limpiar", "dibujar_linea",
            "dibujar_rectangulo", "dibujar_ovalo", "dibujar_texto",
            "dibujar_imagen", "dibujar_punto", "dibujar_arco",
            "canvas_evento", "tecla", "colocar", "ventana_secundaria",
            "ventana_tamano", "ventana_hijos", "ventana_maximizar", "geometria",
            "lista_evento", "lista_agregar", "lista_quitar", "lista_vaciar",
            "lista_indice", "lista_texto", "lista_seleccionar",
            "arbol_limpiar", "arbol_expander", "arbol_seleccion", "arbol_evento",
            "arbol_texto_seleccion", "arbol_elegir",
            "ruta_recurso", "boton_icono", "foco", "separador",
            "pestana_elegir",            "pestana_cerrar", "cuaderno_actual",
            "menu_contextual",
            "panel_control", "radio", "tabla", "tabla_agregar",
            "tabla_limpiar", "tabla_titulo", "zona_txt", "consola_error",
            "tabla_celda", "tabla_establecer_celda", "tabla_contar_filas",
            "tabla_contar_columnas", "tabla_quitar_fila", "tabla_fila_actual",
            "tabla_definir_columnas", "tabla_vincular", "control_visible",
            "lista_vincular", "insertar_codigo", "pedir_carpeta",
            "marco_plano",
            "arbol", "arbol_agregar", "barra_estado",
            "imagen_control",
            "reporte",
        ]
        for nombre in funciones_gui:
            nat("gui_" + nombre, _FuncionPerezosa("gui", nombre, self))

        import importlib.util
        if importlib.util.find_spec("PySide6") is not None:
            funciones_qt = [
                "aplicacion", "dialogo", "ventana_secundaria", "ventana_mostrar",
                "ventana_cerrar", "ventana_titulo", "ventana_cambiar_titulo",
                "ventana_tamano", "etiqueta", "boton", "campo", "area",
                "casilla", "radio", "desplegable", "lista", "barra", "escala",
                "deslizador_vertical", "dial", "separador", "panel", "marco",
                "tabla", "tabla_agregar", "tabla_limpiar", "arbol",
                "arbol_agregar", "arbol_agregar_id", "pestanas", "pestana",
                "pestana_elegir", "pestana_cerrar", "cuaderno_actual",
                "apilador", "divisor", "lienzo", "area_desplazable",
                "lienzo_limpiar", "lienzo_linea", "lienzo_rectangulo",
                "lienzo_rectangulo_redondo",
                "lienzo_ovalo", "lienzo_arco", "lienzo_punto", "lienzo_texto",
                "lienzo_imagen",
                "calendario", "fecha", "fecha_hora", "numero_entero",
                "numero_decimal", "contador", "barra_estado", "colocar",
                "dimensionar", "texto_de", "establecer", "verificar", "marcar",
                "lista_agregar", "lista_quitar", "lista_vaciar", "lista_indice",
                "lista_texto", "lista_seleccionar", "lista_evento", "menu",
                "opcion_menu", "barra_herramientas", "boton_barra", "evento",
                "mensaje", "mensaje_error", "aviso", "preguntar", "pedir_texto",
                "pedir_numero", "pedir_archivo", "guardar_archivo",
                "elegir_color", "elegir_fuente", "ejecutar", "salir",
                "ruta_recurso", "icono_archivo", "temporizador",
                "temporizador_cancelar", "caja", "tabla_titulo",
                "tabla_celda", "tabla_establecer_celda", "tabla_contar_filas",
                "tabla_contar_columnas", "tabla_quitar_fila", "tabla_fila_actual",
                "tabla_definir_columnas", "tabla_vincular", "control_visible",
                "lista_vincular", "insertar_codigo", "pedir_carpeta",
                "marco_plano", "area_texto", "geometria",
                "arbol_limpiar", "arbol_seleccion", "arbol_texto_seleccion",
                "arbol_elegir", "arbol_expander", "arbol_evento",
                "menu_contextual", "tecla", "zona_txt", "consola_error",
                "boton_icono", "doble_clic", "imagen_control", "consola_append",
                "reporte",
                "portapapeles_copiar", "portapapeles_pegar",
                "ajustes_guardar", "ajustes_recuperar", "caja_vertical",
                "caja_horizontal", "rejilla", "agregar_a_caja",
                "agregar_a_rejilla", "icono_ventana", "hiperenlace",
                "atajo_teclado",
            ]
            for nombre in funciones_qt:
                nat("qt_" + nombre, _FuncionPerezosa("qt", nombre, self))

        g.definir("pi", math.pi)
        g.definir("e", math.e)

        # ---- modulos funcionales del lenguaje ----
        # sist: sistema y dispositivos
        try:
            from interprete.sist import _instalar_modulos as _sist_instalar
        except Exception:
            _sist_instalar = None
        if _sist_instalar:
            _sist_instalar(g)
        # db: datos tabulares y JSON/CSV
        try:
            from interprete.db import _instalar_modulos as _db_instalar
        except Exception:
            _db_instalar = None
        if _db_instalar:
            _db_instalar(g)
        # grafica: graficos y reportes graficos
        try:
            from interprete.grafica import _instalar_modulos as _grafica_instalar
        except Exception:
            _grafica_instalar = None
        if _grafica_instalar:
            _grafica_instalar(g)
        # control: controles de interfaz
        try:
            from interprete.control import _instalar_modulos as _control_instalar
        except Exception:
            _control_instalar = None
        if _control_instalar:
            _control_instalar(g)
        # reporte: informes PDF/HTML
        try:
            from interprete.reporte import _instalar_modulos as _reporte_instalar
        except Exception:
            _reporte_instalar = None
        if _reporte_instalar:
            _reporte_instalar(g)
        # compat: alias espanol/ingles y utilidades de pruebas
        try:
            from interprete.compat import instalar as _compat_instalar
            _compat_instalar(g)
        except Exception:
            pass

    # -- implementacion de builtins --
    def _b_imprimir(self, *valores):
        self.escribir(" ".join(texto(v) for v in valores) + "\n")
        return None

    def _b_escribir(self, *valores):
        self.escribir("".join(texto(v) for v in valores))
        return None

    def _b_leer(self, mensaje=""):
        try:
            return self.leer(texto(mensaje))
        except (EOFError, KeyboardInterrupt):
            return ""

    def _b_tipo(self, valor):
        return tipo_nombre(valor)

    def _b_texto(self, valor):
        return representar(valor)

    def _b_numero(self, valor):
        if isinstance(valor, bool):
            return 1 if valor else 0
        if isinstance(valor, (int, float)):
            return valor
        if isinstance(valor, str):
            try:
                return _convertir_numero(valor)
            except ValueError:
                raise ErrorTipo("'{}' no es un numero valido".format(valor))
        raise ErrorTipo("No se puede convertir {} a numero".format(tipo_nombre(valor)))

    def _b_entero(self, valor):
        return int(self._b_numero(valor))

    def _b_decimal(self, valor):
        return float(self._b_numero(valor))

    def _b_logico(self, valor):
        return es_verdadero(valor)

    def _b_longitud(self, valor):
        try:
            return len(valor)
        except TypeError:
            raise ErrorTipo("{} no tiene longitud".format(tipo_nombre(valor)))

    def _b_rango(self, a, b=None, paso=1):
        a = int(a)
        if b is None:
            inicio, fin, paso = 0, a, (1 if paso is None else int(paso))
        else:
            inicio, fin = a, int(b)
            paso = 1 if paso is None else int(paso)
        if paso == 0:
            raise ErrorEjecucion("El paso de rango() no puede ser cero")
        if inicio > fin and paso == 1:
            paso = -1
        return list(range(inicio, fin, paso))

    def _b_lista(self, *valores):
        return list(valores)

    def _b_diccionario(self):
        return {}

    def _b_absoluto(self, x):
        return abs(self._num(x))

    def _b_redondear(self, x, decimales=0):
        r = round(self._num(x), int(decimales))
        if float(r).is_integer() and int(decimales) == 0:
            return int(r)
        return r

    def _b_maximo(self, *valores):
        if len(valores) == 1 and isinstance(valores[0], list):
            valores = tuple(valores[0])
        if not valores:
            raise ErrorEjecucion("maximo() necesita valores")
        return max(valores)

    def _b_minimo(self, *valores):
        if len(valores) == 1 and isinstance(valores[0], list):
            valores = tuple(valores[0])
        if not valores:
            raise ErrorEjecucion("minimo() necesita valores")
        return min(valores)

    def _b_suma(self, valores):
        return sum(self._num(x) for x in valores)

    def _b_producto(self, valores):
        p = 1
        for x in valores:
            p *= self._num(x)
        return p

    def _b_raiz(self, x):
        x = self._num(x)
        if x < 0:
            raise ErrorEjecucion("No se puede calcular la raiz de un numero negativo")
        r = math.sqrt(x)
        return int(r) if float(r).is_integer() else r

    def _b_potencia(self, base, exponente):
        return self._num(base) ** self._num(exponente)

    def _b_exponencial(self, x):
        return math.exp(self._num(x))

    def _b_pi(self):
        return math.pi

    def _b_e(self):
        return math.e

    def _b_truncar(self, x):
        return int(self._num(x))

    def _b_cuadrado(self, x):
        n = self._num(x)
        return n * n

    def _b_cubo(self, x):
        n = self._num(x)
        return n * n * n

    def _b_elevado(self, base, exponente):
        return self._b_potencia(base, exponente)

    def _b_imprimir_sin_salto(self, *valores):
        self.escribir(" ".join(texto(v) for v in valores))

    def _b_extension(self, ruta):
        nombre = texto(ruta).replace("\\", "/")
        return os.path.splitext(nombre)[1]

    def _b_logaritmo(self, x, base=None):
        x = self._num(x)
        if x <= 0:
            raise ErrorEjecucion("El logaritmo requiere un numero positivo")
        if base is None:
            return math.log(x)
        base = self._num(base)
        if base <= 0 or base == 1:
            raise ErrorEjecucion("La base del logaritmo no es valida")
        r = math.log(x, base)
        return int(r) if float(r).is_integer() else r

    def _b_seno(self, x):
        return math.sin(self._num(x))

    def _b_coseno(self, x):
        return math.cos(self._num(x))

    def _b_tangente(self, x):
        return math.tan(self._num(x))

    def _b_aleatorio(self, a=0.0, b=1.0):
        a, b = self._num(a), self._num(b)
        if isinstance(a, int) and isinstance(b, int):
            return random.randint(a, b)
        return random.uniform(a, b)

    def _b_entero_aleatorio(self, a, b):
        return random.randint(int(a), int(b))

    def _b_ahora(self):
        return datetime.datetime.now()

    def _b_hoy(self):
        return datetime.date.today()

    def _b_reloj(self):
        return datetime.datetime.now().strftime("%H:%M:%S")

    def _b_tiempo(self):
        return time.time()

    def _b_esperar(self, segundos):
        time.sleep(max(0, self._num(segundos)))
        return None

    def _b_salir(self, codigo=0):
        raise SystemExit(int(codigo))

    def _b_error(self, mensaje):
        raise LanzarCodice({
            "tipo": "Error lanzado por el usuario",
            "mensaje": texto(mensaje),
            "linea": None,
            "columna": None,
        })

    def _b_ruta_ejecutable(self):
        return sys.executable

    def _b_plataforma(self):
        if sys.platform.startswith("win"):
            return "windows"
        if sys.platform == "darwin":
            return "mac"
        return "linux"

    def _b_argumentos(self):
        return list(self.argumentos)

    def _b_variables_entorno(self):
        return dict(os.environ)

    def _b_obtener_entorno(self, nombre):
        return os.environ.get(texto(nombre), None)

    def _b_ejecutar(self, comando):
        try:
            resultado = subprocess.run(
                texto(comando), shell=True, capture_output=True, text=True)
            return {
                "codigo": resultado.returncode,
                "salida": resultado.stdout,
                "error": resultado.stderr,
            }
        except Exception as e:
            return {"codigo": -1, "salida": "", "error": str(e)}

    def _b_ejecutar_app(self, ruta, archivo=None):
        """Abre una aplicacion Codice en un proceso nuevo sin bloquear."""
        ruta = os.path.abspath(texto(ruta))
        if not os.path.isfile(ruta):
            raise ErrorEjecucion("No se encontro '{}'".format(ruta))
        opciones = {}
        if getattr(sys, "frozen", False):
            base = os.path.dirname(os.path.abspath(sys.executable))
            exe = os.path.join(base, "codice.exe")
            if not os.path.isfile(exe):
                exe = os.path.join(base, "codice_app.exe")
            if os.path.isfile(exe):
                comando = [exe, ruta]
            else:
                raise ErrorEjecucion(
                    "No se encontro codice.exe junto al programa")
        else:
            script = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                  "codice.py")
            comando = [sys.executable, script, ruta]
        if os.name == "nt":
            opciones["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            if archivo:
                salida = open(texto(archivo), "w", encoding="utf-8")
                subprocess.Popen(comando, cwd=os.path.dirname(ruta) or None,
                                 stdout=salida, stderr=subprocess.STDOUT,
                                 **opciones)
            else:
                subprocess.Popen(comando, cwd=os.path.dirname(ruta) or None, **opciones)
            return True
        except Exception as e:
            raise ErrorEjecucion("No se pudo ejecutar la aplicacion: {}".format(e))

    def _b_ia_clave(self):
        """Devuelve la clave de IA de la variable de entorno (sin mostrarla)."""
        return os.environ.get("CODICE_IA_API_KEY", "")

    def _b_ia_preguntar(self, clave, modelo, mensajes, url=None):
        import json as _json
        import ssl
        import urllib.request
        url = texto(url) or "https://api.openai.com/v1/chat/completions"
        modelo = texto(modelo) or "gpt-4o-mini"
        clave = texto(clave)
        if not clave:
            raise ErrorEjecucion(
                "No hay clave de IA. Define la variable de entorno CODICE_IA_API_KEY.")
        if isinstance(mensajes, str):
            mensajes = [{"role": "user", "content": texto(mensajes)}]
        cuerpo = _json.dumps({"model": modelo, "messages": mensajes}).encode("utf-8")
        solicitud = urllib.request.Request(
            url, data=cuerpo, method="POST",
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + clave})
        # Nunca desactivar la verificacion TLS: una peticion con la clave de
        # IA no debe repetirse sin verificar el certificado ante cualquier fallo.
        try:
            contexto = ssl.create_default_context()
        except Exception:
            contexto = None
        try:
            with urllib.request.urlopen(solicitud, timeout=60,
                                        context=contexto) as respuesta:
                datos = _json.loads(respuesta.read().decode("utf-8", "replace"))
            return datos["choices"][0]["message"]["content"]
        except Exception as e:  # noqa: BLE001
            raise ErrorEjecucion("No se pudo consultar la IA: {}".format(e))

    def _b_ia_analizar(self, codigo):
        """Agente local: analiza el codigo y devuelve un informe."""
        lineas = texto(codigo).splitlines()
        funciones = []
        bucles = 0
        condicionales = 0
        retornos = 0
        romper = 0
        avisos = []
        for linea in lineas:
            t = linea.strip()
            if t.startswith("funcion "):
                nombre = t.split(" ", 1)[1].split("(")[0].strip()
                funciones.append(nombre)
            if t.startswith("mientras ") or t.startswith("para cada "):
                bucles += 1
            if t.startswith("si "):
                condicionales += 1
            if t.startswith("retornar"):
                retornos += 1
            if t.startswith("romper"):
                romper += 1
        if any("mientras verdadero" in l for l in lineas) and romper == 0:
            avisos.append("Hay 'mientras verdadero' sin 'romper': posible bucle infinito.")
        if len(funciones) == 0:
            avisos.append("No se detectaron funciones.")
        return {"funciones": funciones, "bucles": bucles,
                "condicionales": condicionales, "retornos": retornos,
                "lineas": len(lineas), "avisos": avisos}

    def _b_buscar_archivos(self, nombre, raiz="."):
        consulta = texto(nombre).lower()
        base = texto(raiz) or "."
        resultado = []
        try:
            for actual, _carpetas, archivos in os.walk(base):
                for archivo in archivos:
                    if consulta in archivo.lower():
                        resultado.append(os.path.join(actual, archivo))
                        if len(resultado) >= 200:
                            return resultado
        except OSError as e:
            raise ErrorEjecucion("No se pudo buscar: {}".format(e))
        return resultado

    def _b_red_obtener(self, url):
        import urllib.request
        # Sin fallback sin verificacion TLS (ver _b_ia_preguntar).
        try:
            with urllib.request.urlopen(texto(url), timeout=20) as respuesta:
                datos = respuesta.read()
                return datos.decode("utf-8", "replace")
        except Exception as e:
            raise ErrorEjecucion("No se pudo obtener '{}': {}".format(url, e))

    def _b_red_descargar(self, url, ruta):
        import urllib.request
        try:
            urllib.request.urlretrieve(texto(url), texto(ruta))
            return True
        except Exception as e:
            raise ErrorEjecucion("No se pudo descargar '{}': {}".format(url, e))

    def _b_red_servidor(self, puerto=8080, host="127.0.0.1"):
        import threading
        from http.server import BaseHTTPRequestHandler, HTTPServer
        from types import SimpleNamespace

        class _Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                cuerpo = b"OK"
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(cuerpo)))
                self.end_headers()
                self.wfile.write(cuerpo)

            def log_message(self, *args):
                pass

        servidor = HTTPServer((host, int(puerto)), _Handler)
        hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
        hilo.start()
        return SimpleNamespace(url_base="http://{}:{}".format(host, int(puerto)),
                               puerto=int(puerto), estado="escuchando")

    def _b_red_json(self, url):
        try:
            return json.loads(self._b_red_obtener(url))
        except ErrorEjecucion:
            raise
        except ValueError as e:
            raise ErrorEjecucion("La respuesta no es JSON: {}".format(e))

    # ---- interop con Python, bytes, hashes, concurrencia y red ----
    def _b_python_modulo(self, nombre):
        import importlib
        nombre = texto(nombre)
        if not nombre or any(c in nombre for c in ("..", "\\", "/")):
            raise ErrorEjecucion("Modulo no valido: {}".format(nombre))
        if nombre in self._modulos_python:
            return self._modulos_python[nombre]
        try:
            modulo = importlib.import_module(nombre)
        except Exception as e:
            raise ErrorEjecucion("No se pudo importar el modulo '{}': {}".format(nombre, e))
        self._modulos_python[nombre] = modulo
        return modulo

    def _b_python_crear(self, clase, *args):
        if not isinstance(clase, type):
            raise ErrorEjecucion("El objeto no es una clase de Python")
        try:
            return clase(*args)
        except Exception as e:
            raise ErrorEjecucion("No se pudo crear la clase: {}".format(e))

    def _b_python_llamar(self, objeto, nombre, *args):
        try:
            atributo = getattr(objeto, texto(nombre))
        except AttributeError:
            raise ErrorEjecucion("El objeto no tiene '{}'".format(nombre))
        if not callable(atributo):
            raise ErrorEjecucion("'{}' no es una funcion".format(nombre))
        try:
            return atributo(*args)
        except Exception as e:
            raise ErrorEjecucion("Error en '{}': {}".format(nombre, e))

    def _b_python_atributo(self, objeto, nombre):
        try:
            return getattr(objeto, texto(nombre))
        except AttributeError:
            raise ErrorEjecucion("El objeto no tiene '{}'".format(nombre))

    def _b_paralelo(self, funcion, elementos, hilos=4):
        from concurrent.futures import ThreadPoolExecutor
        items = list(elementos) if isinstance(elementos, (list, tuple)) else [elementos]
        try:
            hilos = max(1, min(32, int(hilos)))
        except (TypeError, ValueError):
            hilos = 4

        def trabajar(item):
            return self._llamar_funcion(funcion, [(None, item)])

        try:
            with ThreadPoolExecutor(max_workers=hilos) as pool:
                return list(pool.map(trabajar, items))
        except ErrorCodice:
            raise
        except Exception as e:
            raise ErrorEjecucion("Error en paralelo: {}".format(e))

    def _b_a_hex(self, valor):
        if isinstance(valor, (bytes, bytearray)):
            return bytes(valor).hex()
        if isinstance(valor, str):
            return valor.encode("utf-8").hex()
        if isinstance(valor, (list, tuple)):
            return bytes(int(v) & 0xFF for v in valor).hex()
        raise ErrorEjecucion("No se puede convertir a hex: {}".format(tipo_nombre(valor)))

    def _b_hex_a_texto(self, valor):
        try:
            return bytes.fromhex(texto(valor)).decode("utf-8", "replace")
        except ValueError as e:
            raise ErrorEjecucion("Hex invalido: {}".format(e))

    def _b_base64_codificar(self, valor):
        import base64
        if isinstance(valor, str):
            dato = valor.encode("utf-8")
        else:
            dato = bytes(int(v) & 0xFF for v in valor)
        return base64.b64encode(dato).decode("ascii")

    def _b_base64_decodificar(self, valor):
        import base64
        try:
            return base64.b64decode(texto(valor)).decode("utf-8", "replace")
        except Exception as e:
            raise ErrorEjecucion("Base64 invalido: {}".format(e))

    def _b_hash_texto(self, valor, algoritmo="sha256"):
        import hashlib
        try:
            return hashlib.new(texto(algoritmo), texto(valor).encode("utf-8")).hexdigest()
        except ValueError as e:
            raise ErrorEjecucion("Algoritmo de hash no valido: {}".format(e))

    def _b_hmac_texto(self, clave, valor, algoritmo="sha256"):
        import hashlib
        import hmac
        try:
            return hmac.new(texto(clave).encode("utf-8"),
                            texto(valor).encode("utf-8"),
                            texto(algoritmo)).hexdigest()
        except ValueError as e:
            raise ErrorEjecucion("Algoritmo HMAC no valido: {}".format(e))

    def _b_texto_a_bytes(self, valor):
        if isinstance(valor, str):
            return list(valor.encode("utf-8"))
        return [int(v) & 0xFF for v in valor]

    def _b_bytes_a_texto(self, valores):
        try:
            return bytes(int(v) & 0xFF for v in valores).decode("utf-8", "replace")
        except Exception as e:
            raise ErrorEjecucion("Bytes invalidos: {}".format(e))

    def _b_token_seguro(self, longitud=32):
        import secrets
        try:
            longitud = int(longitud)
        except (TypeError, ValueError):
            longitud = 32
        return secrets.token_hex(max(8, longitud // 2))

    def _b_red_enviar(self, url, datos=None, metodo="POST", encabezados=None):
        import urllib.request
        url = texto(url)
        metodo = texto(metodo).upper() or "POST"
        headers = dict(encabezados or {})
        if isinstance(datos, dict):
            cuerpo = json.dumps(datos, ensure_ascii=False).encode("utf-8")
            headers.setdefault("Content-Type", "application/json")
        elif isinstance(datos, str):
            cuerpo = datos.encode("utf-8")
        elif isinstance(datos, (bytes, bytearray)):
            cuerpo = bytes(datos)
        elif datos is None:
            cuerpo = None
        else:
            cuerpo = texto(datos).encode("utf-8")
        solicitud = urllib.request.Request(url, data=cuerpo, headers=headers, method=metodo)
        try:
            with urllib.request.urlopen(solicitud, timeout=30) as respuesta:
                return {
                    "codigo": respuesta.status,
                    "cuerpo": respuesta.read().decode("utf-8", "replace"),
                    "encabezados": dict(respuesta.headers),
                }
        except Exception as e:
            raise ErrorEjecucion("No se pudo enviar la peticion: {}".format(e))

    def _b_analizar_codigo(self, codigo):
        from interprete.seguridad import analizar
        return analizar(texto(codigo))

    def _b_traducir_texto(self, texto_, origen, destino):
        from interprete.traduccion import traducir_texto
        return traducir_texto(texto_, origen, destino)

    def _b_traducir_archivo(self, origen, destino):
        from interprete.traduccion import convertir_archivo
        return convertir_archivo(origen, destino)

    def _b_traduccion_lenguaje(self, ruta):
        from interprete.traduccion import lenguaje
        return lenguaje(ruta)

    def _b_comprimir(self, archivos, destino):
        if isinstance(archivos, str):
            archivos = [archivos]
        try:
            with zipfile.ZipFile(texto(destino), "w", zipfile.ZIP_DEFLATED) as z:
                for archivo in archivos:
                    ruta = texto(archivo)
                    z.write(ruta, os.path.basename(ruta))
            return True
        except Exception as e:
            raise ErrorEjecucion("No se pudo comprimir: {}".format(e))

    def _b_descomprimir(self, origen, destino):
        try:
            with zipfile.ZipFile(texto(origen), "r") as z:
                z.extractall(texto(destino))
            return True
        except Exception as e:
            raise ErrorEjecucion("No se pudo descomprimir: {}".format(e))

    def _b_listar_zip(self, origen):
        try:
            with zipfile.ZipFile(texto(origen), "r") as z:
                return list(z.namelist())
        except Exception as e:
            raise ErrorEjecucion("No se pudo leer el ZIP: {}".format(e))

    def _b_leer_archivo(self, ruta):
        try:
            with open(texto(ruta), "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            raise ErrorArchivo(ruta)
        except OSError as e:
            raise ErrorEjecucion("No se pudo leer '{}': {}".format(ruta, e))

    def _b_escribir_archivo(self, ruta, contenido):
        try:
            with open(texto(ruta), "w", encoding="utf-8") as f:
                f.write(texto(contenido))
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo escribir '{}': {}".format(ruta, e))

    def _b_anexar_archivo(self, ruta, contenido):
        try:
            with open(texto(ruta), "a", encoding="utf-8") as f:
                f.write(texto(contenido))
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo anexar en '{}': {}".format(ruta, e))

    def _b_existe_archivo(self, ruta):
        return os.path.isfile(texto(ruta))

    def _b_es_carpeta(self, ruta):
        return os.path.isdir(texto(ruta))

    def _b_crear_carpeta(self, ruta):
        try:
            os.makedirs(texto(ruta), exist_ok=True)
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo crear '{}': {}".format(ruta, e))

    def _b_eliminar_archivo(self, ruta):
        try:
            os.remove(texto(ruta))
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo eliminar '{}': {}".format(ruta, e))

    def _b_eliminar_carpeta(self, ruta):
        try:
            os.rmdir(texto(ruta))
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo eliminar la carpeta '{}': {}".format(ruta, e))

    def _b_copiar_archivo(self, origen, destino):
        try:
            shutil.copy(texto(origen), texto(destino))
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo copiar: {}".format(e))

    def _b_mover_archivo(self, origen, destino):
        try:
            shutil.move(texto(origen), texto(destino))
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo mover: {}".format(e))

    def _b_listar_carpeta(self, ruta="."):
        try:
            return list(os.listdir(texto(ruta)))
        except OSError as e:
            raise ErrorEjecucion("No se pudo listar '{}': {}".format(ruta, e))

    def _b_ruta_actual(self):
        return os.getcwd()

    def _b_cambiar_carpeta(self, ruta):
        try:
            os.chdir(texto(ruta))
            return True
        except OSError as e:
            raise ErrorEjecucion("No se pudo cambiar a '{}': {}".format(ruta, e))

    def _b_ruta_base(self):
        return self.carpeta_base()

    def _b_combinar_ruta(self, *partes):
        return os.path.join(*(texto(p) for p in partes))

    def _b_nombre_archivo(self, ruta):
        return os.path.basename(texto(ruta))

    def _b_extension_archivo(self, ruta):
        nombre = os.path.basename(texto(ruta))
        return os.path.splitext(nombre)[1].lstrip(".")

    def _b_carpeta_padre(self, ruta):
        return os.path.dirname(texto(ruta))

    def _b_ruta_completa(self, ruta):
        return os.path.abspath(texto(ruta))

    def _b_tamano_archivo(self, ruta):
        try:
            return os.path.getsize(texto(ruta))
        except OSError as e:
            raise ErrorEjecucion("No se pudo medir '{}': {}".format(ruta, e))

    def _b_crear_fecha(self, anio, mes, dia):
        try:
            return datetime.date(int(anio), int(mes), int(dia))
        except ValueError as e:
            raise ErrorEjecucion("Fecha no valida: {}".format(e))

    def _b_crear_fecha_hora(self, anio, mes, dia, hora=0, minuto=0, segundo=0):
        try:
            return datetime.datetime(int(anio), int(mes), int(dia),
                                     int(hora), int(minuto), int(segundo))
        except ValueError as e:
            raise ErrorEjecucion("Fecha no valida: {}".format(e))

    def _b_sumar_dias(self, fecha, n):
        return fecha + datetime.timedelta(days=int(n))

    def _b_restar_dias(self, fecha, n):
        return fecha - datetime.timedelta(days=int(n))

    def _b_diferencia_dias(self, fecha1, fecha2):
        return (fecha2 - fecha1).days

    def _b_dia_semana(self, fecha):
        # 0 = lunes, 6 = domingo
        return fecha.weekday()

    def _b_dia_anio(self, fecha):
        return fecha.timetuple().tm_yday

    def _b_semana_anio(self, fecha):
        return fecha.isocalendar()[1]

    def _b_limpiar_pantalla(self):
        try:
            os.system("cls" if os.name == "nt" else "clear")
        except Exception:
            pass
        return None

    def _b_json_codificar(self, valor, bonito=False):
        def convertir(v):
            if isinstance(v, datetime.datetime):
                return v.strftime("%Y-%m-%d %H:%M:%S")
            if isinstance(v, datetime.date):
                return v.strftime("%Y-%m-%d")
            if isinstance(v, InstanciaCodice):
                return {k: convertir(x) for k, x in v.atributos.items()}
            if isinstance(v, list):
                return [convertir(x) for x in v]
            if isinstance(v, dict):
                return {str(k): convertir(x) for k, x in v.items()}
            return v
        try:
            return json.dumps(convertir(valor), ensure_ascii=False,
                              indent=2 if bonito else None)
        except (TypeError, ValueError) as e:
            raise ErrorEjecucion("No se pudo codificar el JSON: {}".format(e))

    def _b_json_decodificar(self, texto_):
        try:
            return json.loads(texto(texto_))
        except json.JSONDecodeError as e:
            raise ErrorEjecucion("El texto no es un JSON valido: {}".format(e))
    def _b_coincide(self, texto_, patron):
        return re.search(texto(patron), texto(texto_)) is not None

    def _b_extraer(self, texto_, patron):
        return re.findall(texto(patron), texto(texto_))

    def _b_reemplazar(self, texto_, patron, nuevo):
        return re.sub(texto(patron), texto(nuevo), texto(texto_))

    def _num(self, x):
        if isinstance(x, bool):
            return 1 if x else 0
        if isinstance(x, (int, float)):
            return x
        if isinstance(x, str):
            try:
                return _convertir_numero(x)
            except ValueError:
                raise ErrorTipo("'{}' no es un numero".format(x))
        raise ErrorTipo("Se esperaba un numero, se recibio {}".format(tipo_nombre(x)))

    # ------------------------------------------------------------------
    # Ejecucion
    # ------------------------------------------------------------------

    def ejecutar_bloque(self, sentencias, entorno):
        for s in sentencias:
            self.contador += 1
            if self.cancelacion and self.contador % 500 == 0:
                raise ErrorEjecucion("Ejecucion detenida por el usuario")
            self.ejecutar(s, entorno)
        return None

    @staticmethod
    def _puede_reusar_entorno(nodo):
        """True si el cuerpo del bucle no crea closures (funciones/clases).

        Solo en ese caso es seguro reutilizar un unico Entorno por bucle:
        si el cuerpo define funciones, cada iteracion necesita su propio
        ambito para que las closures capturen los valores de esa iteracion.
        """
        cached = getattr(nodo, "_reusar_entorno", None)
        if cached is not None:
            return cached
        pila = list(nodo.cuerpo)
        contiene = False
        while pila:
            actual = pila.pop()
            if type(actual).__name__ in ("Funcion", "Clase"):
                contiene = True
                break
            d = getattr(actual, "__dict__", None)
            if d:
                for v in d.values():
                    if isinstance(v, list):
                        pila.extend(v)
                    elif hasattr(v, "linea") and hasattr(v, "__dict__"):
                        pila.append(v)
        resultado = not contiene
        nodo._reusar_entorno = resultado
        return resultado

    def ejecutar(self, nodo, entorno):
        cls = type(nodo)
        metodo = self._despacho.get(cls)
        if metodo is None:
            metodo = getattr(self, "_e_" + cls.__name__, None)
            if metodo is None:
                raise ErrorEjecucion("Nodo no reconocido: " + cls.__name__)
            self._despacho[cls] = metodo
        try:
            return metodo(nodo, entorno)
        except ErrorCodice as e:
            if e.linea is None:
                e.linea = getattr(nodo, "linea", None)
            if e.columna is None:
                e.columna = getattr(nodo, "columna", None)
            raise

    # ---- sentencias ----
    def _e_DeclaracionVariable(self, nodo, entorno):
        valor = self.ejecutar(nodo.valor, entorno) if nodo.valor is not None else None
        entorno.definir(nodo.nombre, valor)
        return None

    def _e_Asignacion(self, nodo, entorno):
        valor = self.ejecutar(nodo.valor, entorno)
        if nodo.nombre not in entorno.valores:
            try:
                esto = entorno.obtener("esto", nodo.linea, nodo.columna)
            except ErrorCodice:
                esto = None
            if isinstance(esto, InstanciaCodice) and (
                    nodo.nombre in esto.atributos or nodo.nombre in esto.clase.atributos_clase):
                esto.atributos[nodo.nombre] = valor
                return None
        entorno.asignar(nodo.nombre, valor, nodo.linea, nodo.columna)
        return None

    def _e_AsignacionIndice(self, nodo, entorno):
        objeto = self.ejecutar(nodo.objeto, entorno)
        indice = self.ejecutar(nodo.indice, entorno)
        valor = self.ejecutar(nodo.valor, entorno)
        self._asignar_indice(objeto, indice, valor, nodo)
        return None

    def _e_AsignacionAtributo(self, nodo, entorno):
        objeto = self.ejecutar(nodo.objeto, entorno)
        valor = self.ejecutar(nodo.valor, entorno)
        if isinstance(objeto, InstanciaCodice):
            objeto.atributos[nodo.nombre] = valor
            return None
        if isinstance(objeto, ClaseCodice):
            objeto.atributos_clase[nodo.nombre] = valor
            return None
        if isinstance(objeto, ModuloCodice):
            objeto.valores[nodo.nombre] = valor
            return None
        raise ErrorTipo("No se puede asignar el atributo '{}'".format(nodo.nombre))

    def _asignar_indice(self, objeto, indice, valor, nodo):
        if isinstance(objeto, list):
            i = int(indice)
            if i < 0:
                i += len(objeto)
            if i < 0 or i >= len(objeto):
                raise ErrorEjecucion("Indice fuera de rango", nodo.linea, nodo.columna)
            objeto[i] = valor
            return
        if isinstance(objeto, dict):
            objeto[indice] = valor
            return
        raise ErrorTipo("No se puede asignar por indice a {}".format(tipo_nombre(objeto)))

    def _e_Funcion(self, nodo, entorno):
        funcion = FuncionCodice(nodo, entorno)
        if nodo.nombre:
            entorno.definir(nodo.nombre, funcion)
        return funcion

    def _e_Clase(self, nodo, entorno):
        base = None
        if nodo.base:
            try:
                base = entorno.obtener(nodo.base, nodo.linea, nodo.columna)
            except ErrorCodice:
                base = None
            if not isinstance(base, ClaseCodice):
                raise ErrorTipo("'{}' no es una clase".format(nodo.base))
        clase = ClaseCodice(nodo, entorno, base)
        for nombre_attr in list(clase.atributos_clase):
            expresion = clase.atributos_clase[nombre_attr]
            clase.atributos_clase[nombre_attr] = self.ejecutar(expresion, entorno)
        entorno.definir(nodo.nombre, clase)
        return None

    def _e_Instanciar(self, nodo, entorno):
        try:
            clase = entorno.obtener(nodo.nombre, nodo.linea, nodo.columna)
        except ErrorCodice:
            raise
        argumentos = self._evaluar_argumentos(nodo.argumentos, entorno)
        return self._instanciar(clase, argumentos, nodo)

    def _instanciar(self, clase, argumentos, nodo=None):
        if isinstance(clase, ClaseCodice):
            instancia = InstanciaCodice(clase)
            inicializar = clase.buscar_metodo("inicializar")
            if inicializar is None:
                # Constructor escrito como "funcion <NombreClase>(...)"
                inicializar = clase.buscar_metodo(clase.nombre)
            if inicializar is not None:
                self._llamar_funcion(inicializar, argumentos, nodo, esto=instancia)
            elif argumentos:
                raise ErrorEjecucion(
                    "La clase {} no tiene funcion inicializar()".format(clase.nombre))
            return instancia
        if isinstance(clase, FuncionNativa):
            return clase.llamar(self, argumentos, nodo)
        if isinstance(clase, FuncionCodice):
            return self._llamar_funcion(clase, argumentos, nodo)
        raise ErrorTipo("'{}' no es una clase".format(tipo_nombre(clase)))

    def _e_Si(self, nodo, entorno):
        if es_verdadero(self.ejecutar(nodo.condicion, entorno)):
            return self.ejecutar_bloque(nodo.entonces, Entorno(entorno))
        if nodo.sino is not None:
            if isinstance(nodo.sino, list):
                return self.ejecutar_bloque(nodo.sino, Entorno(entorno))
            return self.ejecutar(nodo.sino, entorno)
        return None

    def _e_Mientras(self, nodo, entorno):
        reusar = self._puede_reusar_entorno(nodo)
        local = Entorno(entorno)
        while es_verdadero(self.ejecutar(nodo.condicion, entorno)):
            if self.cancelacion:
                raise ErrorEjecucion("Ejecucion detenida por el usuario")
            try:
                if reusar:
                    self.ejecutar_bloque(nodo.cuerpo, local)
                else:
                    self.ejecutar_bloque(nodo.cuerpo, Entorno(entorno))
            except SenalRomper:
                break
            except SenalContinuar:
                continue
        return None

    def _e_ParaCada(self, nodo, entorno):
        iterable = self.ejecutar(nodo.iterable, entorno)
        if isinstance(iterable, dict):
            elementos = list(iterable.keys())
        elif isinstance(iterable, (list, str)):
            elementos = iterable
        else:
            raise ErrorTipo("No se puede recorrer {}".format(tipo_nombre(iterable)),
                            nodo.linea, nodo.columna)
        reusar = self._puede_reusar_entorno(nodo)
        local = Entorno(entorno)
        destinos = nodo.variable if isinstance(nodo.variable, list) else [nodo.variable]
        if isinstance(nodo.variable, list) and isinstance(iterable, dict):
            elementos = list(iterable.items())
        for elemento in elementos:
            if self.cancelacion:
                raise ErrorEjecucion("Ejecucion detenida por el usuario")
            if not reusar:
                local = Entorno(entorno)
            if isinstance(nodo.variable, list):
                if isinstance(elemento, (list, tuple)) and len(elemento) == len(destinos):
                    valores = list(elemento)
                else:
                    raise ErrorEjecucion(
                        "No se puede desempaquetar {} en {}".format(
                            tipo_nombre(elemento), ", ".join(destinos)),
                        nodo.linea, nodo.columna)
            else:
                valores = [elemento]
            for nombre, valor in zip(destinos, valores):
                local.definir(nombre, valor)
            try:
                self.ejecutar_bloque(nodo.cuerpo, local)
            except SenalRomper:
                break
            except SenalContinuar:
                continue
        return None

    def _e_ParaRango(self, nodo, entorno):
        inicio = int(self._num(self.ejecutar(nodo.inicio, entorno)))
        fin = int(self._num(self.ejecutar(nodo.fin, entorno)))
        paso = int(self._num(self.ejecutar(nodo.paso, entorno)))
        if paso == 0:
            raise ErrorEjecucion("El paso no puede ser cero", nodo.linea, nodo.columna)
        # Igual que rango(): cuenta hacia atras si inicio > fin y paso = 1
        if inicio > fin and paso == 1:
            paso = -1
        reusar = self._puede_reusar_entorno(nodo)
        local = Entorno(entorno)
        i = inicio
        while (paso > 0 and i < fin) or (paso < 0 and i > fin):
            if self.cancelacion:
                raise ErrorEjecucion("Ejecucion detenida por el usuario")
            if not reusar:
                local = Entorno(entorno)
            local.definir(nodo.variable, i)
            try:
                self.ejecutar_bloque(nodo.cuerpo, local)
            except SenalRomper:
                break
            except SenalContinuar:
                i += paso
                continue
            i += paso
        return None

    def _e_Retornar(self, nodo, entorno):
        valor = self.ejecutar(nodo.valor, entorno) if nodo.valor is not None else None
        raise SenalRetorno(valor)

    def _e_Romper(self, nodo, entorno):
        raise SenalRomper()

    def _e_Continuar(self, nodo, entorno):
        raise SenalContinuar()

    def _e_Lanzar(self, nodo, entorno):
        valor = self.ejecutar(nodo.valor, entorno)
        raise LanzarCodice(valor)

    def _e_Intentar(self, nodo, entorno):
        try:
            try:
                env_try = Entorno(entorno)
                env_try.definir_si_falta = True
                self.ejecutar_bloque(nodo.cuerpo, env_try)
            except (LanzarCodice, ErrorCodice) as e:
                if nodo.cuerpo_error is None:
                    raise
                local = Entorno(entorno)
                if nodo.nombre_error:
                    if isinstance(e, LanzarCodice):
                        local.definir(nodo.nombre_error, e.valor)
                    else:
                        local.definir(nodo.nombre_error,
                                      {"tipo": e.tipo, "mensaje": e.mensaje,
                                       "linea": e.linea, "columna": e.columna})
                self.ejecutar_bloque(nodo.cuerpo_error, local)
        finally:
            if nodo.cuerpo_final:
                self.ejecutar_bloque(nodo.cuerpo_final, Entorno(entorno))
        return None

    def _e_Importar(self, nodo, entorno):
        ruta = texto(self.ejecutar(nodo.ruta, entorno))
        try:
            modulo = self._cargar_modulo(ruta, nodo)
        except ErrorArchivo:
            raise ErrorEjecucion(
                "Error: modulo no encontrado: {}".format(ruta),
                nodo.linea, nodo.columna)
        nombre = nodo.alias or os.path.splitext(os.path.basename(ruta))[0]
        entorno.definir(nombre, modulo)
        if nodo.alias:
            return None
        # "importar "matematicas"" (sin alias) tambien deja accesibles sus
        # funciones en el ambito actual, estilo import *.
        for clave, valor in list(modulo.valores.items()):
            if isinstance(valor, (FuncionCodice, FuncionNativa, ClaseCodice)):
                entorno.definir(clave, valor)
        return None

    # ---- expresiones ----
    def _e_Numero(self, nodo, entorno):
        return nodo.valor

    def _e_Texto(self, nodo, entorno):
        return nodo.valor

    def _e_Logico(self, nodo, entorno):
        return nodo.valor

    def _e_Nulo(self, nodo, entorno):
        return None

    def _e_Interpolada(self, nodo, entorno):
        partes = []
        for tipo, contenido in nodo.partes:
            if tipo == "texto":
                partes.append(contenido)
            else:
                partes.append(texto(self.ejecutar(contenido, entorno)))
        return "".join(partes)

    def _e_Identificador(self, nodo, entorno):
        # Boolean literals true/false/null are not env variables
        if nodo.nombre == "true":
            return True
        if nodo.nombre == "false":
            return False
        if nodo.nombre == "null" or nodo.nombre == "nulo":
            return None
        error_original = None
        try:
            return entorno.obtener(nodo.nombre, nodo.linea, nodo.columna)
        except ErrorCodice as error:
            error_original = error
        # Metodos: "ancho" resuelve a self.ancho (y metodo de la clase).
        try:
            esto = entorno.obtener("esto", nodo.linea, nodo.columna)
        except ErrorCodice:
            esto = None
        if isinstance(esto, InstanciaCodice):
            if nodo.nombre in esto.atributos:
                return esto.atributos[nodo.nombre]
            metodo = esto.clase.buscar_metodo(nodo.nombre)
            if metodo is not None:
                return self._metodo_con_esto(metodo, esto)
            if nodo.nombre in esto.clase.atributos_clase:
                return esto.clase.atributos_clase[nodo.nombre]
        raise error_original

    def _e_ListaExpr(self, nodo, entorno):
        return [self.ejecutar(e, entorno) for e in nodo.elementos]

    def _e_Comprension(self, nodo, entorno):
        iterable = self.ejecutar(nodo.iterable, entorno)
        if isinstance(iterable, dict):
            iterable = list(iterable.keys())
        resultado = []
        for elemento in iterable:
            sub = Entorno(entorno)
            if len(nodo.variables) == 1:
                sub.definir(nodo.variables[0], elemento)
            else:
                if not isinstance(elemento, (list, tuple)) or len(elemento) != len(nodo.variables):
                    raise ErrorEjecucion("No se puede desempaquetar el elemento de la comprension")
                for nombre, valor in zip(nodo.variables, elemento):
                    sub.definir(nombre, valor)
            resultado.append(self.ejecutar(nodo.expresion, sub))
        return resultado

    def _e_DiccionarioExpr(self, nodo, entorno):
        return {self.ejecutar(k, entorno): self.ejecutar(v, entorno) for k, v in nodo.pares}

    def _e_Unario(self, nodo, entorno):
        valor = self.ejecutar(nodo.operando, entorno)
        if nodo.operador == "-":
            return -self._num(valor)
        if nodo.operador == "no":
            return not es_verdadero(valor)
        if nodo.operador == "todo":
            if not isinstance(valor, list):
                raise ErrorTipo("El operador 'todo' necesita una lista",
                                getattr(nodo, "linea", None),
                                getattr(nodo, "columna", None))
            return all(es_verdadero(elemento) for elemento in valor)
        raise ErrorEjecucion("Operador desconocido '{}'".format(nodo.operador))

    def _e_Binario(self, nodo, entorno):
        op = nodo.operador
        # cortocircuito (operadores logicos)
        if op in _OPS_LOGICOS:
            if op == "o":
                izquierdo = self.ejecutar(nodo.izquierdo, entorno)
                if es_verdadero(izquierdo):
                    return izquierdo
                return self.ejecutar(nodo.derecho, entorno)
            izquierdo = self.ejecutar(nodo.izquierdo, entorno)
            if op == "tampoco":
                derecho = self.ejecutar(nodo.derecho, entorno)
                return not (es_verdadero(izquierdo) or es_verdadero(derecho))
            if op == "entonces":
                if not es_verdadero(izquierdo):
                    return True
                return es_verdadero(self.ejecutar(nodo.derecho, entorno))
            # "y" / "tambien"
            if not es_verdadero(izquierdo):
                return izquierdo
            return self.ejecutar(nodo.derecho, entorno)
        izquierdo = self.ejecutar(nodo.izquierdo, entorno)
        derecho = self.ejecutar(nodo.derecho, entorno)
        return self._operar(izquierdo, op, derecho, nodo)

    def _operar(self, izquierdo, op, derecho, nodo=None):
        # Camino rapido para enteros (el caso mas frecuente en bucles)
        if type(izquierdo) is int and type(derecho) is int:
            if op == "+":
                return izquierdo + derecho
            if op == "-":
                return izquierdo - derecho
            if op == "*":
                return izquierdo * derecho
            if op == "<":
                return izquierdo < derecho
            if op == ">":
                return izquierdo > derecho
            if op == "<=":
                return izquierdo <= derecho
            if op == ">=":
                return izquierdo >= derecho
            if op == "==":
                return izquierdo == derecho
            if op == "!=":
                return izquierdo != derecho
        linea = getattr(nodo, "linea", None)
        col = getattr(nodo, "columna", None)
        if op == "+":
            if isinstance(izquierdo, dict) and isinstance(derecho, dict):
                return {**izquierdo, **derecho}
            if isinstance(izquierdo, (int, float)) and not isinstance(izquierdo, bool) and \
               isinstance(derecho, (int, float)) and not isinstance(derecho, bool):
                return izquierdo + derecho
            if isinstance(izquierdo, str) and isinstance(derecho, str):
                return izquierdo + derecho
            if isinstance(izquierdo, str) and isinstance(derecho, (int, float)) and not isinstance(derecho, bool):
                return izquierdo + _texto_numero(derecho)
            if isinstance(derecho, str) and isinstance(izquierdo, (int, float)) and not isinstance(izquierdo, bool):
                return _texto_numero(izquierdo) + derecho
            if isinstance(izquierdo, list) and isinstance(derecho, list):
                return izquierdo + derecho
            raise ErrorTipo("No se pueden sumar {} y {}".format(
                tipo_nombre(izquierdo), tipo_nombre(derecho)), linea, col)
        if op == "-" and isinstance(izquierdo, dict) and isinstance(derecho, dict):
            resultado = dict(izquierdo)
            for clave in derecho:
                resultado.pop(clave, None)
            return resultado
        if op == "-":
            return self._num(izquierdo) - self._num(derecho)
        if op == "*":
            if isinstance(izquierdo, str) and isinstance(derecho, int):
                return izquierdo * derecho
            if isinstance(izquierdo, int) and isinstance(derecho, str):
                return derecho * izquierdo
            if isinstance(izquierdo, list) and isinstance(derecho, int):
                return izquierdo * derecho
            return self._num(izquierdo) * self._num(derecho)
        if op == "/":
            d = self._num(derecho)
            if d == 0:
                raise ErrorEjecucion("Division entre cero", linea, col)
            return self._num(izquierdo) / d
        if op == "div":
            a, d = self._num(izquierdo), self._num(derecho)
            if d == 0:
                raise ErrorEjecucion("Division entre cero", linea, col)
            q = int(a / d)
            if isinstance(a, float) or isinstance(d, float):
                return float(q)
            return q
        if op == "mod":
            a, d = self._num(izquierdo), self._num(derecho)
            if d == 0:
                raise ErrorEjecucion("Division entre cero", linea, col)
            q = int(a / d) if (a >= 0) == (d >= 0) or (a / d) == int(a / d) else int(a / d) - 1
            # modulo con signo del divisor (como % en Python)
            q = int(math.floor(a / d))
            return a - q * d
        if op == "%":
            return self._operar(izquierdo, "mod", derecho, nodo)
        if op == "^":
            try:
                return self._num(izquierdo) ** self._num(derecho)
            except (ValueError, OverflowError):
                raise ErrorEjecucion("Potencia no valida", linea, col)
        if op in ("==", "!="):
            igual = self._iguales(izquierdo, derecho)
            return igual if op == "==" else not igual
        if op in ("<", "<=", ">", ">="):
            return self._comparar(izquierdo, op, derecho, linea, col)
        if op == "en":
            return self._contiene(derecho, izquierdo, linea, col)
        raise ErrorEjecucion("Operador desconocido '{}'".format(op), linea, col)

    def _iguales(self, a, b):
        if isinstance(a, bool) or isinstance(b, bool):
            return a is b or a == b
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return a == b
        if type(a) is not type(b) and not (
            isinstance(a, (int, float)) and isinstance(b, (int, float))):
            if a is None or b is None:
                return a is b
            return False
        return a == b

    def _comparar(self, a, op, b, linea, col):
        try:
            if op == "<":
                return a < b
            if op == "<=":
                return a <= b
            if op == ">":
                return a > b
            if op == ">=":
                return a >= b
        except TypeError:
            raise ErrorTipo(
                "No se pueden comparar {} y {}".format(tipo_nombre(a), tipo_nombre(b)),
                linea, col)
        raise ErrorEjecucion("Comparador desconocido '{}'".format(op), linea, col)

    def _contiene(self, contenedor, elemento, linea, col):
        if isinstance(contenedor, str):
            return texto(elemento) in contenedor
        if isinstance(contenedor, list):
            # Camino rapido nativo (la semantica de == coincide con _iguales
            # para todos los tipos del lenguaje salvo casos exoticos como NaN)
            return elemento in contenedor
        if isinstance(contenedor, dict):
            return elemento in contenedor
        raise ErrorTipo("'en' no se puede usar con {}".format(tipo_nombre(contenedor)),
                        linea, col)

    def _e_Llamada(self, nodo, entorno):
        # Detecta llamada de metodo: "objeto.metodo(...)"
        # nodo.funcion es un Atributo con: objeto = nodo.funcion.objeto, nombre = nodo.funcion.nombre
        if isinstance(nodo.funcion, Atributo):
            objeto_nodo = nodo.funcion.objeto
            metodo_nombre = nodo.funcion.nombre
            
            # Evalua el objeto
            objeto = self.ejecutar(objeto_nodo, entorno)
            


            # Caso 2: Metodo de clase (InstanciaCodice)
            if isinstance(objeto, InstanciaCodice):
                metodo = objeto.clase.buscar_metodo(metodo_nombre)
                if metodo is not None:
                    argumentos_evaluados = self._evaluar_argumentos(nodo.argumentos, entorno)
                    return self._llamar_funcion(metodo, argumentos_evaluados, nodo, esto=objeto)

            # Caso 3: Metodo de lista (incluye metodos funcionales y no funcionales)
            if isinstance(objeto, list) and metodo_nombre in METODOS_LISTA:
                argumentos_evaluados = self._evaluar_argumentos(nodo.argumentos, entorno)
                valores = [v for _, v in argumentos_evaluados]
                if metodo_nombre in METODOS_FUNCIONALES:
                    return self._metodo_funcional(metodo_nombre, objeto, valores)
                return METODOS_LISTA[metodo_nombre](objeto, *valores)

            # Caso 4: Metodo de texto (solo str)
            if isinstance(objeto, str) and metodo_nombre in METODOS_TEXTO:
                argumentos_evaluados = self._evaluar_argumentos(nodo.argumentos, entorno)
                valores = [v for _, v in argumentos_evaluados]
                return self._metodo_texto(metodo_nombre, objeto, valores)

            # Caso 5: Metodo de diccionario (solo dict)
            if isinstance(objeto, dict) and metodo_nombre in METODOS_DICCIONARIO:
                argumentos_evaluados = self._evaluar_argumentos(nodo.argumentos, entorno)
                valores = [v for _, v in argumentos_evaluados]
                return self._metodo_diccionario(metodo_nombre, objeto, valores)

            # Caso 6: Metodo nativo (list, dict, string, etc)
            if hasattr(objeto, metodo_nombre):
                attr = getattr(objeto, metodo_nombre)
                if callable(attr):
                    argumentos_evaluados = self._evaluar_argumentos(nodo.argumentos, entorno)
                    valores = [v for _, v in argumentos_evaluados]
                    return attr(*valores)

            # Caso 7: Metodo de modulo
            if isinstance(objeto, ModuloCodice):
                if metodo_nombre in objeto.valores:
                    attr = objeto.valores[metodo_nombre]
                    argumentos_evaluados = self._evaluar_argumentos(nodo.argumentos, entorno)
                    return self._llamar_funcion(attr, argumentos_evaluados, nodo, objeto)

            if isinstance(objeto, ClaseCodice):
                metodo = objeto.buscar_metodo(metodo_nombre)
                if metodo is not None:
                    argumentos_evaluados = self._evaluar_argumentos(nodo.argumentos, entorno)
                    return self._llamar_funcion(metodo, argumentos_evaluados, nodo)
                if metodo_nombre in objeto.atributos:
                    valor = objeto.atributos[metodo_nombre]
                    if callable(valor):
                        argumentos_evaluados = self._evaluar_argumentos(nodo.argumentos, entorno)
                        return self._llamar_funcion(valor, argumentos_evaluados, nodo)
            raise ErrorTipo("No se puede llamar a '{}' de {}".format(metodo_nombre, tipo_nombre(objeto)),
                            nodo.linea, nodo.columna)
        
        # Caso normal: funcion es un identificador o expresion
        funcion = self.ejecutar(nodo.funcion, entorno)
        argumentos = self._evaluar_argumentos(nodo.argumentos, entorno)
        return self._llamar_funcion(funcion, argumentos, nodo)
    
    def _evaluar_argumentos(self, lista, entorno):
        resultado = []
        for nombre, expr in lista:
            resultado.append((nombre, self.ejecutar(expr, entorno)))
        return resultado

    def _llamar_funcion(self, funcion, argumentos, nodo=None, esto=None):
        if isinstance(funcion, MetodoLigado):
            valores = [v for _, v in argumentos]
            if funcion.nombre in METODOS_FUNCIONALES:
                return self._metodo_funcional(funcion.nombre, funcion.objeto, valores)
            try:
                return funcion.funcion(funcion.objeto, *valores)
            except (ErrorCodice, LanzarCodice, SenalRetorno, SenalRomper, SenalContinuar):
                raise
            except Exception as e:
                raise ErrorEjecucion(str(e), getattr(nodo, "linea", None),
                                     getattr(nodo, "columna", None))
        if isinstance(funcion, FuncionNativa):
            fn = funcion.funcion
            if isinstance(fn, _FuncionPerezosa):
                try:
                    fn = fn.resolver()
                except Exception as e:
                    raise ErrorEjecucion(
                        "No se pudo cargar '{}': {}".format(fn.nombre, e),
                        getattr(nodo, "linea", None), getattr(nodo, "columna", None))
                funcion.funcion = fn
            valores = [v for _, v in argumentos]
            posicionales = [v for n, v in argumentos if n is None]
            nombrados = {n: v for n, v in argumentos if n is not None}
            usar_nombrados = False
            if nombrados:
                try:
                    params = _FIRMAS_CACHE.get(funcion.funcion)
                    if params is None:
                        params = set(inspect.signature(funcion.funcion).parameters)
                        _FIRMAS_CACHE[funcion.funcion] = params
                    usar_nombrados = all(n in params for n in nombrados)
                except (TypeError, ValueError):
                    usar_nombrados = False
            try:
                if usar_nombrados:
                    return funcion.funcion(*posicionales, **nombrados)
                return funcion.funcion(*valores)
            except (ErrorCodice, LanzarCodice, SenalRetorno, SenalRomper, SenalContinuar, SystemExit):
                raise
            except Exception as e:
                raise ErrorEjecucion(str(e), getattr(nodo, "linea", None),
                                     getattr(nodo, "columna", None))
        if isinstance(funcion, FuncionCodice):
            declaracion = funcion.declaracion
            nuevo = Entorno(funcion.entorno)
            if esto is not None or declaracion.nombre is None or funcion.es_metodo:
                nuevo.definir("esto", esto)
            posicionales = [v for n, v in argumentos if n is None]
            nombrados = {n: v for n, v in argumentos if n is not None}
            parametros = declaracion.parametros
            i = 0
            for nombre, por_defecto in parametros:
                if nombre in nombrados:
                    nuevo.definir(nombre, nombrados.pop(nombre))
                elif i < len(posicionales):
                    nuevo.definir(nombre, posicionales[i])
                    i += 1
                elif por_defecto is not None:
                    valor_defecto = self.ejecutar(por_defecto, funcion.entorno)
                    if isinstance(valor_defecto, (list, dict)):
                        valor_defecto = copy.deepcopy(valor_defecto)
                    nuevo.definir(nombre, valor_defecto)
                else:
                    raise ErrorEjecucion(
                        "Falta el parametro '{}' en la funcion {}".format(
                            nombre, declaracion.nombre or "<anonima>"),
                        getattr(nodo, "linea", None), getattr(nodo, "columna", None))
            if nombrados:
                raise ErrorEjecucion(
                    "Parametro desconocido '{}'".format(list(nombrados)[0]),
                    getattr(nodo, "linea", None), getattr(nodo, "columna", None))
            if i < len(posicionales):
                raise ErrorEjecucion(
                    "Se recibieron mas parametros de los esperados",
                    getattr(nodo, "linea", None), getattr(nodo, "columna", None))
            try:
                self.ejecutar_bloque(declaracion.cuerpo, nuevo)
            except SenalRetorno as r:
                return r.valor
            except SenalRomper:
                raise ErrorEjecucion(
                    "'romper' solo puede usarse dentro de un bucle",
                    getattr(nodo, "linea", None), getattr(nodo, "columna", None))
            except SenalContinuar:
                raise ErrorEjecucion(
                    "'continuar' solo puede usarse dentro de un bucle",
                    getattr(nodo, "linea", None), getattr(nodo, "columna", None))
            return None
        if isinstance(funcion, ClaseCodice):
            return self._instanciar(funcion, [v for _, v in argumentos], nodo)
        if callable(funcion) and not isinstance(
                funcion, (str, bytes, int, float, bool, list, dict, tuple, type(None))):
            valores = [v for _, v in argumentos]
            try:
                return funcion(*valores)
            except (ErrorCodice, LanzarCodice, SenalRetorno, SenalRomper, SenalContinuar):
                raise
            except Exception as e:
                raise ErrorEjecucion(str(e), getattr(nodo, "linea", None),
                                     getattr(nodo, "columna", None))
        raise ErrorTipo("No se puede llamar a {}".format(tipo_nombre(funcion)),
                        getattr(nodo, "linea", None), getattr(nodo, "columna", None))

    def _e_Indice(self, nodo, entorno):
        objeto = self.ejecutar(nodo.objeto, entorno)
        indice = self.ejecutar(nodo.indice, entorno)
        return self._obtener_indice(objeto, indice, nodo)

    def _obtener_indice(self, objeto, indice, nodo=None):
        linea = getattr(nodo, "linea", None)
        col = getattr(nodo, "columna", None)
        if isinstance(objeto, list):
            i = int(self._num(indice))
            if i < 0:
                i += len(objeto)
            if i < 0 or i >= len(objeto):
                raise ErrorEjecucion("Indice fuera de rango", linea, col)
            return objeto[i]
        if isinstance(objeto, str):
            i = int(self._num(indice))
            if i < 0:
                i += len(objeto)
            if i < 0 or i >= len(objeto):
                raise ErrorEjecucion("Indice fuera de rango", linea, col)
            return objeto[i]
        if isinstance(objeto, dict):
            if indice not in objeto:
                raise ErrorEjecucion("La clave {} no existe".format(representar(indice)),
                                     linea, col)
            return objeto[indice]
        raise ErrorTipo("No se puede indexar {}".format(tipo_nombre(objeto)), linea, col)

    def _e_Rebanada(self, nodo, entorno):
        objeto = self.ejecutar(nodo.objeto, entorno)
        try:
            inicio = self._indice_rebanada(self.ejecutar(nodo.inicio, entorno), nodo) if nodo.inicio else None
            fin = self._indice_rebanada(self.ejecutar(nodo.fin, entorno), nodo) if nodo.fin else None
        except (TypeError, ValueError):
            raise ErrorEjecucion("Los indices de una rebanada deben ser numeros",
                                 nodo.linea, nodo.columna)
        if isinstance(objeto, (list, str)):
            return objeto[inicio:fin]
        raise ErrorTipo("No se puede rebanar {}".format(tipo_nombre(objeto)))

    def _indice_rebanada(self, valor, nodo):
        v = self._num(valor)
        if isinstance(v, float) and not v.is_integer():
            raise ErrorEjecucion(
                "Los indices de una rebanada deben ser enteros",
                nodo.linea, nodo.columna)
        return int(v)

    def _e_Atributo(self, nodo, entorno):
        objeto = self.ejecutar(nodo.objeto, entorno)
        nombre = nodo.nombre
        metodos_codice = getattr(objeto, "metodos_codice", None)
        if isinstance(metodos_codice, dict) and nombre in metodos_codice:
            return MetodoLigado(nombre, metodos_codice[nombre], objeto)
        if isinstance(objeto, InstanciaCodice):
            if nombre in objeto.atributos:
                return objeto.atributos[nombre]
            metodo = objeto.clase.buscar_metodo(nombre)
            if metodo is not None:
                return self._metodo_con_esto(metodo, objeto)
            raise ErrorEjecucion(
                "La instancia de {} no tiene el atributo '{}'".format(
                    objeto.clase.nombre, nombre),
                nodo.linea, nodo.columna)
        if isinstance(objeto, ClaseCodice):
            metodo = objeto.buscar_metodo(nombre)
            if metodo is not None:
                return metodo
            if nombre in objeto.atributos_clase:
                return objeto.atributos_clase[nombre]
            raise ErrorEjecucion("La clase {} no tiene '{}'".format(objeto.nombre, nombre),
                                 nodo.linea, nodo.columna)
        if isinstance(objeto, ModuloCodice):
            if nombre in objeto.valores:
                return objeto.valores[nombre]
            raise ErrorEjecucion("El modulo {} no tiene '{}'".format(objeto.nombre, nombre),
                                 nodo.linea, nodo.columna)
        if isinstance(objeto, list):
            if nombre in METODOS_LISTA:
                return MetodoLigado(nombre, METODOS_LISTA[nombre], objeto)
            raise ErrorEjecucion("Las listas no tienen '{}'".format(nombre),
                                 nodo.linea, nodo.columna)
        if isinstance(objeto, str):
            if nombre in METODOS_TEXTO:
                return MetodoLigado(nombre, METODOS_TEXTO[nombre], objeto)
            raise ErrorEjecucion("Los textos no tienen '{}'".format(nombre),
                                 nodo.linea, nodo.columna)
        if isinstance(objeto, dict):
            if nombre in METODOS_DICCIONARIO:
                return MetodoLigado(nombre, METODOS_DICCIONARIO[nombre], objeto)
            raise ErrorEjecucion("Los diccionarios no tienen '{}'".format(nombre),
                                 nodo.linea, nodo.columna)
        if isinstance(objeto, (int, float)) and not isinstance(objeto, bool):
            if nombre in METODOS_NUMERO:
                return MetodoLigado(nombre, METODOS_NUMERO[nombre], objeto)
            raise ErrorEjecucion("Los numeros no tienen '{}'".format(nombre),
                                 nodo.linea, nodo.columna)
        if isinstance(objeto, datetime.date):
            if nombre == "anio":
                return objeto.year
            if nombre == "mes":
                return objeto.month
            if nombre == "dia":
                return objeto.day
            if nombre == "hora":
                return getattr(objeto, "hour", 0)
            if nombre == "minuto":
                return getattr(objeto, "minute", 0)
            if nombre == "segundo":
                return getattr(objeto, "second", 0)
            if nombre in ("strftime", "formato"):
                return MetodoLigado(nombre, lambda f, fmt: f.strftime(fmt), objeto)
            raise ErrorEjecucion("Las fechas no tienen '{}'".format(nombre),
                                 nodo.linea, nodo.columna)
        # Objetos Python genéricos: acceso a atributos
        if hasattr(objeto, nombre):
            return getattr(objeto, nombre)
        raise ErrorTipo("{} no tiene atributos".format(tipo_nombre(objeto)),
                        nodo.linea, nodo.columna)

    def _metodo_con_esto(self, metodo, instancia):
        def invocar(*args):
            return self._llamar_funcion(metodo, [(None, a) for a in args],
                                        esto=instancia)
        return FuncionNativa(metodo.nombre, invocar)

    def _metodo_funcional(self, nombre, objeto, valores):
        """Metodos de lista que reciben funciones del lenguaje."""
        if nombre == "mapear":
            f = valores[0]
            return [self._llamar_funcion(f, [(None, x)]) for x in objeto]
        if nombre == "filtrar":
            f = valores[0]
            return [x for x in objeto if es_verdadero(self._llamar_funcion(f, [(None, x)]))]
        if nombre == "contar":
            f = valores[0]
            return sum(1 for x in objeto if es_verdadero(self._llamar_funcion(f, [(None, x)])))
        if nombre == "reducir":
            f = valores[0]
            if len(valores) > 1:
                acumulador = valores[1]
                for x in objeto:
                    acumulador = self._llamar_funcion(f, [(None, acumulador), (None, x)])
                return acumulador
            if not objeto:
                return None
            acumulador = objeto[0]
            for x in objeto[1:]:
                acumulador = self._llamar_funcion(f, [(None, acumulador), (None, x)])
            return acumulador
        if nombre == "rebanar":
            inicio = valores[0] if len(valores) > 0 else 0
            fin = valores[1] if len(valores) > 1 else None
            return objeto[inicio:fin]
        
        if nombre == "ordenar_por":
            f = valores[0]
            return sorted(objeto, key=lambda x: self._llamar_funcion(f, [(None, x)]))
        if nombre == "cada_uno":
            f = valores[0]
            for x in objeto:
                self._llamar_funcion(f, [(None, x)])
            return None
        if nombre == "agregar":
            objeto.append(valores[0])
            return None
        if nombre == "eliminar":
            if len(valores) > 0:
                elemento = valores[0]
                if elemento in objeto:
                    objeto.remove(elemento)
            return None
        raise ErrorEjecucion("Metodo funcional desconocido: " + nombre)

    def _metodo_texto(self, nombre, objeto, valores):
        """Metodos de texto (string) disponibles para el lenguaje."""
        if nombre == "mayusculas":
            return str(objeto).upper()
        if nombre == "minusculas":
            return str(objeto).lower()
        if nombre == "titulo":
            return str(objeto).title()
        if nombre == "capitalizar":
            return str(objeto).capitalize()
        if nombre == "largo":
            return len(str(objeto))
        if nombre == "longitud":
            return len(str(objeto))
        if nombre == "subtexto":
            a = int(valores[0]) if valores else 0
            b = int(valores[1]) if len(valores) > 1 and valores[1] is not None else None
            return str(objeto)[a:b]
        if nombre == "separar":
            sep = valores[0] if valores else None
            return str(objeto).split(sep) if sep is not None else str(objeto).split()
        if nombre == "reemplazar":
            return str(objeto).replace(valores[0], valores[1])
        if nombre == "contiene":
            return valores[0] in str(objeto)
        if nombre == "empieza_con":
            return str(objeto).startswith(valores[0])
        if nombre == "termina_con":
            return str(objeto).endswith(valores[0])
        if nombre == "indice":
            return str(objeto).find(valores[0])
        if nombre == "quitar_espacios":
            return str(objeto).strip()
        if nombre == "quitar_espacios_izquierda":
            return str(objeto).lstrip()
        if nombre == "quitar_espacios_derecha":
            return str(objeto).rstrip()
        if nombre == "repetir":
            return str(objeto) * int(valores[0])
        if nombre == "invertir":
            return str(objeto)[::-1]
        if nombre == "es_numerico":
            import re
            return bool(re.fullmatch(r"-?\d+(\.\d+)?", str(objeto).strip()))
        if nombre == "es_mayusculas":
            return str(objeto).isupper()
        if nombre == "es_minusculas":
            return str(objeto).islower()
        if nombre == "es_vacio":
            return len(str(objeto)) == 0
        if nombre == "es_espacio":
            return str(objeto).isspace()
        if nombre in METODOS_TEXTO:
            return METODOS_TEXTO[nombre](objeto, *valores)
        return str(objeto)
    
    def _metodo_diccionario(self, nombre, objeto, valores):
        """Metodos de diccionario disponibles para el lenguaje."""
        if nombre == "claves":
            return list(objeto.keys())
        if nombre == "valores":
            return list(objeto.values())
        if nombre == "largo":
            return len(objeto)
        if nombre == "longitud":
            return len(objeto)
        if nombre == "tiene":
            return valores[0] in objeto
        if nombre == "combinar":
            return {**objeto, **dict(valores[0])}
        if nombre == "quitar":
            return objeto.pop(valores[0], None)
        if nombre == "limpiar":
            objeto.clear()
            return None
        if nombre == "copiar":
            return dict(objeto)
        if nombre == "fusionar":
            return {**dict(valores[0]), **objeto}
        if nombre in METODOS_DICCIONARIO:
            return METODOS_DICCIONARIO[nombre](objeto, *valores)
        return objeto
    
    # ---- modulos ----    # ---- modulos ----    # ---- modulos ----
    def _cargar_modulo(self, ruta, nodo=None):
        ruta_normalizada = ruta if os.path.isabs(ruta) else ruta.replace("\\", "/")
        candidatos = []
        base = self.carpeta_base()
        if os.path.isabs(ruta_normalizada):
            candidatos.append(ruta_normalizada)
        else:
            if self.ruta_script:
                candidatos.append(os.path.join(os.path.dirname(os.path.abspath(self.ruta_script)), ruta_normalizada))
            candidatos.append(os.path.join(base, ruta_normalizada))
            candidatos.append(os.path.join(self.carpeta_librerias(), ruta_normalizada))
            candidatos.append(os.path.join(os.getcwd(), ruta_normalizada))
        if not os.path.splitext(ruta_normalizada)[1]:
            candidatos = [c + ".codice" for c in candidatos]
        ruta_final = None
        for c in candidatos:
            if os.path.isfile(c):
                ruta_final = os.path.abspath(c)
                break
        if ruta_final is None:
            raise ErrorArchivo(ruta)
        if ruta_final in self.cache_modulos:
            return self.cache_modulos[ruta_final]
        try:
            with open(ruta_final, "r", encoding="utf-8") as f:
                codigo = f.read()
        except OSError as e:
            raise ErrorEjecucion("No se pudo leer '{}': {}".format(ruta_final, e))
        from interprete.parser import parsear
        try:
            sentencias = parsear(codigo)
        except ErrorCodice as e:
            raise ErrorEjecucion(
                "Error en el modulo '{}': {}".format(os.path.basename(ruta_final), e.texto()))
        # El modulo solo ve las builtins, no las variables del importador,
        # y se registra en la cache ANTES de ejecutarse (imports circulares).
        entorno_modulo = Entorno(self._entorno_builtins)
        entorno_modulo.definir_si_falta = True
        modulo = ModuloCodice(os.path.splitext(os.path.basename(ruta_final))[0],
                              entorno_modulo)
        self.cache_modulos[ruta_final] = modulo
        try:
            self.ejecutar_bloque(sentencias, entorno_modulo)
        except LanzarCodice:
            del self.cache_modulos[ruta_final]
            raise
        except ErrorCodice:
            del self.cache_modulos[ruta_final]
            raise
        return modulo

    def cerrar(self):
        """Libera recursos del interprete y elimina la referencia global."""
        global _interprete_actual
        _interprete_actual = None

def texto(valor):
    """Conversion a texto para mostrar (las cadenas van sin comillas)."""
    return representar(valor)
