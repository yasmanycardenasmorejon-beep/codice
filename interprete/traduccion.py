# Nucleo de conversion de Codice <-> Python.
# Esta modulo usa solo la biblioteca estandar de Python y se conecta con el
# interprete como una funcion nativa. La libreria publica "traduccion.codice"
# lo expone al lenguaje Codice.

import os
import re
import shutil


BINARY_EXTENSIONS = {
    "iso", "bin", "zip", "pdf", "png", "jpg", "jpeg", "gif", "mp3", "mp4",
    "exe", "dll", "so", "pyc", "class", "o", "a", "deb", "rpm",
}


def lenguaje(ruta):
    """Devuelve una etiqueta simple del lenguaje o formato de un archivo."""
    ext = os.path.splitext(os.path.basename(str(ruta)))[1].lower().lstrip(".")
    if ext in BINARY_EXTENSIONS:
        return "binario"
    if ext in {"codice", "coda"}:
        return "codice"
    if ext in {"py", "pyw", "python"}:
        return "python"
    if ext in {"txt", "md", "csv", "json", "xml", "html", "css"}:
        return "texto"
    # Lenguajes reconocidos para conservar el archivo sin convertir.
    if ext in {
        "js", "java", "c", "cpp", "cs", "php", "rb", "go", "rs", "sql", "sh",
    }:
        return ext
    return "texto"


def _sangria(n):
    return " " * (4 * max(0, int(n)))


def _codice_a_python_codigo(linea):
    codigo = linea
    for viejo, nuevo in (
        ("retornar", "return"),
        ("imprimir", "print"),
        ("escribir", "print"),
        ("crear ", ""),
        ("esto", "self"),
        ("nulo", "None"),
        ("verdadero", "True"),
        ("falso", "False"),
        ("mod", "%"),
        ("div", "//"),
        ("^", "**"),
        ("romper", "break"),
        ("continuar", "continue"),
        ("lanzar", "raise"),
        ("variable ", ""),
    ):
        codigo = codigo.replace(viejo, nuevo)
    codigo = re.sub(r"\btexto\b", "str", codigo)
    codigo = re.sub(r"\brango\b", "range", codigo)
    return codigo.strip()


def codice_a_python(texto):
    """Traduce un subconjunto de Codice a Python."""
    salida = []
    nivel = 0
    en_clase = False
    for linea in texto.splitlines():
        limpia = linea.strip()
        if not limpia:
            salida.append("")
            continue
        if limpia.startswith("#"):
            salida.append(_sangria(nivel) + limpia)
            continue
        if limpia == "fin":
            if nivel > 0:
                nivel -= 1
            if nivel == 0:
                en_clase = False
            continue
        if limpia.startswith("sino si "):
            salida.append("elif " + limpia[8:].strip() + ":")
            if nivel == 0:
                nivel = 1
            continue
        if limpia == "sino":
            salida.append("else:")
            if nivel == 0:
                nivel = 1
            continue
        if limpia == "atrapar":
            salida.append("except Exception:")
            continue
        if limpia.startswith("atrapar "):
            salida.append("except Exception as " + limpia[8:].strip() + ":")
            continue
        if limpia == "finalmente":
            salida.append("finally:")
            continue

        abre = False
        codigo = limpia
        if limpia.startswith("si "):
            codigo = "if " + limpia[3:] + ":"
            abre = True
        elif limpia.startswith("para cada "):
            codigo = "for " + limpia[10:].replace(" en ", " in ") + ":"
            abre = True
        elif limpia.startswith("para "):
            codigo = "for " + limpia[5:].replace(" en ", " in ") + ":"
            abre = True
        elif limpia.startswith("mientras "):
            codigo = "while " + limpia[9:] + ":"
            abre = True
        elif limpia.startswith("funcion "):
            resto = limpia[8:]
            pos = resto.find("(")
            if pos >= 0:
                nombre = resto[:pos]
                parametros = resto[pos:]
                if nombre == "inicializar":
                    nombre = "__init__"
                    if parametros == "()":
                        parametros = "(self)"
                    else:
                        parametros = "(self, " + parametros[1:]
                elif en_clase:
                    if parametros == "()":
                        parametros = "(self)"
                    else:
                        parametros = "(self, " + parametros[1:]
                codigo = "def " + nombre + parametros + ":"
            abre = True
        elif limpia.startswith("clase "):
            resto = limpia[6:]
            if " hereda " in resto:
                nombre, base = resto.split(" hereda ", 1)
                codigo = "class " + nombre.strip() + "(" + base.strip() + "):"
            else:
                codigo = "class " + resto.strip() + ":"
            en_clase = True
            abre = True
        elif limpia == "intentar":
            codigo = "try:"
            abre = True

        if abre:
            salida.append(_sangria(nivel) + _codice_a_python_codigo(codigo))
            nivel += 1
        else:
            # sin, si, final y excepto comparten el nivel del bloque padre.
            if limpia in {"sino", "finalmente"} or limpia.startswith("atrapar "):
                salida.append(_codice_a_python_codigo(codigo))
            else:
                salida.append(_sangria(nivel) + _codice_a_python_codigo(codigo))
    return "\n".join(salida)


def _python_a_codice_codigo(linea):
    codigo = linea
    for viejo, nuevo in (
        ("return", "retornar"),
        ("print", "imprimir"),
        ("self", "esto"),
        ("None", "nulo"),
        ("True", "verdadero"),
        ("False", "falso"),
        ("//", "div"),
        ("**", "^"),
        ("%", "mod"),
        ("raise", "lanzar"),
    ):
        codigo = codigo.replace(viejo, nuevo)
    codigo = re.sub(r"\b([A-Z][A-Za-z0-9_]*)\s*\(", r"crear \1(", codigo)
    codigo = re.sub(r"\brange\b", "rango", codigo)
    codigo = re.sub(r"\bstr\b", "texto", codigo)
    return codigo.strip()


def python_a_codice(texto):
    """Traduce un subconjunto de Python a Codice."""
    salida = []
    nivel = 0
    en_clase = False
    for linea in texto.splitlines():
        indent = len(linea) - len(linea.lstrip(" "))
        limpia = linea.strip()
        if not limpia:
            salida.append("")
            continue
        if limpia.startswith("#"):
            salida.append(_sangria(nivel) + limpia)
            continue

        es_siguiente_bloque = (
            limpia == "else:"
            or limpia.startswith("elif ")
            or limpia.startswith("except ")
            or limpia == "finally:"
        )
        if not es_siguiente_bloque:
            objetivo = indent // 4
            while nivel > objetivo:
                salida.append(_sangria(nivel - 1) + "fin")
                nivel -= 1
        if nivel == 0:
            en_clase = False

        abre = False
        codigo = limpia
        if limpia.startswith("class "):
            resto = limpia[6:].rstrip(":").strip()
            if "(" in resto:
                nombre, base = resto.split("(", 1)
                base = base.rstrip("):").strip()
                codigo = "clase " + nombre.strip() + " hereda " + base
            else:
                codigo = "clase " + resto
            en_clase = True
            abre = True
        elif limpia.startswith("def "):
            resto = limpia[4:].rstrip(":").strip()
            if en_clase:
                if "(" in resto:
                    nombre, parametros = resto.split("(", 1)
                    if parametros.endswith(")"):
                        parametros = parametros[:-1]
                    if parametros == "self":
                        parametros = ""
                    elif parametros.startswith("self, "):
                        parametros = parametros[6:]
                    elif parametros.startswith("self,"):
                        parametros = parametros[5:]
                    if nombre == "__init__":
                        nombre = "inicializar"
                    resto = nombre + "(" + parametros + ")"
                else:
                    if resto == "self":
                        resto = ""
                    elif resto.startswith("self, "):
                        resto = resto[6:]
            codigo = "funcion " + resto
            abre = True
        elif limpia == "else:":
            codigo = "sino"
        elif limpia.startswith("elif "):
            codigo = "sino si " + limpia[5:].rstrip(":").strip()
        elif limpia.startswith("if "):
            codigo = "si " + limpia[3:].rstrip(":").strip()
            abre = True
        elif limpia.startswith("for "):
            resto = limpia[4:].rstrip(":").strip()
            if " in " in resto:
                variable, iterable = resto.split(" in ", 1)
                codigo = "para cada " + variable.strip() + " en " + iterable.strip()
            abre = True
        elif limpia.startswith("while "):
            codigo = "mientras " + limpia[6:].rstrip(":").strip()
            abre = True
        elif limpia == "try:":
            codigo = "intentar"
            abre = True
        elif limpia == "finally:":
            codigo = "finalmente"
        elif limpia.startswith("except "):
            resto = limpia[7:].rstrip(":").strip()
            if resto == "Exception":
                codigo = "atrapar"
            elif resto.startswith("Exception as "):
                codigo = "atrapar " + resto[13:]
            else:
                codigo = "atrapar " + resto

        nivel_salida = max(0, nivel - 1) if (
            limpia in {"else:", "finally:"}
            or limpia.startswith("elif ")
            or limpia.startswith("except ")
        ) else nivel
        salida.append(_sangria(nivel_salida) + _python_a_codice_codigo(codigo))
        if abre:
            nivel += 1
    while nivel > 0:
        salida.append(_sangria(nivel - 1) + "fin")
        nivel -= 1
    return "\n".join(salida)


def traducir_texto(texto_, origen, destino):
    o = str(origen).lower()
    d = str(destino).lower()
    if o == d:
        return texto_
    if o == "codice" and d == "python":
        return codice_a_python(texto_)
    if o == "python" and d == "codice":
        return python_a_codice(texto_)
    raise ValueError("Conversion no soportada: " + o + " a " + d)


def convertir_archivo(origen, destino):
    origen = str(origen)
    destino = str(destino)
    if not os.path.isfile(origen):
        raise FileNotFoundError("No existe el archivo origen: " + origen)

    lang_origen = lenguaje(origen)
    lang_destino = lenguaje(destino)

    if "binario" in (lang_origen, lang_destino):
        shutil.copy2(origen, destino)
        return {
            "origen": origen,
            "destino": destino,
            "tipo": "binario",
            "convertido": False,
            "nota": "Archivo binario copiado sin conversion",
        }

    try:
        with open(origen, "r", encoding="utf-8") as archivo:
            texto = archivo.read()
        nuevo = traducir_texto(texto, lang_origen, lang_destino)
        carpeta = os.path.dirname(os.path.abspath(destino))
        if carpeta:
            os.makedirs(carpeta, exist_ok=True)
        with open(destino, "w", encoding="utf-8") as archivo:
            archivo.write(nuevo)
        return {
            "origen": origen,
            "destino": destino,
            "tipo": "texto",
            "convertido": True,
            "nota": "Convertido de " + lang_origen + " a " + lang_destino,
        }
    except Exception as error:
        shutil.copy2(origen, destino)
        return {
            "origen": origen,
            "destino": destino,
            "tipo": "binario",
            "convertido": False,
            "nota": "No se pudo convertir; se copio: " + str(error),
        }