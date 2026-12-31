# -*- coding: utf-8 -*-
"""Analizador sintactico (parser) del lenguaje Codice.

Genera un arbol de sintaxis abstracta (AST) a partir de los tokens.
Sintaxis de ejemplo:

    variable iva = 0.16
    funcion precio_con_iva(precio)
        retornar precio * (1 + iva)
    fin
    si precio_con_iva(100) > 100
        imprimir("Incluye IVA")
    fin
"""

from interprete.errores import ErrorCodice, ErrorSintactico
from interprete.lexer import Lexer, Token

# Conjuntos de palabras clave usados en el parser (constantes, no se
# reconstruyen en cada llamada).
_K_CIERRE = frozenset(("fin", "sino", "atrapar", "finalmente"))
_K_FIN = frozenset(("fin",))
_K_HEREDA = frozenset(("hereda",))
_K_FUNCION = frozenset(("funcion",))
_K_VARIABLE = frozenset(("variable",))
_K_SINO = frozenset(("sino",))
_K_SI = frozenset(("si",))
_K_CADA = frozenset(("cada",))
_K_COMO = frozenset(("como",))
_K_ATRAPAR = frozenset(("atrapar",))
_K_FINALMENTE = frozenset(("finalmente",))
_K_O = frozenset(("o",))
_K_ENTONCES = frozenset(("entonces", "tampoco"))
_K_Y = frozenset(("y", "tambien"))
_K_EN = frozenset(("en",))
_K_DIVMOD = frozenset(("div", "mod"))
_K_NO = frozenset(("no",))
_K_TODO = frozenset(("todo",))

# --- Nodos del arbol de sintaxis ---

class Nodo:
    def __init__(self, linea=1, columna=1):
        self.linea = linea
        self.columna = columna


class Numero(Nodo):
    def __init__(self, valor, linea, columna):
        super().__init__(linea, columna)
        self.valor = valor


class Texto(Nodo):
    def __init__(self, valor, linea, columna):
        super().__init__(linea, columna)
        self.valor = valor


class Logico(Nodo):
    def __init__(self, valor, linea, columna):
        super().__init__(linea, columna)
        self.valor = valor


class Nulo(Nodo):
    pass


class Interpolada(Nodo):
    def __init__(self, partes, linea, columna):
        super().__init__(linea, columna)
        self.partes = partes  # lista de ("texto", str) o ("expresion", nodo)


class Identificador(Nodo):
    def __init__(self, nombre, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre


class ListaExpr(Nodo):
    def __init__(self, elementos, linea, columna):
        super().__init__(linea, columna)
        self.elementos = elementos


class DiccionarioExpr(Nodo):
    def __init__(self, pares, linea, columna):
        super().__init__(linea, columna)
        self.pares = pares  # lista de (nodo_clave, nodo_valor)


class Unario(Nodo):
    def __init__(self, operador, operando, linea, columna):
        super().__init__(linea, columna)
        self.operador = operador
        self.operando = operando


class Binario(Nodo):
    def __init__(self, izquierdo, operador, derecho, linea, columna):
        super().__init__(linea, columna)
        self.izquierdo = izquierdo
        self.operador = operador
        self.derecho = derecho


class Llamada(Nodo):
    def __init__(self, funcion, argumentos, linea, columna):
        super().__init__(linea, columna)
        self.funcion = funcion
        self.argumentos = argumentos  # lista de (nombre_o_None, nodo)


class Indice(Nodo):
    def __init__(self, objeto, indice, linea, columna):
        super().__init__(linea, columna)
        self.objeto = objeto
        self.indice = indice


class Rebanada(Nodo):
    def __init__(self, objeto, inicio, fin, linea, columna):
        super().__init__(linea, columna)
        self.objeto = objeto
        self.inicio = inicio
        self.fin = fin


class Atributo(Nodo):
    def __init__(self, objeto, nombre, linea, columna):
        super().__init__(linea, columna)
        self.objeto = objeto
        self.nombre = nombre


class Funcion(Nodo):
    def __init__(self, nombre, parametros, cuerpo, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.parametros = parametros  # lista de (nombre, nodo_por_defecto_o_None)
        self.cuerpo = cuerpo


class Clase(Nodo):
    def __init__(self, nombre, base, metodos, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.base = base
        self.metodos = metodos  # lista de Funcion


class Instanciar(Nodo):
    def __init__(self, nombre, argumentos, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.argumentos = argumentos


class Si(Nodo):
    def __init__(self, condicion, entonces, sino, linea, columna):
        super().__init__(linea, columna)
        self.condicion = condicion
        self.entonces = entonces
        self.sino = sino  # lista de sentencias u otro nodo Si


class Mientras(Nodo):
    def __init__(self, condicion, cuerpo, linea, columna):
        super().__init__(linea, columna)
        self.condicion = condicion
        self.cuerpo = cuerpo


class Comprension(Nodo):
    def __init__(self, expresion, variables, iterable, linea, columna):
        super().__init__(linea, columna)
        self.expresion = expresion
        self.variables = variables
        self.iterable = iterable


class ParaCada(Nodo):
    def __init__(self, variable, iterable, cuerpo, linea, columna):
        super().__init__(linea, columna)
        self.variable = variable
        self.iterable = iterable
        self.cuerpo = cuerpo


class ParaRango(Nodo):
    def __init__(self, variable, inicio, fin, paso, cuerpo, linea, columna):
        super().__init__(linea, columna)
        self.variable = variable
        self.inicio = inicio
        self.fin = fin
        self.paso = paso
        self.cuerpo = cuerpo


class Retornar(Nodo):
    def __init__(self, valor, linea, columna):
        super().__init__(linea, columna)
        self.valor = valor


class Romper(Nodo):
    pass


class Continuar(Nodo):
    pass


class Importar(Nodo):
    def __init__(self, ruta, alias, linea, columna):
        super().__init__(linea, columna)
        self.ruta = ruta
        self.alias = alias


class Intentar(Nodo):
    def __init__(self, cuerpo, nombre_error, cuerpo_error, cuerpo_final, linea, columna):
        super().__init__(linea, columna)
        self.cuerpo = cuerpo
        self.nombre_error = nombre_error
        self.cuerpo_error = cuerpo_error
        self.cuerpo_final = cuerpo_final


class Lanzar(Nodo):
    def __init__(self, valor, linea, columna):
        super().__init__(linea, columna)
        self.valor = valor


class DeclaracionVariable(Nodo):
    def __init__(self, nombre, valor, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.valor = valor


class Asignacion(Nodo):
    def __init__(self, nombre, valor, linea, columna):
        super().__init__(linea, columna)
        self.nombre = nombre
        self.valor = valor


class AsignacionIndice(Nodo):
    def __init__(self, objeto, indice, valor, linea, columna):
        super().__init__(linea, columna)
        self.objeto = objeto
        self.indice = indice
        self.valor = valor


class AsignacionAtributo(Nodo):
    def __init__(self, objeto, nombre, valor, linea, columna):
        super().__init__(linea, columna)
        self.objeto = objeto
        self.nombre = nombre
        self.valor = valor


DETENER_BLOQUE = ("fin",)


class Parser:
    """Descenso recursivo con precedencia de operadores."""

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self._n = len(tokens)
        self._tok = tokens[0] if tokens else Token("FIN_ARCHIVO", None, 1, 1)

    # ---- utilidades ----
    def _actual(self):
        return self._tok

    def _ver(self, desplazamiento=0):
        if desplazamiento == 0:
            return self._tok
        i = self.pos + desplazamiento
        if i < self._n:
            return self.tokens[i]
        return self.tokens[-1]

    def _avanzar(self):
        t = self._tok
        if self.pos < self._n - 1:
            self.pos += 1
            self._tok = self.tokens[self.pos]
        return t

    def _es(self, tipo, valor=None, desplazamiento=0):
        t = self._tok if desplazamiento == 0 else self._ver(desplazamiento)
        if t.tipo != tipo:
            return False
        if valor is not None and t.valor != valor:
            return False
        return True

    def _es_palabra_clave(self, palabras, desplazamiento=0):
        t = self._tok if desplazamiento == 0 else self._ver(desplazamiento)
        return t.tipo == "PALABRA_CLAVE" and t.valor in palabras

    def _consumir(self, tipo, valor=None, mensaje=None):
        if not self._es(tipo, valor):
            t = self._actual()
            if mensaje is None:
                mensaje = "Se esperaba {} pero se encontro '{}'".format(
                    valor if valor else tipo, t.valor if t.valor is not None else "fin del archivo")
            raise ErrorSintactico(mensaje, t.linea, t.columna)
        return self._avanzar()

    NOMBRES_FLEXIBLES = ("y", "o", "div", "mod", "en")

    def _es_nombre(self, desplazamiento=0):
        t = self._ver(desplazamiento)
        if t.tipo == "IDENTIFICADOR":
            return True
        return t.tipo == "PALABRA_CLAVE" and t.valor in self.NOMBRES_FLEXIBLES

    def _consumir_nombre(self, mensaje="Se esperaba un nombre"):
        if not self._es_nombre():
            t = self._actual()
            raise ErrorSintactico(mensaje, t.linea, t.columna)
        return self._avanzar()

    def _saltar_lineas(self):
        while self._es("FIN_LINEA") or self._es("OPERADOR", ";"):
            self._avanzar()

    # ---- punto de entrada ----
    def parsear(self):
        sentencias = []
        self._saltar_lineas()
        while not self._es("FIN_ARCHIVO"):
            s = self._sentencia()
            if s is not None:
                sentencias.append(s)
            if self._es("FIN_LINEA") or self._es("OPERADOR", ";"):
                self._saltar_lineas()
            elif self._es("FIN_ARCHIVO"):
                break
            elif self._es_palabra_clave(_K_CIERRE):
                t = self._actual()
                raise ErrorSintactico(
                    "'{}' sobrante: no hay un bloque abierto".format(t.valor),
                    t.linea, t.columna)
            else:
                t = self._actual()
                raise ErrorSintactico(
                    "Se esperaba una nueva linea o 'fin', pero se encontro '{}'".format(
                        t.valor if t.valor is not None else "fin del archivo"),
                    t.linea, t.columna)
        return sentencias

    def _bloque(self, detener):
        sentencias = []
        self._saltar_lineas()
        while not self._es_palabra_clave(detener) and not self._es("FIN_ARCHIVO"):
            s = self._sentencia()
            if s is not None:
                sentencias.append(s)
            if self._es("FIN_LINEA") or self._es("OPERADOR", ";"):
                self._saltar_lineas()
            elif self._es_palabra_clave(detener) or self._es("FIN_ARCHIVO"):
                break
            elif self._es_palabra_clave(_K_CIERRE):
                break
            else:
                t = self._actual()
                if (t.tipo in ("IDENTIFICADOR", "NUMERO", "CADENA", "PALABRA_CLAVE")
                        or (t.tipo == "OPERADOR" and t.valor in ("-", "no"))):
                    # sentencia en la misma linea (por ejemplo, dentro de
                    # parentesis o llaves)
                    continue
                raise ErrorSintactico(
                    "Comando inesperado '{}'".format(
                        t.valor if t.valor is not None else "fin del archivo"),
                    t.linea, t.columna)
        return sentencias

    # ---- sentencias ----
    def _sentencia(self):
        if self._es("FIN_LINEA") or self._es("OPERADOR", ";"):
            self._saltar_lineas()
            return None
        t = self._actual()
        if t.tipo == "PALABRA_CLAVE":
            return self._sentencia_palabra_clave()
        return self._expresion()

    def _sentencia_palabra_clave(self):
        t = self._actual()
        v = t.valor
        if v == "variable":
            return self._declaracion_variable()
        if v == "funcion":
            if self._es_nombre(1):
                return self._declaracion_funcion()
            return self._expresion()
        if v == "clase":
            return self._declaracion_clase()
        if v == "si":
            return self._sentencia_si()
        if v == "mientras":
            return self._sentencia_mientras()
        if v == "para":
            return self._sentencia_para()
        if v == "retornar":
            return self._sentencia_retornar()
        if v == "romper":
            self._avanzar()
            return Romper(t.linea, t.columna)
        if v == "continuar":
            self._avanzar()
            return Continuar(t.linea, t.columna)
        if v == "importar":
            return self._sentencia_importar()
        if v == "intentar":
            return self._sentencia_intentar()
        if v == "lanzar":
            self._avanzar()
            return Lanzar(self._expresion(), t.linea, t.columna)
        if v == "esto" or v in self.NOMBRES_FLEXIBLES or \
                v in ("verdadero", "falso", "nulo", "no", "todo"):
            return self._expresion()
        raise ErrorSintactico(
            "'{}' no puede comenzar una sentencia".format(v), t.linea, t.columna)

    def _declaracion_variable(self):
        t = self._consumir("PALABRA_CLAVE", "variable")
        nombre = self._consumir_nombre("Se esperaba el nombre de la variable")
        valor = Nulo(t.linea, t.columna)
        if self._es("OPERADOR", "="):
            self._avanzar()
            valor = self._expresion()
        return DeclaracionVariable(nombre.valor, valor, t.linea, t.columna)

    def _parametros(self):
        self._consumir("OPERADOR", "(", mensaje="Se esperaba '('")
        parametros = []
        while not self._es("OPERADOR", ")"):
            nombre = self._consumir_nombre("Se esperaba el nombre del parametro")
            por_defecto = None
            if self._es("OPERADOR", "="):
                self._avanzar()
                por_defecto = self._expresion()
            parametros.append((nombre.valor, por_defecto))
            if self._es("OPERADOR", ","):
                self._avanzar()
            else:
                break
        self._consumir("OPERADOR", ")", mensaje="Se esperaba ')'")
        return parametros

    def _declaracion_funcion(self):
        t = self._consumir("PALABRA_CLAVE", "funcion")
        nombre = self._consumir_nombre("Se esperaba el nombre de la funcion")
        parametros = self._parametros()
        cuerpo = self._bloque(("fin",))
        self._consumir("PALABRA_CLAVE", "fin", mensaje="Se esperaba 'fin' para cerrar la funcion")
        return Funcion(nombre.valor, parametros, cuerpo, t.linea, t.columna)

    def _funcion_anonima(self):
        t = self._consumir("PALABRA_CLAVE", "funcion")
        parametros = self._parametros()
        # El cuerpo se lee SIEMPRE como bloque (varias sentencias). Si el bloque
        # es una única expresión, se envuelve en 'retornar' para conservar la
        # semántica de función anónima de una sola expresión. Así un cuerpo que
        # empieza por una llamada (p. ej. `funcion()`\n a()\n b()\nfin`) es un
        # bloque válido, en vez de fallar con "Se esperaba 'fin'".
        cuerpo = self._bloque(("fin",))
        self._consumir("PALABRA_CLAVE", "fin", mensaje="Se esperaba 'fin' para cerrar la funcion")
        if len(cuerpo) == 1 and isinstance(cuerpo[0], (
                Numero, Texto, Logico, Nulo, Interpolada, Identificador, ListaExpr,
                DiccionarioExpr, Unario, Binario, Llamada, Indice, Rebanada, Atributo,
                Funcion, Instanciar, Comprension)):
            return Funcion(None, parametros, [Retornar(cuerpo[0], t.linea, t.columna)],
                           t.linea, t.columna)
        return Funcion(None, parametros, cuerpo, t.linea, t.columna)

    def _declaracion_clase(self):
        t = self._consumir("PALABRA_CLAVE", "clase")
        nombre = self._consumir_nombre("Se esperaba el nombre de la clase")
        base = None
        if self._es_palabra_clave(_K_HEREDA):
            self._avanzar()
            base = self._consumir_nombre("Se esperaba el nombre de la clase base").valor
        metodos = []
        self._saltar_lineas()
        while not self._es_palabra_clave(_K_FIN) and not self._es("FIN_ARCHIVO"):
            if self._es_palabra_clave(_K_FUNCION) and self._es_nombre(1):
                metodos.append(self._declaracion_funcion())
            elif self._es_palabra_clave(_K_VARIABLE):
                # atributo declarado sin valor: variable nombre = nulo
                metodos.append(self._declaracion_variable())
            elif self._es("FIN_LINEA") or self._es("OPERADOR", ";"):
                self._saltar_lineas()
            else:
                t2 = self._actual()
                raise ErrorSintactico(
                    "Dentro de una clase solo pueden ir funciones; se encontro '{}'".format(
                        t2.valor if t2.valor is not None else "fin del archivo"),
                    t2.linea, t2.columna)
            self._saltar_lineas()
        self._consumir("PALABRA_CLAVE", "fin", mensaje="Se esperaba 'fin' para cerrar la clase")
        return Clase(nombre.valor, base, metodos, t.linea, t.columna)

    def _sentencia_si(self, consumir_fin=True):
        t = self._consumir("PALABRA_CLAVE", "si")
        condicion = self._expresion()
        if self._es_palabra_clave(_K_ENTONCES):
            self._avanzar()
        entonces = self._bloque(("sino", "tambien", "tampoco", "fin"))
        sino = None
        if self._es_palabra_clave(_K_SINO):
            self._avanzar()
            if self._es_palabra_clave(_K_SI):
                sino = self._sentencia_si(consumir_fin=False)
            else:
                sino = self._bloque(("fin",))
        elif self._es_palabra_clave("tambien") and self._es_palabra_clave("si", 1):
            self._avanzar()
            sino = self._sentencia_si(consumir_fin=False)
        elif self._es_palabra_clave("tampoco"):
            self._avanzar()
            sino = self._bloque(("fin",))
        if consumir_fin:
            self._consumir("PALABRA_CLAVE", "fin", mensaje="Se esperaba 'fin' para cerrar el 'si'")
        return Si(condicion, entonces, sino, t.linea, t.columna)

    def _sentencia_mientras(self):
        t = self._consumir("PALABRA_CLAVE", "mientras")
        condicion = self._expresion()
        cuerpo = self._bloque(("fin",))
        self._consumir("PALABRA_CLAVE", "fin", mensaje="Se esperaba 'fin' para cerrar el 'mientras'")
        return Mientras(condicion, cuerpo, t.linea, t.columna)

    def _sentencia_para(self):
        t = self._consumir("PALABRA_CLAVE", "para")
        cada = False
        if self._es_palabra_clave(_K_CADA):
            self._avanzar()
            cada = True
        variables = [self._consumir_nombre("Se esperaba la variable del 'para'").valor]
        while self._es("OPERADOR", ","):
            self._avanzar()
            variables.append(self._consumir_nombre("Se esperaba una variable").valor)
        self._consumir("PALABRA_CLAVE", "en", mensaje="Se esperaba 'en' en el 'para'")
        expresion = self._expresion()
        if not cada and isinstance(expresion, Llamada) and \
                isinstance(expresion.funcion, Identificador) and \
                expresion.funcion.nombre == "rango":
            args = [n for _, n in expresion.argumentos]
            if len(args) == 1:
                inicio = Numero(0, t.linea, t.columna)
                fin = args[0]
                paso = Numero(1, t.linea, t.columna)
            elif len(args) == 2:
                inicio, fin = args
                paso = Numero(1, t.linea, t.columna)
            elif len(args) == 3:
                inicio, fin, paso = args
            else:
                raise ErrorSintactico(
                    "rango() debe recibir de 1 a 3 argumentos", t.linea, t.columna)
            cuerpo = self._bloque(("fin",))
            self._consumir("PALABRA_CLAVE", "fin", mensaje="Se esperaba 'fin' para cerrar el 'para'")
            return ParaRango(variables[0], inicio, fin, paso, cuerpo, t.linea, t.columna)
        cuerpo = self._bloque(("fin",))
        self._consumir("PALABRA_CLAVE", "fin", mensaje="Se esperaba 'fin' para cerrar el 'para'")
        if len(variables) == 1:
            return ParaCada(variables[0], expresion, cuerpo, t.linea, t.columna)
        return ParaCada(variables, expresion, cuerpo, t.linea, t.columna)

    def _sentencia_retornar(self):
        t = self._consumir("PALABRA_CLAVE", "retornar")
        if self._es("FIN_LINEA") or self._es("OPERADOR", ";") or \
                self._es("FIN_ARCHIVO") or self._es_palabra_clave(_K_CIERRE):
            return Retornar(Nulo(t.linea, t.columna), t.linea, t.columna)
        return Retornar(self._expresion(), t.linea, t.columna)

    def _sentencia_importar(self):
        t = self._consumir("PALABRA_CLAVE", "importar")
        if not self._es("CADENA"):
            raise ErrorSintactico("Se esperaba el nombre del archivo entre comillas", t.linea, t.columna)
        token = self._avanzar()
        ruta_nodo = self._nodo_cadena(token)
        alias = None
        if self._es_palabra_clave(_K_COMO) or self._es_palabra_clave("as"):
            self._avanzar()
            alias = self._consumir_nombre("Se esperaba un nombre").valor
        return Importar(ruta_nodo, alias, t.linea, t.columna)

    def _sentencia_intentar(self):
        t = self._consumir("PALABRA_CLAVE", "intentar")
        cuerpo = self._bloque(("atrapar", "finalmente", "fin"))
        nombre_error = None
        cuerpo_error = None
        cuerpo_final = None
        if self._es_palabra_clave(_K_ATRAPAR):
            self._avanzar()
            if self._es_palabra_clave(_K_COMO):
                self._avanzar()
            if self._es_nombre():
                nombre_error = self._avanzar().valor
            cuerpo_error = self._bloque(("finalmente", "fin"))
        if self._es_palabra_clave(_K_FINALMENTE):
            self._avanzar()
            cuerpo_final = self._bloque(("fin",))
        self._consumir("PALABRA_CLAVE", "fin", mensaje="Se esperaba 'fin' para cerrar el 'intentar'")
        return Intentar(cuerpo, nombre_error, cuerpo_error, cuerpo_final, t.linea, t.columna)

    # ---- expresiones ----
    def _expresion(self):
        expr = self._expresion_o()
        if self._es("OPERADOR", "="):
            t = self._avanzar()
            valor = self._expresion()
            if isinstance(expr, Identificador):
                return Asignacion(expr.nombre, valor, expr.linea, expr.columna)
            if isinstance(expr, Indice):
                return AsignacionIndice(expr.objeto, expr.indice, valor, expr.linea, expr.columna)
            if isinstance(expr, Atributo):
                return AsignacionAtributo(expr.objeto, expr.nombre, valor, expr.linea, expr.columna)
            raise ErrorSintactico("No se puede asignar a ese valor", t.linea, t.columna)
        return expr

    def _expresion_o(self):
        expr = self._expresion_entonces()
        while self._es_palabra_clave(_K_O):
            t = self._avanzar()
            expr = Binario(expr, "o", self._expresion_entonces(), t.linea, t.columna)
        return expr

    def _expresion_entonces(self):
        return self._expresion_y()

    def _expresion_y(self):
        expr = self._expresion_comparacion()
        while self._es_palabra_clave(_K_Y):
            t = self._avanzar()
            operador = "y" if t.valor in ("y", "tambien") else t.valor
            expr = Binario(expr, operador, self._expresion_comparacion(), t.linea, t.columna)
        return expr

    def _expresion_comparacion(self):
        if self._es_palabra_clave("no"):
            t = self._avanzar()
            return Unario("no", self._expresion_comparacion(), t.linea, t.columna)
        expr = self._expresion_suma()
        if self._es("IDENTIFICADOR", "es"):
            t = self._avanzar()
            diferente = False
            if self._es("IDENTIFICADOR", "diferente"):
                self._avanzar()
                diferente = True
                if self._es("IDENTIFICADOR", "a"):
                    self._avanzar()
            operador = "!=" if diferente else "=="
            expr = Binario(expr, operador, self._expresion_suma(), t.linea, t.columna)
            return expr
        comparaciones = 0
        while self._es("OPERADOR", "==") or self._es("OPERADOR", "!=") or \
                self._es("OPERADOR", "<") or self._es("OPERADOR", "<=") or \
                self._es("OPERADOR", ">") or self._es("OPERADOR", ">=") or \
                self._es_palabra_clave(_K_EN):
            t = self._avanzar()
            op = t.valor
            if op != "en":
                comparaciones += 1
                if comparaciones > 1:
                    raise ErrorSintactico(
                        "Las comparaciones encadenadas no estan soportadas; "
                        "usa 'y' (ejemplo: a < b y b < c)",
                        t.linea, t.columna)
            expr = Binario(expr, op, self._expresion_suma(), t.linea, t.columna)
        return expr

    def _expresion_suma(self):
        expr = self._expresion_producto()
        while self._es("OPERADOR", "+") or self._es("OPERADOR", "-"):
            t = self._avanzar()
            expr = Binario(expr, t.valor, self._expresion_producto(), t.linea, t.columna)
        return expr

    def _expresion_producto(self):
        expr = self._expresion_unario()
        while self._es("OPERADOR", "*") or self._es("OPERADOR", "/") or \
                self._es("OPERADOR", "%") or self._es("OPERADOR", "//") or \
                self._es_palabra_clave(_K_DIVMOD):
            t = self._avanzar()
            op = "div" if t.valor == "//" else t.valor
            expr = Binario(expr, op, self._expresion_unario(), t.linea, t.columna)
        return expr

    def _expresion_potencia(self):
        expr = self._expresion_posfijo()
        if self._es("OPERADOR", "^"):
            t = self._avanzar()
            return Binario(expr, "^", self._expresion_potencia(), t.linea, t.columna)
        return expr

    def _expresion_unario(self):
        if self._es("OPERADOR", "-"):
            t = self._avanzar()
            return Unario(t.valor, self._expresion_potencia(), t.linea, t.columna)
        if self._es_palabra_clave(_K_TODO):
            siguiente = self._ver(1)
            if not (siguiente.tipo == "OPERADOR" and siguiente.valor == "="):
                t = self._avanzar()
                return Unario("todo", self._expresion_unario(), t.linea, t.columna)
        return self._expresion_potencia()

    def _expresion_posfijo(self):
        expr = self._primaria()
        while True:
            if self._es("OPERADOR", "("):
                t = self._avanzar()
                args = self._argumentos()
                expr = Llamada(expr, args, t.linea, t.columna)
            elif self._es("OPERADOR", "["):
                t = self._avanzar()
                expr = self._indice_o_rebanada(expr, t)
            elif self._es("OPERADOR", "."):
                t = self._avanzar()
                nombre = self._consumir_nombre("Se esperaba un nombre despues del punto")
                expr = Atributo(expr, nombre.valor, t.linea, t.columna)
            else:
                break
        return expr

    def _argumentos(self):
        argumentos = []
        self._saltar_lineas()
        while not self._es("OPERADOR", ")"):
            nombre = None
            if self._es_nombre() and self._es("OPERADOR", "=", 1):
                nombre = self._avanzar().valor
                self._avanzar()  # '='
            argumentos.append((nombre, self._expresion()))
            if self._es("OPERADOR", ","):
                self._avanzar()
                self._saltar_lineas()
            else:
                break
        self._saltar_lineas()
        self._consumir("OPERADOR", ")", mensaje="Se esperaba ')' para cerrar la llamada")
        return argumentos

    def _indice_o_rebanada(self, objeto, t):
        inicio = None
        fin = None
        es_rebanada = False
        if not self._es("OPERADOR", ":"):
            inicio = self._expresion()
        if self._es("OPERADOR", ":"):
            es_rebanada = True
            self._avanzar()
            if not self._es("OPERADOR", "]"):
                fin = self._expresion()
        self._consumir("OPERADOR", "]", mensaje="Se esperaba ']'")
        if es_rebanada:
            return Rebanada(objeto, inicio, fin, t.linea, t.columna)
        return Indice(objeto, inicio, t.linea, t.columna)

    def _primaria(self):
        t = self._actual()
        if t.tipo == "NUMERO":
            self._avanzar()
            return Numero(t.valor, t.linea, t.columna)
        if t.tipo == "CADENA":
            self._avanzar()
            return self._nodo_cadena(t)
        if t.tipo == "IDENTIFICADOR":
            self._avanzar()
            return Identificador(t.valor, t.linea, t.columna)
        if t.tipo == "PALABRA_CLAVE":
            if t.valor == "verdadero":
                self._avanzar()
                return Logico(True, t.linea, t.columna)
            if t.valor == "falso":
                self._avanzar()
                return Logico(False, t.linea, t.columna)
            if t.valor == "nulo":
                self._avanzar()
                return Nulo(t.linea, t.columna)
            if t.valor == "esto":
                self._avanzar()
                return Identificador("esto", t.linea, t.columna)
            if t.valor in ("y", "o", "div", "mod", "en"):
                self._avanzar()
                return Identificador(t.valor, t.linea, t.columna)
            if t.valor == "funcion":
                return self._funcion_anonima()
            if t.valor == "crear":
                self._avanzar()
                nombre = self._consumir("IDENTIFICADOR", mensaje="Se esperaba el nombre de la clase despues de 'crear'")
                self._consumir("OPERADOR", "(", mensaje="Se esperaba '(' despues del nombre de la clase")
                args = self._argumentos()
                return Instanciar(nombre.valor, args, t.linea, t.columna)
        if self._es("OPERADOR", "("):
            self._avanzar()
            expr = self._expresion()
            if self._es("OPERADOR", ","):
                raise ErrorSintactico(
                    "Las tuplas no son un tipo soportado por Codice; usa una lista [...]",
                    t.linea, t.columna)
            self._consumir("OPERADOR", ")", mensaje="Se esperaba ')'")
            return expr
        if self._es("OPERADOR", "["):
            if self._es_comprension():
                return self._comprension()
            self._avanzar()
            elementos = []
            while not self._es("OPERADOR", "]"):
                elementos.append(self._expresion())
                if self._es("OPERADOR", ","):
                    self._avanzar()
                else:
                    break
            self._consumir("OPERADOR", "]", mensaje="Se esperaba ']'")
            return ListaExpr(elementos, t.linea, t.columna)
        if self._es("OPERADOR", "{"):
            self._avanzar()
            pares = []
            while not self._es("OPERADOR", "}"):
                clave = self._expresion()
                self._consumir("OPERADOR", ":", mensaje="Se esperaba ':' en el diccionario")
                valor = self._expresion()
                pares.append((clave, valor))
                if self._es("OPERADOR", ","):
                    self._avanzar()
                else:
                    break
            self._consumir("OPERADOR", "}", mensaje="Se esperaba '}'")
            return DiccionarioExpr(pares, t.linea, t.columna)
        raise ErrorSintactico(
            "Se encontro algo inesperado: '{}'".format(
                t.valor if t.valor is not None else "fin del archivo"),
            t.linea, t.columna)

    def _es_comprension(self):
        # Estamos en el '[': busca un "para" en el nivel superior antes del ']'
        profundidad = 0
        i = self.pos
        while i < self._n:
            t = self.tokens[i]
            if t.tipo == "OPERADOR" and t.valor in "([{":
                profundidad += 1
            elif t.tipo == "OPERADOR" and t.valor in ")]}":
                profundidad -= 1
                if profundidad == 0:
                    return False
            elif t.tipo == "PALABRA_CLAVE" and t.valor == "para" and profundidad == 1:
                return True
            i += 1
        return False

    def _comprension(self):
        t = self._avanzar()  # '['
        expresion = self._expresion()
        self._consumir("PALABRA_CLAVE", "para", mensaje="Se esperaba 'para' en la comprension")
        variables = [self._consumir_nombre("Se esperaba la variable").valor]
        while self._es("OPERADOR", ","):
            self._avanzar()
            variables.append(self._consumir_nombre("Se esperaba una variable").valor)
        self._consumir("PALABRA_CLAVE", "en", mensaje="Se esperaba 'en' en la comprension")
        iterable = self._expresion()
        self._consumir("OPERADOR", "]", mensaje="Se esperada ']'")
        return Comprension(expresion, variables, iterable, t.linea, t.columna)

    def _nodo_cadena(self, token):
        partes = token.valor
        if not partes:
            return Texto("", token.linea, token.columna)
        if len(partes) == 1 and partes[0][0] == "texto":
            return Texto(partes[0][1], token.linea, token.columna)
        nodos = []
        for tipo, contenido in partes:
            if tipo == "texto":
                nodos.append(("texto", contenido))
            else:
                expresion = self._intentar_expresion(contenido)
                if expresion is None:
                    nodos.append(("texto", "{" + contenido + "}"))
                else:
                    nodos.append(("expresion", expresion))
        return Interpolada(nodos, token.linea, token.columna)

    def _intentar_expresion(self, contenido):
        """Prueba si un texto es una expresion valida; si no, devuelve None."""
        try:
            sub = Parser(Lexer(contenido).tokenizar())
            nodo = sub._expresion()
            if not sub._es("FIN_ARCHIVO"):
                return None
            return nodo
        except ErrorCodice:
            return None


def parsear(codigo):
    return Parser(Lexer(codigo).tokenizar()).parsear()
