# -*- coding: utf-8 -*-
"""Suite de pruebas automaticas del lenguaje Codice."""

import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from interprete import ejecutar_codigo as ejecutar_codigo, ErrorCodice  # noqa: E402

CASOS = []


def caso(nombre, codigo, esperado, argumentos=None):
    CASOS.append((nombre, codigo, esperado, argumentos))


# --- aritmetica y variables ---
caso("aritmetica", """
variable a = 10
variable b = 3
imprimir(a + b)
imprimir(a - b)
imprimir(a * b)
imprimir(a / b)
imprimir(a div b)
imprimir(a mod b)
imprimir(2 ^ 10)
imprimir(-5 + 3)
imprimir((1 + 2) * 3)
""", ["13", "7", "30", "3.333333333333", "3", "1", "1024", "-2", "9"])

caso("reasignacion", """
variable x = 1
x = x + 1
x = x * 10
imprimir(x)
""", ["20"])

caso("logicos", """
imprimir(verdadero y falso)
imprimir(verdadero o falso)
imprimir(no verdadero)
imprimir(1 < 2)
imprimir(2 >= 2)
imprimir(3 == 3)
imprimir(3 != 4)
imprimir("a" en "cadena")
imprimir(2 en [1, 2, 3])
""", ["falso", "verdadero", "falso", "verdadero", "verdadero", "verdadero", "verdadero",
      "verdadero", "verdadero"])

# --- cadenas ---
caso("cadenas", """
variable nombre = "Codice"
imprimir("Hola " + nombre)
imprimir(nombre.repetir(2))
imprimir(nombre.mayusculas())
imprimir(nombre.longitud())
imprimir("El total es {100 * 1.16} pesos")
imprimir("valor: {nombre}")
""", ["Hola Codice", "CodiceCodice", "CODICE", "6", "El total es 116 pesos", "valor: Codice"])

caso("rebanadas_texto", """
variable t = "abcdef"
imprimir(t[0])
imprimir(t[-1])
imprimir(t[1:4])
imprimir(t[2:])
imprimir(t.invertir())
""", ["a", "f", "bcd", "cdef", "fedcba"])

# --- listas y diccionarios ---
caso("listas", """
variable l = [3, 1, 2]
l.agregar(4)
imprimir(l)
imprimir(l.longitud())
imprimir(l.ordenar())
imprimir(l[0])
l[0] = 99
imprimir(l)
imprimir(l[1:3])
""", ["[3, 1, 2, 4]", "4", "nulo", "1", "[99, 2, 3, 4]", "[2, 3]"])

caso("diccionarios", """
variable d = {"a": 1, "b": 2}
imprimir(d["a"])
imprimir(d.claves())
imprimir(d.valores())
imprimir(d.tiene("b"))
d["c"] = 3
imprimir(d.largo())
imprimir(d)
""", ["1", '["a", "b"]', "[1, 2]", "verdadero", "3", '{"a": 1, "b": 2, "c": 3}'])

# --- control de flujo ---
caso("si_sino", """
variable x = 15
si x < 10
    imprimir("bajo")
sino si x < 20
    imprimir("medio")
sino
    imprimir("alto")
fin
""", ["medio"])

caso("mientras", """
variable i = 0
variable suma = 0
mientras i < 5
    suma = suma + i
    i = i + 1
fin
imprimir(suma)
""", ["10"])

caso("para_rango", """
variable total = 0
para i en rango(1, 6)
    total = total + i
fin
imprimir(total)
para j en rango(10, 0, -3)
    escribir(j, " ")
fin
escribir("\\n")
""", ["15", "10 7 4 1 "])

caso("para_cada", """
para cada x en ["a", "b", "c"]
    escribir(x, "-")
fin
escribir("\\n")
para cada clave en {"x": 1}
    imprimir(clave)
fin
""", ["a-b-c-", "x"])

caso("romper_continuar", """
variable i = 0
mientras verdadero
    i = i + 1
    si i == 3
        continuar
    fin
    si i > 5
        romper
    fin
    escribir(i, " ")
fin
escribir("\\n")
""", ["1 2 4 5 "])

# --- funciones ---
caso("funciones", """
funcion saludar(nombre, saludo = "Hola")
    retornar saludo + ", " + nombre
fin
imprimir(saludar("Ana"))
imprimir(saludar("Luis", saludo = "Buenos dias"))
imprimir(saludar(nombre = "Maria"))
""", ["Hola, Ana", "Buenos dias, Luis", "Hola, Maria"])

caso("recursividad", """
funcion fibonacci(n)
    si n < 2
        retornar n
    fin
    retornar fibonacci(n - 1) + fibonacci(n - 2)
fin
imprimir(fibonacci(15))
""", ["610"])

caso("funcion_anonima", """
variable por_dos = funcion(x)
    retornar x * 2
fin
imprimir(por_dos(21))
imprimir([1, 2, 3].mapear(por_dos))
""", ["42", "[2, 4, 6]"])

caso("metodos_lista", """
funcion es_par(x)
    retornar x mod 2 == 0
fin
funcion sumar(a, b)
    retornar a + b
fin
variable n = [1, 2, 3, 4, 5, 6]
imprimir(n.mapear(funcion(x) retornar x * x fin))
imprimir(n.filtrar(es_par))
imprimir(n.reducir(sumar))
imprimir(n.contar(es_par))
imprimir(n.reducir(sumar, 100))
""", ["[1, 4, 9, 16, 25, 36]", "[2, 4, 6]", "21", "3", "121"])

# --- clases ---
caso("clases", """
clase Persona
    variable contador = 0
    funcion inicializar(nombre, edad)
        esto.nombre = nombre
        esto.edad = edad
        Persona.contador = Persona.contador + 1
    fin
    funcion presentarse()
        retornar "Soy " + esto.nombre + " y tengo " + texto(esto.edad)
    fin
fin
variable a = crear Persona("Ana", 30)
variable b = crear Persona("Luis", 25)
imprimir(a.presentarse())
imprimir(b.presentarse())
imprimir(Persona.contador)
""", ["Soy Ana y tengo 30", "Soy Luis y tengo 25", "2"])

caso("herencia", """
clase Animal
    funcion inicializar(nombre)
        esto.nombre = nombre
    fin
    funcion sonido()
        retornar "..."
    fin
    funcion describir()
        retornar esto.nombre + " hace " + esto.sonido()
    fin
fin
clase Perro hereda Animal
    funcion sonido()
        retornar "guau"
    fin
fin
variable p = crear Perro("Rex")
imprimir(p.describir())
""", ["Rex hace guau"])

# --- excepciones ---
caso("excepciones", """
intentar
    variable x = 1 div 0
atrapar e
    imprimir("atrapado")
fin
intentar
    lanzar("personalizado")
atrapar e
    imprimir(e)
fin
intentar
    error("grave")
atrapar e
    imprimir("tipo:", e["tipo"])
fin
""", ["atrapado", "personalizado", "tipo: Error lanzado por el usuario"])

caso("finalmente", """
funcion probar()
    intentar
        retornar 1
    finalmente
        escribir("final ")
    fin
fin
imprimir(probar())
""", ["final 1"])

# --- modulos ---
caso("modulos", """
importar "matematicas" como mates
importar "textos" como textos
importar "finanzas" como finanzas
imprimir(mates.factorial(6))
imprimir(mates.es_primo(29))
imprimir(textos.contar_palabras("uno dos tres"))
imprimir(finanzas.precio_con_iva(200))
imprimir(finanzas.margen(100, 60))
""", ["720", "verdadero", "3", "232", "40"])

caso("modulo_fechas", """
importar "fechas" como fechas
variable f = fechas.fecha(2026, 11, 16)
imprimir(fechas.formatear(f, "%d/%m/%Y"))
imprimir(fechas.dia_de_la_semana(f))
imprimir(fechas.es_bisiesto(2028))
imprimir(fechas.dias_del_mes(2026, 2))
""", ["16/11/2026", "lunes", "verdadero", "28"])

caso("modulo_listas", """
importar "listas" como listas
imprimir(listas.grupos([1, 2, 3, 4, 5], 2))
imprimir(listas.combinaciones([1, 2, 3], 2))
imprimir(listas.frecuencias(["a", "b", "a"]))
""", ["[[1, 2], [3, 4], [5]]", "[[2, 3], [1, 3], [1, 2]]", '{"a": 2, "b": 1}'])

# --- funciones integradas ---
caso("builtins", """
imprimir(tipo(1))
imprimir(tipo("a"))
imprimir(tipo([1]))
imprimir(tipo(verdadero))
imprimir(texto(12.5))
imprimir(numero("42"))
imprimir(longitud("abc"))
imprimir(maximo(1, 5, 3))
imprimir(minimo([4, 2, 9]))
imprimir(absoluto(-7))
imprimir(redondear(3.14159, 2))
imprimir(raiz(144))
imprimir(aleatorio(1, 1))
imprimir(entero_aleatorio(5, 5))
""", ["numero", "texto", "lista", "logico", "12.5", "42", "3", "5", "2", "7",
      "3.14", "12", "1", "5"])

caso("archivos_json", """
variable ruta = "C:/Users/YazLyz/AppData/Local/hermes/cache/scratch/prueba_archivo.json"
escribir_archivo(ruta, '{"nombre": "Codice", "version": 1}')
imprimir(existe_archivo(ruta))
imprimir(json_decodificar(leer_archivo(ruta)))
variable datos = {"x": [1, 2, 3], "y": "texto"}
imprimir(datos["x"])
imprimir(json_codificar(datos))
eliminar_archivo(ruta)
imprimir(existe_archivo(ruta))
""", ["verdadero", '{"nombre": "Codice", "version": 1}', "[1, 2, 3]",
      '{"x": [1, 2, 3], "y": "texto"}', "falso"])

# --- argumentos ---
caso("argumentos", """
imprimir(argumentos)
imprimir(longitud(argumentos))
""", ['["uno", "dos"]', "2"], argumentos=["uno", "dos"])

# --- errores ---
caso("error_nombre", """
imprimir(variable_inexistente)
""", None)

caso("error_sintaxis", """
si 5 > 1
imprimir("sin fin")
""", None)

caso("error_tipo", """
imprimir(1 + "a")
""", None)

# --- calculos avanzados ---
caso("calculos", """
importar "calculos" como cal
imprimir(cal.media([1, 2, 3, 4]))
imprimir(cal.mediana([1, 2, 3, 4, 5]))
imprimir(cal.moda([1, 1, 2]))
imprimir(cal.varianza([1, 2, 3, 4], falso))
imprimir(cal.cuartiles([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))
imprimir(cal.correlacion([1, 2, 3], [2, 4, 6]))
variable r = cal.regresion_lineal([1, 2, 3], [2, 4, 6])
imprimir(r["pendiente"], r["ordenada"])
imprimir(cal.derivada(funcion(x) retornar x ^ 2 fin, 3))
imprimir(cal.integral_simpson(funcion(x) retornar x ^ 2 fin, 0, 3, 100))
imprimir(cal.raiz_ecuacion(funcion(x) retornar x ^ 2 - 2 fin, 0, 2))
imprimir(cal.matriz_determinante([[1, 2], [3, 4]]))
imprimir(cal.matriz_multiplicar([[1, 2], [3, 4]], [[5, 6], [7, 8]]))
imprimir(cal.matriz_inversa([[1, 2], [3, 4]]))
imprimir(cal.convertir(100, "km", "m"))
imprimir(cal.convertir(100, "c", "f"))
imprimir(cal.convertir(1, "kg", "libra"))
""", ["2.5", "3", "1", "1.666666666667", "[3.25, 5.5, 7.75]", "1", "2 0",
      "6.000000000013", "9", "1.41421353817", "-2", "[[19, 22], [43, 50]]",
      "[[-2, 1], [1.5, -0.5]]", "100000", "212", "2.204624420184"])

# --- bases de datos ---
caso("base_de_datos", """
importar "base_de_datos" como bd
variable conn = bd.en_memoria()
bd.crear_tabla(conn, "personas", {"id": "INTEGER PRIMARY KEY", "nombre": "TEXT", "edad": "INTEGER"})
bd.insertar(conn, "personas", {"nombre": "Ana", "edad": 30})
bd.insertar(conn, "personas", {"nombre": "Luis", "edad": 25})
imprimir(bd.contar(conn, "personas"))
imprimir(bd.tablas(conn))
imprimir(bd.consultar(conn, "SELECT nombre FROM personas ORDER BY edad DESC"))
imprimir(bd.ultimo_id(conn))
bd.actualizar(conn, "personas", {"edad": 26}, "nombre = ?", ["Luis"])
imprimir(bd.consultar(conn, "SELECT edad FROM personas WHERE nombre = ?", ["Luis"]))
bd.eliminar(conn, "personas", "nombre = ?", ["Ana"])
imprimir(bd.contar(conn, "personas"))
imprimir(bd.columnas(conn, "personas"))
bd.cerrar(conn)
""", ["2", '["personas"]', '[{"nombre": "Ana"}, {"nombre": "Luis"}]', "2",
      '[{"edad": 26}]', "1",
      '[{"nombre": "id", "tipo": "INTEGER", "obligatorio": falso, "primaria": verdadero}, '
      '{"nombre": "nombre", "tipo": "TEXT", "obligatorio": falso, "primaria": falso}, '
      '{"nombre": "edad", "tipo": "INTEGER", "obligatorio": falso, "primaria": falso}]'])

# --- reportes PDF y graficas ---
caso("reportes_pdf", """
importar "reportes_pdf" como rep
importar "graficas" como graf
variable ruta = "C:/Users/YazLyz/AppData/Local/hermes/cache/scratch/prueba_reporte.pdf"
variable pdf = rep.nuevo(ruta, "Prueba")
pdf.titulo("Titulo")
pdf.parrafo("Texto con acentos: ó, á, ñ.")
rep.tabla_encabezado(pdf, ["A", "B"], [["1", "2"]])
graf.barras(pdf, ["Ene", "Feb"], [10, 20], "Ventas")
pdf.saltar()
graf.lineas(pdf, ["A", "B"], [1, 3], "Tendencia")
pdf.saltar()
graf.pastel(pdf, ["X", "Y"], [10, 30], "Partes")
pdf.guardar()
imprimir(existe_archivo(ruta))
imprimir(tamano_archivo(ruta) > 100)
eliminar_archivo(ruta)
""", ["verdadero", "verdadero"])

# --- aplicaciones de escritorio ---
caso("escritorio", """
importar "escritorio" como esc
variable v = esc.aplicacion("Prueba", 400, 300)
esc.etiqueta(v, "Titulo")
variable campo = esc.campo(v, "texto")
esc.establecer(campo, "hola")
esc.etiqueta(v, "Ciudad:")
esc.campo(v)
esc.boton(v, "Aceptar", funcion() retornar nulo fin)
esc.barra(v, 100, 50)
esc.lista(v, ["a", "b"])
esc.tela(v, 200, 100, "blanco")
esc.cerrar(v)
imprimir("ventana creada y cerrada")
""", ["ventana creada y cerrada"])


def ejecutar():
    salida = []
    pasaron = 0
    fallaron = 0
    for nombre, codigo, esperado, argumentos in CASOS:
        buffer = []
        try:
            ejecutar_codigo(codigo, argumentos=argumentos,
                            salida=lambda t: buffer.append(t))
            obtenido = "".join(buffer)
            lineas = [l for l in obtenido.splitlines() if l != ""]
        except ErrorCodice as e:
            if esperado is None:
                pasaron += 1
                salida.append("OK   {:28s} (error esperado: {})".format(nombre, e.tipo))
            else:
                fallaron += 1
                salida.append("FALLO {:28s} error inesperado: {}".format(nombre, e.texto()))
            continue
        except Exception as e:
            fallaron += 1
            salida.append("FALLO {:28s} excepcion: {} {}".format(
                nombre, type(e).__name__, e))
            traceback.print_exc()
            continue
        if esperado is None:
            fallaron += 1
            salida.append("FALLO {:28s} se esperaba un error, se obtuvo: {!r}".format(
                nombre, lineas))
        elif lineas == esperado:
            pasaron += 1
            salida.append("OK   {:28s}".format(nombre))
        else:
            fallaron += 1
            salida.append("FALLO {:28s}\n   esperado: {!r}\n   obtenido: {!r}".format(
                nombre, esperado, lineas))
    salida.append("")
    salida.append("Resultado: {} pruebas, {} pasaron, {} fallaron".format(
        len(CASOS), pasaron, fallaron))
    return "\n".join(salida), fallaron


if __name__ == "__main__":
    texto, fallaron = ejecutar()
    print(texto)
    sys.exit(1 if fallaron else 0)
