# -*- coding: utf-8 -*-
"""Analizador estatico de Codice: seguridad y calidad basica.

Devuelve una lista de avisos con linea, severidad, codigo y mensaje.
No reemplaza una revision manual ni una herramienta especializada, pero
sirve para detectar patrones peligrosos comuns en scripts y herramientas.
"""

import re

_PATRONES = [
    (r"(?<![\w.])(eval|exec|compile)\s*\(", "alta", "SEG-001",
     "Ejecucion dinamica de codigo. Solo usa datos de confianza."),
    (r"\bejecutar\s*\(", "media", "SEG-002",
     "ejecutar lanza comandos del sistema. Valida y evita datos externos."),
    (r"\b(subprocess|os\.system|os\.popen)\b", "media", "SEG-003",
     "Ejecucion de comandos del sistema."),
    (r"\b(pickle\.loads?|marshal\.loads?|yaml\.load)\b", "alta", "SEG-004",
     "Deserializacion insegura de datos que no son propios."),
    (r"\b(md5|sha1)\s*\(", "media", "CRI-001",
     "Hash debil. Usa sha256 o superior para seguridad."),
    (r"verify\s*=\s*False", "alta", "RED-001",
     "TLS sin verificar; la comunicacion puede ser interceptada."),
    (r"\b(clave|password|passwd|token|secreto|api[_-]?key)\b\s*=\s*['\"][^'\"]{4,}['\"]",
     "alta", "SEC-002",
     "Posible credencial codificada en el codigo. Usa variables de entorno."),
    (r"\b(random|aleatorio)\s*\(", "baja", "SEG-005",
     "Aleatorio no criptografico; para tokens/claves usa token_seguro."),
    (r"mientras\s+verdadero", "baja", "BUC-001",
     "Bucle infinito potencial. Asegura un 'romper' o una condicion de salida."),
]

_SQL = re.compile(r"\b(sql_ejecutar|sql_consultar|sql_muchos)\b")
_CONCAT = re.compile(r"(\+|\bformat\s*\(|\bmodo\s*formatting\b|%\s*\(|%\s*$)")


def analizar(codigo):
    """Analiza el texto fuente y devuelve un diccionario con avisos."""
    lineas = texto(codigo).splitlines()
    avisos = []
    vistas = set()

    def agregar(linea, severidad, codigo, mensaje):
        clave = (linea, codigo)
        if clave in vistas:
            return
        vistas.add(clave)
        avisos.append({
            "linea": linea,
            "severidad": severidad,
            "codigo": codigo,
            "mensaje": mensaje,
        })

    for numero, linea in enumerate(lineas, 1):
        for patron, severidad, codigo, mensaje in _PATRONES:
            if re.search(patron, linea, flags=re.IGNORECASE):
                agregar(numero, severidad, codigo, mensaje)
        if _SQL.search(linea) and _CONCAT.search(linea):
            agregar(numero, "media", "SEG-006",
                    "Posible inyeccion SQL: datos concatenados en la consulta.")

    altas = sum(1 for a in avisos if a["severidad"] == "alta")
    medias = sum(1 for a in avisos if a["severidad"] == "media")
    return {
        "lineas": len(lineas),
        "total": len(avisos),
        "altas": altas,
        "medias": medias,
        "bajas": len(avisos) - altas - medias,
        "avisos": avisos,
    }


def texto(valor):
    if valor is None:
        return ""
    if isinstance(valor, str):
        return valor
    return str(valor)
