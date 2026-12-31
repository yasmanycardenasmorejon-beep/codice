# -*- coding: utf-8 -*-
"""Suite de regresion de Codice: un test por cada bug confirmado en el analisis
de rendimiento/correccion del 2026-11-19. Ejecutar: python pruebas/regresion_codice.py
"""
import os
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from interprete.nucleo import ejecutar_codigo, ejecutar_comando_terminal
from interprete.errores import ErrorCodice
from interprete.interprete import Interprete
from interprete.lexer import Lexer
from interprete.parser import parsear

SCRATCH = tempfile.mkdtemp(prefix="codice_regresion_")
RESULTADOS = []


def salida_de(codigo):
    buffer = []
    ejecutar_codigo(codigo, salida=buffer.append)
    return "".join(buffer).strip()


def prueba(nombre, fn):
    print("... " + nombre, flush=True)
    try:
        detalle = fn()
        RESULTADOS.append((nombre, True, detalle or ""))
    except Exception as e:
        RESULTADOS.append((nombre, False, "{}: {}".format(type(e).__name__, str(e)[:120])))


def espera_error(nombre, codigo, fragmento):
    def fn():
        try:
            ejecutar_codigo(codigo, salida=lambda t: None)
        except ErrorCodice as e:
            if fragmento not in str(e.texto() if hasattr(e, "texto") else e):
                raise AssertionError("mensaje sin '{}': {}".format(fragmento, e))
            return "error esperado correcto"
        raise AssertionError("se esperaba ErrorCodice y no hubo error")
    prueba(nombre, fn)


# ---- C1: interpolaciones invalidas/vacias no deben matar el interprete ----
def t_interpolacion_vacia():
    r = salida_de('imprimir("hola {}")')
    assert r == "hola {}", r
    return r


def t_interpolacion_invalida():
    r = salida_de('imprimir("hola {x +}")')
    assert r == "hola {x +}", r
    return r


# ---- B7: coma decimal espanola ----
def t_numero_coma_decimal():
    r = salida_de('imprimir(numero("1,5"))')
    assert r == "1.5", r
    return r


def t_numero_miles():
    r = salida_de('imprimir(numero("1,234"))')
    assert r == "1234", r
    return r


# ---- C4: herencia de atributos (la subclase debe ganar) ----
def t_herencia_prioridad():
    r = salida_de(
        'clase Base\n variable x = 1\nfin\n'
        'clase Hija hereda Base\n variable x = 2\nfin\n'
        'variable h = crear Hija()\nimprimir(h.x)')
    assert r == "2", r
    return r


# ---- C5: mutables de clase no compartidos entre instancias ----
def t_mutables_instancia():
    r = salida_de(
        'clase Caja\n variable datos = []\nfin\n'
        'variable a = crear Caja()\nvariable b = crear Caja()\n'
        'a.datos.agregar(1)\nimprimir(b.datos)')
    assert r == "[]", r
    return r


# ---- B1: romper/continuar dentro de funcion no deben cruzar frames ----
espera_error("romper_en_funcion",
             'funcion f()\n romper\nfin\nvariable s = 0\n'
             'para i en rango(5)\n f()\n s = s + 1\nfin', "romper")
espera_error("continuar_en_funcion",
             'funcion f()\n continuar\nfin\nvariable s = 0\n'
             'para i en rango(5)\n f()\n s = s + 1\nfin', "continuar")


# ---- B8: rango invertido consistente entre para y para cada ----
def t_rango_invertido_para():
    r = salida_de('variable c = 0\npara i en rango(5, 0)\n c = c + 1\nfin\nimprimir(c)')
    assert r == "5", r
    return r


# ---- B9: transacciones SQL reales ----
def t_sql_deshacer():
    db = os.path.join(SCRATCH, "tx.db").replace("\\", "/")
    r = salida_de(
        'importar "base_de_datos" como bd\n'
        'variable c = bd.conectar("{}")\n'
        'bd.ejecutar_sql(c, "CREATE TABLE t (x INTEGER)")\n'
        'sql_comenzar(c)\n'
        'bd.ejecutar_sql(c, "INSERT INTO t VALUES (1)")\n'
        'sql_deshacer(c)\n'
        'variable filas = bd.consultar(c, "SELECT * FROM t")\n'
        'imprimir(longitud(filas))\n'
        'bd.cerrar(c)'.format(db))
    assert r == "0", r
    return r


# ---- B12: columnas de tablas con nombres legitimos con espacios ----
def t_sql_columnas_espacios():
    db = os.path.join(SCRATCH, "cols.db").replace("\\", "/")
    r = salida_de(
        'importar "base_de_datos" como bd\n'
        'variable c = bd.conectar("{}")\n'
        'bd.ejecutar_sql(c, "CREATE TABLE \\"mi tabla\\" (a INTEGER, b TEXT)")\n'
        'variable cols = bd.columnas(c, "mi tabla")\n'
        'imprimir(longitud(cols))\n'
        'bd.cerrar(c)'.format(db))
    assert r == "2", r
    return r


# ---- Librerias: recursion infinita por sombreado de builtins ----
def t_archivos_cambiar_carpeta():
    antes = os.getcwd()
    try:
        ejecutar_codigo('importar "archivos" como a\na.cambiar_carpeta(".")',
                        salida=lambda t: None)
    finally:
        os.chdir(antes)
    return "sin recursion"


def t_sistema_variables_entorno():
    r = salida_de('importar "sistema" como s\nimprimir(tipo(s.variables_entorno()))')
    assert r == "diccionario", r
    return r


def t_fechas_diciembre():
    r = salida_de('importar "fechas" como f\n'
                  'variable d = crear_fecha(2026, 12, 15)\n'
                  'imprimir(f.ultimo_dia_del_mes(d).dia)')
    assert r == "31", r
    return r


def t_pdf_reporte_tabla():
    ruta = os.path.join(SCRATCH, "tabla.pdf").replace("\\", "/")
    salida_de('importar "reportes_pdf" como r\n'
              'r.reporte_tabla("{}", "Prueba", ["a", "b"], [[1, 2], [3, 4]])'.format(ruta))
    assert os.path.isfile(ruta), "no se genero el pdf"
    return "pdf generado"


def t_covarianza_uno():
    r = salida_de('importar "calculos" como c\nimprimir(c.covarianza([1], [2]))')
    assert r == "0", r
    return r


# ---- C10: registro de paquetes corrupto no debe reventar ----
def t_registro_corrupto():
    import codice
    ruta = os.path.join(SCRATCH, "registro.json")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write('"solo un string"')
    original = codice.ruta_registro
    codice.ruta_registro = lambda: ruta
    try:
        datos = codice.cargar_registro()
        assert isinstance(datos, dict) and "paquetes" in datos, datos
    finally:
        codice.ruta_registro = original
    return "dict seguro"


# ---- C2: numeros invalidos dan error del lenguaje, no ValueError crudo ----
def t_lexer_5e():
    try:
        Lexer("5e").tokenizar()
    except ErrorCodice:
        return "error del lenguaje"
    raise AssertionError("se esperaba ErrorCodice")


def t_lexer_superindice():
    try:
        Lexer("\u00b2").tokenizar()
    except ErrorCodice:
        return "error del lenguaje"
    raise AssertionError("se esperaba ErrorCodice")


# ---- C3: continuacion de linea con CRLF no desfasa la numeracion ----
def t_crlf_lineas():
    tokens = Lexer("variable a = 1 \\\r\nvariable b = 2").tokenizar()
    b = [t for t in tokens if t.valor == "b"][0]
    assert b.linea == 2, "linea de b = {}".format(b.linea)
    return "linea 2 correcta"


# ---- C7: comparaciones encadenadas no deben dar resultados absurdos ----
def t_comparacion_encadenada():
    try:
        ejecutar_codigo("imprimir(3 < 2 < 1)", salida=lambda t: None)
    except ErrorCodice:
        return "error claro"
    raise AssertionError("3 < 2 < 1 fue aceptado")


# ---- C8: el REPL no debe confundir asignaciones con comandos ----
def t_repl_ruta_asignacion():
    interp = Interprete(salida=lambda t: None)
    escrito = []
    reconocido = ejecutar_comando_terminal("ruta = 5", interp, escrito.append, False)
    assert not reconocido, "se ejecuto como comando: {}".format(escrito)
    return "tratado como codigo"


# ---- C11: tokens sobrantes en la misma linea no se aceptan ----
def t_fin_sobrante():
    try:
        parsear("imprimir(1) fin")
    except ErrorCodice:
        return "error de sintaxis"
    raise AssertionError("se acepto 'fin' sobrante")


# ---- B4/B5/B6: modulos con estado vivo, aislados y sin crash circular ----
def _modulos_temporales():
    with open(os.path.join(SCRATCH, "mod_estado.codice"), "w", encoding="utf-8") as f:
        f.write("variable contador = 0\n"
                "funcion inc()\n contador = contador + 1\n retornar contador\nfin\n")
    with open(os.path.join(SCRATCH, "mod_fuga.codice"), "w", encoding="utf-8") as f:
        f.write("contador = 99\n")
    with open(os.path.join(SCRATCH, "circ_a.codice"), "w", encoding="utf-8") as f:
        f.write('importar "{}" como b\nvariable x = 1\n'.format(
            os.path.join(SCRATCH, "circ_b.codice").replace("\\", "/")))
    with open(os.path.join(SCRATCH, "circ_b.codice"), "w", encoding="utf-8") as f:
        f.write('importar "{}" como a\nvariable y = 2\n'.format(
            os.path.join(SCRATCH, "circ_a.codice").replace("\\", "/")))


def t_modulo_estado_vivo():
    _modulos_temporales()
    ruta = os.path.join(SCRATCH, "mod_estado.codice").replace("\\", "/")
    r = salida_de('importar "{}" como m\nm.inc()\nimprimir(m.contador)'.format(ruta))
    assert r == "1", r
    return r


def t_modulo_aislado():
    _modulos_temporales()
    ruta = os.path.join(SCRATCH, "mod_fuga.codice").replace("\\", "/")
    r = salida_de('variable contador = 0\nimportar "{}" como m\nimprimir(contador)'.format(ruta))
    assert r == "0", r
    return r


def t_import_circular():
    _modulos_temporales()
    ruta = os.path.join(SCRATCH, "circ_a.codice").replace("\\", "/")
    ejecutar_codigo('importar "{}" como a\nimprimir(a.x)'.format(ruta),
                    salida=lambda t: None)
    return "sin crash"


# ---- B10: rebanada con indice decimal da error del lenguaje ----
def t_rebanada_decimal():
    try:
        ejecutar_codigo("variable l = [1, 2, 3]\nimprimir(l[0.5:2])",
                        salida=lambda t: None)
    except ErrorCodice:
        return "error del lenguaje"
    raise AssertionError("se esperaba ErrorCodice")


# ---- B11: recursion profunda con mensaje amable ----
def t_recursion_300():
    r = salida_de('funcion cuenta(n)\n si n == 0\n  retornar 0\n fin\n'
                  ' retornar cuenta(n - 1)\nfin\nimprimir(cuenta(300))')
    assert r == "0", r
    return r


# ---- C9: el CLI imprime saltos de linea reales ----
def t_cli_saltos_linea():
    p = subprocess.run([sys.executable, os.path.join(RAIZ, "codice.py"),
                        "--analizar", "noexiste.codice"],
                       capture_output=True, text=True, timeout=60)
    salida = p.stdout + p.stderr
    assert "\\n" not in salida, "hay '\\n' literal: {}".format(salida[:100])
    assert salida.endswith("\n"), "sin salto final"
    return "saltos correctos"


# ---- R10: el REPL decide continuacion por profundidad, no reparseando ----
def t_repl_profundidad():
    from interprete.nucleo import _esta_incompleto
    assert _esta_incompleto("funcion f()"), "bloque abierto no detectado"
    assert _esta_incompleto("si x > 5"), "si abierto no detectado"
    assert not _esta_incompleto("funcion f()\n retornar 1\nfin"), "bloque cerrado marcado abierto"
    assert not _esta_incompleto("imprimir(1)"), "linea completa marcada abierta"
    assert _esta_incompleto('imprimir("hola'), "cadena sin cerrar no detectada"
    return "heuristica correcta"


# ---- R15: arranque sin tkinter/reportlab/urllib hasta que se usen ----
def t_arranque_ligero():
    codigo = (
        "import sys; sys.path.insert(0, r'{}'); "
        "from interprete.interprete import Interprete; "
        "i = Interprete(salida=lambda t: None); "
        "assert 'tkinter' not in sys.modules, 'tkinter cargado'; "
        "assert 'reportlab' not in sys.modules, 'reportlab cargado'; "
        "assert 'urllib.request' not in sys.modules, 'urllib cargado'; "
        "print('OK')"
    ).format(RAIZ)
    p = subprocess.run([sys.executable, "-c", codigo],
                       capture_output=True, text=True, timeout=60)
    assert p.stdout.strip() == "OK", p.stdout + p.stderr
    return "imports diferidos"


def main():
    prueba("interpolacion_vacia", t_interpolacion_vacia)
    prueba("interpolacion_invalida", t_interpolacion_invalida)
    prueba("numero_coma_decimal", t_numero_coma_decimal)
    prueba("numero_miles", t_numero_miles)
    prueba("herencia_prioridad", t_herencia_prioridad)
    prueba("mutables_instancia", t_mutables_instancia)
    prueba("rango_invertido_para", t_rango_invertido_para)
    prueba("sql_deshacer", t_sql_deshacer)
    prueba("sql_columnas_espacios", t_sql_columnas_espacios)
    prueba("archivos_cambiar_carpeta", t_archivos_cambiar_carpeta)
    prueba("sistema_variables_entorno", t_sistema_variables_entorno)
    prueba("fechas_diciembre", t_fechas_diciembre)
    prueba("pdf_reporte_tabla", t_pdf_reporte_tabla)
    prueba("covarianza_uno", t_covarianza_uno)
    prueba("registro_corrupto", t_registro_corrupto)
    prueba("lexer_5e", t_lexer_5e)
    prueba("lexer_superindice", t_lexer_superindice)
    prueba("crlf_lineas", t_crlf_lineas)
    prueba("comparacion_encadenada", t_comparacion_encadenada)
    prueba("repl_ruta_asignacion", t_repl_ruta_asignacion)
    prueba("fin_sobrante", t_fin_sobrante)
    prueba("modulo_estado_vivo", t_modulo_estado_vivo)
    prueba("modulo_aislado", t_modulo_aislado)
    prueba("import_circular", t_import_circular)
    prueba("rebanada_decimal", t_rebanada_decimal)
    prueba("recursion_300", t_recursion_300)
    prueba("cli_saltos_linea", t_cli_saltos_linea)
    prueba("repl_profundidad", t_repl_profundidad)
    prueba("arranque_ligero", t_arranque_ligero)

    pasaron = sum(1 for _, ok, _ in RESULTADOS if ok)
    for nombre, ok, detalle in RESULTADOS:
        print("{} {:32s} {}".format("OK  " if ok else "FALLO", nombre, detalle))
    print("\nResultado regresion: {} pruebas, {} pasaron, {} fallaron".format(
        len(RESULTADOS), pasaron, len(RESULTADOS) - pasaron))
    return 0 if pasaron == len(RESULTADOS) else 1


if __name__ == "__main__":
    sys.exit(main())
