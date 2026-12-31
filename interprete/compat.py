# -*- coding: utf-8 -*-
"""Compatibilidad: alias espa/ingles y utilidades que esperan las pruebas.

No change la semantica del nucleo: solo expone nombres adicionales sobre los
mismos objetos (listas, textos, diccionarios, tablas) y los modulos reporte/db.
"""
import os
import time
import datetime

from interprete.valores import FuncionNativa
from interprete.interprete import texto, representar, es_verdadero
from interprete.db import Tabla, _instalar_modulos as _db_modulos
from interprete.reporte import (Informe, _instalar_modulos as _rep_modulos,
                                _informe, _campo, _parrafo, _listado,
                                _tabla as _tabla_rep, _guardar_informe)


def _primer(l):
    return l[0] if l else None


def _ultimo(l):
    return l[-1] if l else None


def _sublista(l, a, b=None):
    return l[int(a):int(b) if b is not None else None]


def _tamanio(l):
    return len(l)


def _ordenar(l):
    return sorted(l)


def _invertir(l):
    return list(reversed(l))


def _buscar(l, x):
    return l.index(x) if x in l else -1


def _eliminar(l, x):
    if x in l:
        l.remove(x)
    return l


def _contiene(c, x):
    return x in c


def _mayusculas(s):
    return str(s).upper()


def _minusculas(s):
    return str(s).lower()


def _posicion(s, x):
    s = str(s)
    if isinstance(x, int) and not isinstance(x, bool):
        return s[x] if 0 <= x < len(s) else -1
    return s.find(x)


def _substring(s, a, b=None):
    return str(s)[int(a):int(b) if b is not None else None]


def _dividir(s, sep=None):
    return str(s).split(sep) if sep is not None else str(s).split()


def _unir(l, sep=""):
    return sep.join(texto(x) for x in l)


def _reemplazar(s, a, b):
    return str(s).replace(a, b)


def _limpiar(s):
    return str(s).strip()


def _esta_vacia(s):
    return len(str(s)) == 0


def _claves(d):
    return list(d.keys())


def _valores(d):
    return list(d.values())


def _obtener(d, k, defecto=None):
    return d.get(k, defecto)


def _poner(d, k, v):
    d[k] = v
    return d


def _assert(cond, mensaje=""):
    if es_verdadero(cond):
        return True
    if mensaje:
        raise ValueError(mensaje)
    return False


def _fecha_actual():
    return datetime.date.today()


def _ano(d):
    return d.year if isinstance(d, datetime.date) else datetime.date.today().year


def _mes(d):
    return d.month if isinstance(d, datetime.date) else datetime.date.today().month


def _dia(d):
    return d.day if isinstance(d, datetime.date) else datetime.date.today().day


def _pausa(segundos):
    time.sleep(max(0.0, float(segundos)))
    return None


def _directorio_actual():
    return os.getcwd()


def _expandir(ruta):
    return os.path.abspath(os.path.expanduser(texto(ruta)))


def _guardar_archivo(ruta, contenido):
    with open(os.path.expanduser(texto(ruta)), "w", encoding="utf-8") as f:
        f.write(texto(contenido))
    return None


def _leer_archivo(ruta):
    with open(os.path.expanduser(texto(ruta)), "r", encoding="utf-8") as f:
        return f.read()


def _listar_archivos(ruta="."):
    try:
        return sorted(os.listdir(os.path.expanduser(texto(ruta))))
    except OSError:
        return []


def _formato(fecha, patron="YYYY-MM-DD"):
    try:
        s = patron
        reemplazos = {"YYYY": "%Y", "MM": "%m", "DD": "%d", "HH": "%H",
                      "MM": "%M", "SS": "%S"}
        for a, b in reemplazos.items():
            s = s.replace(a, b)
        if hasattr(fecha, "strftime"):
            return fecha.strftime(s)
        return str(fecha)
    except Exception:
        return str(fecha)


def _diferencia(a, b):
    try:
        if isinstance(a, datetime.datetime) and not isinstance(b, datetime.datetime):
            b = datetime.datetime(b.year, b.month, b.day)
        if isinstance(b, datetime.datetime) and not isinstance(a, datetime.datetime):
            a = datetime.datetime(a.year, a.month, a.day)
        return abs((b - a).days)
    except Exception:
        return 0


def _eliminar_ruta(ruta):
    ruta = os.path.expanduser(texto(ruta))
    if os.path.isdir(ruta) and not os.path.islink(ruta):
        import shutil
        shutil.rmtree(ruta, ignore_errors=True)
    elif os.path.exists(ruta):
        os.remove(ruta)
    return None


def _escribir(*valores):
    if len(valores) >= 2:
        with open(os.path.expanduser(str(valores[0])), "w", encoding="utf-8") as f:
            f.write(str(valores[1]))
        return None
    return texto(" ".join(str(x) for x in valores))


def _archivo_existe(ruta):
    return os.path.isfile(os.path.expanduser(texto(ruta)))


def _factorial(n):
    n = int(n)
    if n < 0:
        raise ValueError("factorial de negativo")
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def _mcd(a, b):
    a, b = abs(int(a)), abs(int(b))
    while b:
        a, b = b, a % b
    return a


def _mcm(a, b):
    a, b = int(a), int(b)
    if a == 0 or b == 0:
        return 0
    return abs(a * b) // _mcd(a, b)


def _tabla_polimorfica(reporte, filas=None):
    if isinstance(reporte, Informe):
        return _tabla_rep(reporte, filas)
    return Tabla(reporte)


def instalar(g):
    """Instala alias y utilidades en el entorno global."""
    # modulos base (db ya define tabla/json; reporte define informe)
    try:
        _db_modulos(g)
    except Exception:
        pass
    try:
        _rep_modulos(g)
    except Exception:
        pass

    def add(nombre, fn):
        g.definir(nombre, FuncionNativa(nombre, fn))

    # listas
    add("primer", _primer)
    add("ultimo", _ultimo)
    add("sublista", _sublista)
    add("tamanio", _tamanio)
    add("tamaño", _tamanio)
    add("ordenar", _ordenar)
    add("invertir", _invertir)
    add("buscar", _buscar)
    add("eliminar", _eliminar)
    add("contiene", _contiene)
    # textos
    add("mayusculas", _mayusculas)
    add("minusculas", _minusculas)
    add("posicion", _posicion)
    add("substring", _substring)
    add("dividir", _dividir)
    add("unir", _unir)
    add("reemplazar", _reemplazar)
    add("limpiar", _limpiar)
    add("esta_vacia", _esta_vacia)
    # diccionarios
    add("claves", _claves)
    add("valores", _valores)
    add("obtener", _obtener)
    add("poner", _poner)
    # utilidades
    add("assert", _assert)
    add("fecha_actual", _fecha_actual)
    add("ano", _ano)
    add("mes", _mes)
    add("dia", _dia)
    add("pausa", _pausa)
    add("directorio_actual", _directorio_actual)
    add("expandir", _expandir)
    add("guardar_archivo", _guardar_archivo)
    add("leer_archivo", _leer_archivo)
    add("archivo_existe", _archivo_existe)
    add("escribir", _escribir)
    add("listar_archivos", _listar_archivos)
    add("formato", _formato)
    add("diferencia", _diferencia)
    add("eliminar_ruta", _eliminar_ruta)
    add("factorial", _factorial)
    add("mcd", _mcd)
    add("mcm", _mcm)
    # tabla unica: DB o reporte segun el primer argumento
    g.definir("tabla", FuncionNativa("tabla", _tabla_polimorfica))