# -*- coding: utf-8 -*-
"""Auditoria del lenguaje Codice: sintaxis, bucles, errores y librerias.

Ejecutar:  python3 pruebas/auditoria_codice.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from interprete.nucleo import ejecutar_codigo  # noqa: E402
from interprete.errores import ErrorCodice  # noqa: E402

FALLADOS = 0
TOTAL = 0


def valor(codigo):
    return ejecutar_codigo(codigo)


def comprobar(nombre, codigo, esperado):
    global FALLADOS, TOTAL
    TOTAL += 1
    try:
        resultado = valor(codigo)
    except Exception as e:  # noqa: BLE001
        FALLADOS += 1
        print("FALLO {}: excepcion {}".format(nombre, e))
        return
    if resultado != esperado:
        FALLADOS += 1
        print("FALLO {}: esperaba {!r}, obtuvo {!r}".format(nombre, esperado, resultado))


def comprobar_texto(nombre, codigo, esperado):
    global FALLADOS, TOTAL
    TOTAL += 1
    try:
        resultado = str(valor(codigo))
    except Exception as e:  # noqa: BLE001
        FALLADOS += 1
        print("FALLO {}: excepcion {}".format(nombre, e))
        return
    if resultado != esperado:
        FALLADOS += 1
        print("FALLO {}: esperaba {!r}, obtuvo {!r}".format(nombre, esperado, resultado))


def comprobar_error(nombre, codigo, fragmento):
    global FALLADOS, TOTAL
    TOTAL += 1
    try:
        valor(codigo)
    except ErrorCodice as e:
        if fragmento.lower() not in str(e.mensaje).lower():
            FALLADOS += 1
            print("FALLO {}: mensaje {!r} no contiene {!r}".format(nombre, e.mensaje, fragmento))
        return
    except Exception as e:  # noqa: BLE001
        FALLADOS += 1
        print("FALLO {}: excepcion inesperada {}".format(nombre, e))
        return
    FALLADOS += 1
    print("FALLO {}: no lanzo error".format(nombre))


# ---------------------------------------------------------------- sintaxis
comprobar("suma", "1 + 2", 3)
comprobar("resta", "10 - 4", 6)
comprobar("multiplicacion", "3 * 4", 12)
comprobar("division", "10 / 4", 2.5)
comprobar("division_entera", "10 div 3", 3)
comprobar("modulo", "10 mod 3", 1)
comprobar("potencia", "2 ^ 10", 1024)
comprobar("precedencia", "2 + 3 * 4", 14)
comprobar("parentesis", "(2 + 3) * 4", 20)
comprobar("negativo", "-5 + 2", -3)
comprobar("decimal", "1.5 + 2.5", 4.0)
comprobar("comparacion_mayor", "5 > 3", True)
comprobar("comparacion_menor", "2 < 1", False)
comprobar("comparacion_igual", "4 == 4", True)
comprobar("comparacion_distinto", "4 != 4", False)
comprobar("logico_y", "verdadero y falso", False)
comprobar("logico_o", "falso o verdadero", True)
comprobar("logico_no", "no verdadero", False)
comprobar("logico_tambien", "verdadero tambien verdadero", True)
comprobar("logico_tampoco", "falso tampoco falso", True)
comprobar("logico_entonces", "falso entonces falso", True)
comprobar("logico_todo", "todo [verdadero, verdadero]", True)
comprobar("logico_todo_falso", "todo [verdadero, falso]", False)
comprobar("logico_todo_vacio", "todo []", True)
comprobar("en_lista", "3 en [1, 2, 3]", True)
comprobar("en_texto", '"ola" en "hola"', True)
comprobar("no_en_lista", "5 en [1, 2, 3]", False)

# ---------------------------------------------------------------- variables
comprobar("variable", "variable x = 7\nx", 7)
comprobar("reasignar", "variable x = 1\nx = 2\nx", 2)
comprobar("texto", 'variable t = "hola"\nt', "hola")
comprobar("concatenar", '"hola" + " " + "mundo"', "hola mundo")
comprobar("interpolar", 'variable n = "Codice"\n"hola {n}"', "hola Codice")
comprobar("booleanos", "verdadero", True)
comprobar("nulo", "nulo", None)

# ---------------------------------------------------------------- listas
comprobar("lista", "[1, 2, 3]", [1, 2, 3])
comprobar("lista_vacia", "longitud([])", 0)
comprobar("agregar", "variable l = []\nl.agregar(1)\nl", [1])
comprobar("lista_suma", "[1, 2] + [3]", [1, 2, 3])
comprobar("lista_indice", "[10, 20, 30][1]", 20)
comprobar("lista_repetir", "[1] * 3", [1, 1, 1])
comprobar("texto_repetir", '"ab" * 3', "ababab")

# ---------------------------------------------------------------- diccionarios
comprobar("diccionario", 'variable d = {"a": 1}\nd["a"]', 1)
comprobar("diccionario_claves", 'variable d = {"a": 1, "b": 2}\nlongitud(d.claves())', 2)
comprobar("diccionario_tiene", 'variable d = {"a": 1}\n"a" en d', True)

# ---------------------------------------------------------------- funciones
comprobar("funcion", "funcion doble(n)\n    retornar n * 2\nfin\ndoble(5)", 10)
comprobar("funcion_vacia", "funcion nada()\nfin\nnada()", None)
comprobar("funcion_varios", "funcion suma(a, b)\n    retornar a + b\nfin\nsuma(2, 3)", 5)
comprobar("recursividad", "funcion fact(n)\n    si n <= 1\n        retornar 1\n    fin\n    retornar n * fact(n - 1)\nfin\nfact(5)", 120)
comprobar("fibonacci", "funcion fib(n)\n    si n < 2\n        retornar n\n    fin\n    retornar fib(n - 1) + fib(n - 2)\nfin\nfib(10)", 55)

# ---------------------------------------------------------------- bucles
comprobar("mientras", "variable i = 0\nmientras i < 5\n    i = i + 1\nfin\ni", 5)
comprobar("para_cada", "variable s = 0\npara cada n en [1, 2, 3]\n    s = s + n\nfin\ns", 6)
comprobar("para_rango", "variable s = 0\npara cada n en rango(1, 5)\n    s = s + n\nfin\ns", 10)
comprobar("romper", "variable i = 0\nmientras verdadero\n    i = i + 1\n    si i == 3\n        romper\n    fin\nfin\ni", 3)
comprobar("continuar", "variable s = 0\npara cada n en rango(1, 5)\n    si n == 2\n        continuar\n    fin\n    s = s + n\nfin\ns", 8)
comprobar("anidados", "variable s = 0\npara cada i en rango(1, 3)\n    para cada j en rango(1, 3)\n        s = s + 1\n    fin\nfin\ns", 4)
comprobar("suma_hasta", "variable i = 0\nvariable s = 0\nmientras i < 100\n    i = i + 1\n    s = s + i\nfin\ns", 5050)
comprobar("contar_pares", "variable c = 0\npara cada n en rango(1, 21)\n    si n mod 2 == 0\n        c = c + 1\n    fin\nfin\nc", 10)
comprobar("tabla_multiplicar", "funcion tabla(n)\n    variable r = []\n    para cada i en rango(1, 4)\n        r.agregar(n * i)\n    fin\n    retornar r\nfin\ntabla(3)", [3, 6, 9])
comprobar("recorrer_texto", 'variable c = 0\npara cada letra en "abcde"\n    c = c + 1\nfin\nc', 5)
comprobar("romper_anidado", "variable s = 0\npara cada i en rango(1, 5)\n    para cada j en rango(1, 5)\n        si j == 2\n            romper\n        fin\n        s = s + 1\n    fin\nfin\ns", 4)
comprobar("bucle_decremento", "variable i = 5\nmientras i > 0\n    i = i - 1\nfin\ni", 0)
comprobar("hacer_mientras", "variable i = 0\nmientras i < 1\n    i = i + 1\nfin\ni", 1)

# ---------------------------------------------------------------- errores
comprobar_error("var_no_declarada", "imprimir(z)", "no existe nada")
comprobar_error("division_cero", "1 / 0", "cero")
comprobar_error("modulo_cero", "1 mod 0", "cero")
comprobar_error("indice_fuera", "[1, 2][5]", "indice")
comprobar_error("clave_inexistente", 'variable d = {"a": 1}\nd["z"]', "clave")
comprobar_error("funcion_inexistente", "inventado()", "no existe nada")
comprobar_error("tipo_suma", '"a" + 1', "no se pueden sumar")
comprobar_error("fin_falta", "funcion f()\n    retornar 1", "fin")
comprobar_error("si_falta_fin", "si verdadero\n    imprimir(1)", "fin")
comprobar_error("modulo_inexistente", 'importar "no_existe"', "modulo")
comprobar_error("metodo_inexistente", 'variable t = "hola"\nt.inventado()', "tienen")

# ---------------------------------------------------------------- librerias
comprobar_texto("textos_titulo", 'importar "textos" como t\nt.titulo("hola mundo")', "Hola Mundo")
comprobar_texto("textos_limpiar", 'importar "textos" como t\nt.limpiar("  hola  ")', "hola")
comprobar("listas_max", 'importar "listas" como l\nl.maximo([3, 9, 2])', 9)
comprobar("listas_suma", 'importar "listas" como l\nl.suma([1, 2, 3])', 6)
comprobar("matematicas", 'importar "matematicas" como m\nm.cuadrado(3)', 9)
comprobar("json", 'importar "datos_json" como j\nj.codificar({"a": 1})', '{"a": 1}')
comprobar("fechas_formato", 'importar "fechas" como f\nlongitud(f.formatear(f.fecha_actual(), "%Y-%m-%d"))', 10)
comprobar("comandos_ruta", 'importar "comandos" como c\nes_carpeta(c.ruta())', True)
comprobar("compresion", 'importar "compresion" como z\nz.comprimir_zip([], "vacio.zip")\nz.contenido_zip("vacio.zip")', [])
comprobar("archivos", 'escribir_archivo("auditoria.txt", "hola")\nleer_archivo("auditoria.txt")', "hola")

# ---------------------------------------------------------------- varios
comprobar("operador_div_decimal", "7 div 2", 3)
comprobar("anidacion_listas", "[[1, 2], [3]][1][0]", 3)
comprobar("funcion_en_lista", "funcion f(x)\n    retornar x + 1\nfin\n[f(1), f(2)]", [2, 3])
comprobar("condicional_anidado", "variable x = 5\nvariable r = 0\nsi x < 3\n    r = 1\nsino si x < 10\n    r = 2\nsino\n    r = 3\nfin\nr", 2)
comprobar("negativos", "variable suma = 0\npara cada n en [-1, -2, 3]\n    suma = suma + n\nfin\nsuma", 0)
comprobar("texto_largo", 'longitud("abcdefghij")', 10)

# ---------------------------------------------------------------- tanda 2: bucles
comprobar("invertir_numero", "variable n = 12345\nvariable r = 0\nmientras n > 0\n    r = r * 10 + (n mod 10)\n    n = n div 10\nfin\nr", 54321)
comprobar("suma_digitos", "variable n = 987\nvariable s = 0\nmientras n > 0\n    s = s + (n mod 10)\n    n = n div 10\nfin\ns", 24)
comprobar("es_primo_bucle", "funcion primo(n)\n    si n < 2\n        retornar falso\n    fin\n    variable i = 2\n    mientras i * i <= n\n        si n mod i == 0\n            retornar falso\n        fin\n        i = i + 1\n    fin\n    retornar verdadero\nfin\nprimo(97)", True)
comprobar("fib_iterativo", "variable a = 0\nvariable b = 1\npara cada i en rango(1, 10)\n    variable t = a + b\n    a = b\n    b = t\nfin\nb", 55)
comprobar("potencia_bucle", "variable base = 2\nvariable exp = 8\nvariable r = 1\npara cada i en rango(1, exp + 1)\n    r = r * base\nfin\nr", 256)
comprobar("factorial_iterativo", "variable n = 6\nvariable r = 1\npara cada i en rango(1, n + 1)\n    r = r * i\nfin\nr", 720)
comprobar("maximo_bucle", "variable m = 0\npara cada n en [3, 7, 2, 9, 4]\n    si n > m\n        m = n\n    fin\nfin\nm", 9)
comprobar("busqueda", "funcion buscar(lista, x)\n    variable i = 0\n    mientras i < longitud(lista)\n        si lista[i] == x\n            retornar i\n        fin\n        i = i + 1\n    fin\n    retornar -1\nfin\nbuscar([5, 6, 7], 6)", 1)
comprobar("burbuja", "variable l = [5, 2, 9, 1]\npara cada i en rango(0, longitud(l))\n    para cada j en rango(0, longitud(l) - 1)\n        si l[j] > l[j + 1]\n            variable t = l[j]\n            l[j] = l[j + 1]\n            l[j + 1] = t\n        fin\n    fin\nfin\nl", [1, 2, 5, 9])
comprobar("contar_vocales", 'variable t = "programacion"\nvariable c = 0\npara cada letra en t\n    si letra en ["a", "e", "i", "o", "u"]\n        c = c + 1\n    fin\nfin\nc', 5)
comprobar("invertir_texto", 'variable t = "codigo"\nvariable r = ""\npara cada letra en t\n    r = letra + r\nfin\nr', "ogidoc")
comprobar("palindromo", 'funcion palindromo(t)\n    variable i = 0\n    variable j = longitud(t) - 1\n    mientras i < j\n        si t[i] != t[j]\n            retornar falso\n        fin\n        i = i + 1\n        j = j - 1\n    fin\n    retornar verdadero\nfin\npalindromo("reconocer")', True)
comprobar("frecuencias", "variable l = [1, 1, 2, 3, 3, 3]\nvariable d = {}\npara cada n en l\n    si n en d\n        d[n] = d[n] + 1\n    sino\n        d[n] = 1\n    fin\nfin\nd[3]", 3)
comprobar("rango_negativo", "variable s = 0\npara cada n en rango(5, 0)\n    s = s + n\nfin\ns", 15)
comprobar("anidar_dos_niveles", "variable c = 0\npara cada i en rango(1, 4)\n    para cada j en [10, 20]\n        c = c + i * j\n    fin\nfin\nc", 180)
comprobar("bucle_con_lista_objetivo", "variable l = []\nvariable i = 0\nmientras longitud(l) < 5\n    l.agregar(i)\n    i = i + 1\nfin\nl", [0, 1, 2, 3, 4])
comprobar("romper_en_lista", "variable r = 0\npara cada n en rango(1, 100)\n    si n > 5\n        romper\n    fin\n    r = r + n\nfin\nr", 15)

# ---------------------------------------------------------------- tanda 2: funciones y bloques
comprobar("valor_por_defecto", "funcion saludar(nombre = \"amigo\")\n    retornar \"hola \" + nombre\nfin\nsaludar()", "hola amigo")
comprobar("funcion_anonima", "variable f = funcion(x)\n    retornar x * 2\nfin\nf(4)", 8)
comprobar("intentar_atrapar", "funcion div(a, b)\n    intentar\n        retornar a / b\n    atrapar e\n        retornar -1\n    finalmente\n        imprimir(\"listo\")\n    fin\nfin\ndiv(1, 0)", -1)
comprobar("intentar_ok", "funcion div(a, b)\n    intentar\n        retornar a / b\n    atrapar e\n        retornar -1\n    fin\nend\n", None) if False else comprobar("intentar_ok", "funcion div(a, b)\n    intentar\n        retornar a / b\n    atrapar e\n        retornar -1\n    fin\nfin\ndiv(4, 2)", 2)
comprobar("lanzar_error", "variable r = \"\"\nintentar\n    lanzar \"fallo propio\"\natrapar e\n    r = e\nfin\nr", "fallo propio")
comprobar("clase_simple", "clase Punto\n    funcion inicializar(x, y)\n        esto.x = x\n        esto.y = y\n    fin\n    funcion suma()\n        retornar esto.x + esto.y\n    fin\nfin\nvariable p = crear Punto(3, 4)\np.suma()", 7)
comprobar("diccionario_anidado", 'variable d = {"a": {"b": 5}}\nd["a"]["b"]', 5)
comprobar("lista_de_diccionarios", 'variable l = [{"n": 1}, {"n": 2}]\nl[1]["n"]', 2)

# ---------------------------------------------------------------- tanda 2: librerias
comprobar("base_de_datos", 'importar "base_de_datos" como bd\nvariable c = bd.en_memoria()\nbd.crear_tabla(c, "t", {"n": "INTEGER"})\nbd.insertar(c, "t", {"n": 5})\nvariable f = bd.seleccionar(c, "t")\nf[0]["n"]', 5)
comprobar("fechas_sumar", 'importar "fechas" como f\nvariable d = f.fecha(2026, 1, 31)\nvariable s = f.sumar(d, 1)\ns.mes', 2)
comprobar("listas_filtrar", 'importar "listas" como l\nl.filtrar([1, 2, 3, 4], funcion(x)\n    retornar x mod 2 == 0\nfin)', [2, 4])
comprobar("listas_mapear", 'importar "listas" como l\nl.mapear([1, 2, 3], funcion(x)\n    retornar x * 2\nfin)', [2, 4, 6])
comprobar("listas_ordenar", 'importar "listas" como l\nl.ordenar([3, 1, 2])', [1, 2, 3])
comprobar("textos_iniciales", 'importar "textos" como t\nt.iniciales("juan perez")', "JP")
comprobar("textos_contar", 'importar "textos" como t\nt.contar_ocurrencias("banana", "a")', 3)
comprobar("matematicas_primo", 'importar "matematicas" como m\nm.es_primo(7919)', True)
comprobar("matematicas_mcd", 'importar "matematicas" como m\nm.mcd(12, 18)', 6)
comprobar("archivos_lista", 'variable r = escribir_archivo("auditoria2.txt", "x")\nexiste_archivo("auditoria2.txt")', True)
comprobar("json_redondo", 'importar "datos_json" como j\nj.decodificar(j.codificar([1, 2]))', [1, 2])
comprobar("ia_analizar", 'importar "ia" como ia\nvariable r = ia.analizar("funcion f()\\n    retornar 1\\nfin")\nlongitud(r["funciones"])', 1)
comprobar("ia_informe", 'importar "ia" como ia\nlongitud(ia.informe("variable x = 1")) > 10', True)
comprobar("ia_clave_vacia", 'importar "ia" como ia\nia.clave() == ""', True)

# ---------------------------------------------------------------- tanda 2: errores
comprobar_error("romper_fuera", "romper", "bucle")
comprobar_error("retornar_fuera", "retornar 5", "funcion")
comprobar("indice_negativo", "[1, 2][-1]", 2)
comprobar_error("modulo_sin_funcion", 'importar "matematicas" como m\nm.inventado()', "inventado")
comprobar_error("json_invalido", 'importar "datos_json" como j\nj.decodificar("{")', "cadena sin cerrar")


def main():
    global FALLADOS, TOTAL
    print("\nResultado auditoria: {} pruebas, {} fallaron".format(TOTAL, FALLADOS))
    return 1 if FALLADOS else 0


if __name__ == "__main__":
    sys.exit(main())
