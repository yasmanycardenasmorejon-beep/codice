# -*- coding: utf-8 -*-
"""Compilador AOT inicial de Códice a C (luego se puede enlazar a un ejecutable).

Soporte: literales, variables, operadores aritméticos/lógicos/comparación,
if/else, while, para ... en rango, funciones con parámetros y retorno, e
imprimir/escribir. Listas, diccionarios, clases, índices, excepciones e
importaciones fallan con un mensaje claro (aún no se compilan).

Parámetros de función: numéricos en esta versión (el resto de tipos de
parámetro aún no se compilan).

Uso:
    python compilar.py programa.codice salida.c
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from interprete.parser import (  # noqa: E402
    Asignacion, AsignacionAtributo, AsignacionIndice, Atributo, Binario, Clase, Continuar,
    DeclaracionVariable, DiccionarioExpr, Funcion, Identificador, Importar, Indice, Intentar,
    Interpolada, Lanzar, Llamada, ListaExpr, Logico, Mientras, Nulo, Numero, ParaCada, ParaRango,
    Rebanada, Retornar, Romper, Si, Texto, Unario, parsear,
)

RUNTIME = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static char *codice_cat(const char *a, const char *b) {
    size_t la = a ? strlen(a) : 0, lb = b ? strlen(b) : 0;
    char *r = (char *)malloc(la + lb + 1);
    if (!r) return "";
    memcpy(r, a ? a : "", la);
    memcpy(r + la, b ? b : "", lb);
    r[la + lb] = 0;
    return r;
}

static char *codice_num_a_texto(double v) {
    char buf[128];
    if (v == (double)(long long)v && fabs(v) < 1e15)
        snprintf(buf, sizeof buf, "%lld", (long long)v);
    else
        snprintf(buf, sizeof buf, "%g", v);
    return strdup(buf);
}

static double codice_texto_a_numero(const char *s) {
    return s ? atof(s) : 0;
}

static void codice_print(const char *tipo, double n, const char *s) {
    if (strcmp(tipo, "s") == 0) printf("%s", s ? s : "");
    else if (strcmp(tipo, "b") == 0) printf("%s", n ? "verdadero" : "falso");
    else printf("%g", n);
}
"""

TIPOS = {"n": "double", "s": "char *", "b": "int"}


class ErrorCompilacion(Exception):
    pass


class Compilador:
    def __init__(self):
        self.funciones = {}   # nombre -> {"params": [...], "ret": "n", "tipo_params": ["n"]}
        self.salida = []

    # ---------------------------------------------------------------- tipos
    def tipo(self, nodo, entorno):
        if isinstance(nodo, Numero):
            return "n"
        if isinstance(nodo, Texto):
            return "s"
        if isinstance(nodo, Logico):
            return "b"
        if isinstance(nodo, Nulo):
            return "v"
        if isinstance(nodo, Identificador):
            if nodo.nombre in entorno:
                return entorno[nodo.nombre]
            if nodo.nombre in self.funciones:
                return "v"
            raise ErrorCompilacion("variable desconocida: {}".format(nodo.nombre))
        if isinstance(nodo, Unario):
            return "b" if nodo.operador == "no" else self.tipo(nodo.operando, entorno)
        if isinstance(nodo, Binario):
            op = nodo.operador
            if op in ("y", "o", "==", "!=", "<", "<=", ">", ">="):
                return "b"
            izq, der = self.tipo(nodo.izquierdo, entorno), self.tipo(nodo.derecho, entorno)
            if op == "+" and ("s" in (izq, der)):
                return "s"
            return "n"
        if isinstance(nodo, Interpolada):
            return "s"
        if isinstance(nodo, Llamada):
            nombre = nodo.funcion.nombre if isinstance(nodo.funcion, Identificador) else None
            if nombre == "texto":
                return "s"
            if nombre == "logico":
                return "b"
            if nombre in ("entero", "decimal"):
                return "n"
            if nombre in self.funciones:
                return self.funciones[nombre]["ret"]
            raise ErrorCompilacion("funcion desconocida: {}".format(nombre or "?"))
        raise ErrorCompilacion("expresion no compilable: {}".format(type(nodo).__name__))

    # ---------------------------------------------------------------- expresiones
    def expr(self, nodo, entorno):
        if isinstance(nodo, Numero):
            return repr(nodo.valor), "n"
        if isinstance(nodo, Texto):
            return '"{}"'.format(self.cadena(nodo.valor)), "s"
        if isinstance(nodo, Logico):
            return ("1" if nodo.valor else "0"), "b"
        if isinstance(nodo, Nulo):
            return "0", "v"
        if isinstance(nodo, Identificador):
            tipo = entorno.get(nodo.nombre)
            if tipo is None:
                raise ErrorCompilacion("variable desconocida: {}".format(nodo.nombre))
            return nodo.nombre, tipo
        if isinstance(nodo, Unario):
            sub, t = self.expr(nodo.operando, entorno)
            if nodo.operador == "no":
                return "(!{})".format(sub), "b"
            if nodo.operador == "-":
                return "(-{})".format(sub), "n"
            raise ErrorCompilacion("unario no soportado: {}".format(nodo.operador))
        if isinstance(nodo, Binario):
            return self.binario(nodo, entorno)
        if isinstance(nodo, Interpolada):
            partes = []
            for tipo_part, valor in nodo.partes:
                if tipo_part == "texto":
                    partes.append('"{}"'.format(self.cadena(valor)))
                else:
                    sub, t = self.expr(valor, entorno)
                    partes.append(sub if t == "s" else "codice_num_a_texto({})".format(sub))
            return "codice_cat({})".format(" + ".join(partes)), "s"
        if isinstance(nodo, Llamada):
            return self.llamada(nodo, entorno)
        raise ErrorCompilacion("expresion no compilable: {}".format(type(nodo).__name__))

    def binario(self, nodo, entorno):
        op = nodo.operador
        if op in ("y", "o"):
            a, _ = self.expr(nodo.izquierdo, entorno)
            b, _ = self.expr(nodo.derecho, entorno)
            return "({} {} {})".format(a, "&&" if op == "y" else "||", b), "b"
        a, ta = self.expr(nodo.izquierdo, entorno)
        b, tb = self.expr(nodo.derecho, entorno)
        if op in ("==", "!="):
            if "s" in (ta, tb):
                a, b = self.a_texto(a, ta), self.a_texto(b, tb)
                retorno = "== 0" if op == "==" else "!= 0"
                return "(strcmp({}, {}) {})".format(a, b, retorno), "b"
            return "({} {} {})".format(a, op, b), "b"
        if op in ("<", "<=", ">", ">="):
            if "s" in (ta, tb):
                a, b = self.a_texto(a, ta), self.a_texto(b, tb)
                return "(strcmp({}, {}) {} 0)".format(a, b, op), "b"
            return "({} {} {})".format(a, op, b), "b"
        if op == "+":
            if "s" in (ta, tb):
                return "codice_cat({}, {})".format(self.a_texto(a, ta), self.a_texto(b, tb)), "s"
            return "({} + {})".format(a, b), "n"
        if op == "-":
            return "({} - {})".format(a, b), "n"
        if op == "*":
            return "({} * {})".format(a, b), "n"
        if op == "/":
            return "(({} ) / ({}))".format(a, b), "n"
        if op == "%":
            return "((double)((long long)({} ) % (long long)({})))".format(a, b), "n"
        if op == "^":
            return "pow((double)({}), (double)({}))".format(a, b), "n"
        if op == "div":
            return "((double)((long long)({} ) / (long long)({})))".format(a, b), "n"
        if op == "mod":
            return "((double)((long long)({} ) % (long long)({})))".format(a, b), "n"
        raise ErrorCompilacion("operador no soportado: {}".format(op))

    def a_texto(self, expr_c, tipo):
        if tipo == "s":
            return expr_c
        if tipo == "b":
            return "codice_num_a_texto({} ? 1 : 0)".format(expr_c)
        return "codice_num_a_texto({})".format(expr_c)

    def llamada(self, nodo, entorno):
        nombre = nodo.funcion.nombre if isinstance(nodo.funcion, Identificador) else None
        args = [self.expr(a, entorno) for _, a in nodo.argumentos]
        if nombre == "texto":
            sub, t = args[0]
            return self.a_texto(sub, t), "s"
        if nombre == "logico":
            sub, t = args[0]
            if t == "b":
                return sub, "b"
            return "(({}) ? 1 : 0)".format(sub), "b"
        if nombre == "entero":
            sub, t = args[0]
            if t == "n":
                return "((double)llround({}))".format(sub), "n"
            return "((double)llround(codice_texto_a_numero({})))".format(self.a_texto(sub, t)), "n"
        if nombre == "decimal":
            sub, t = args[0]
            if t == "n":
                return sub, "n"
            return "codice_texto_a_numero({})".format(self.a_texto(sub, t)), "n"
        if nombre == "longitud":
            sub, t = args[0]
            return "((double)strlen({}))".format(self.a_texto(sub, t)), "n"
        if nombre in self.funciones:
            info = self.funciones[nombre]
            if len(info["params"]) != len(args):
                raise ErrorCompilacion("{} recibe {} parametros, se dieron {}".format(
                    nombre, len(info["params"]), len(args)))
            convertidos = []
            for (expr_c, tipo), tipo_param in zip(args, info["tipo_params"]):
                if tipo != tipo_param and tipo_param != "v":
                    expr_c = self.castear(expr_c, tipo, tipo_param)
                convertidos.append(expr_c)
            return "{}({})".format(nombre, ", ".join(convertidos)), info["ret"]
        raise ErrorCompilacion("funcion desconocida: {}".format(nombre or "?"))

    @staticmethod
    def cadena(texto):
        return (texto.replace("\\", "\\\\").replace('"', '\\"')
                    .replace("\n", "\\n").replace("\t", "\\t"))

    # ---------------------------------------------------------------- sentencias
    def bloque(self, sentencias, entorno, indent):
        for s in sentencias:
            self.instruccion(s, entorno, indent)

    def instruccion(self, nodo, entorno, indent):
        p = "    " * indent
        if isinstance(nodo, DeclaracionVariable):
            tipo = self.tipo(nodo.valor, entorno)
            if tipo == "v":
                tipo = "n"
            c, real = self.expr(nodo.valor, entorno)
            if real != tipo and tipo != "v":
                c = self.castear(c, real, tipo)
            entorno[nodo.nombre] = tipo
            self.salida.append("{}{} {} = {};".format(p, TIPOS[tipo], nodo.nombre, c))
        elif isinstance(nodo, Asignacion):
            tipo = entorno.get(nodo.nombre)
            if tipo is None:
                raise ErrorCompilacion("asignacion a variable no declarada: {}".format(nodo.nombre))
            c, real = self.expr(nodo.valor, entorno)
            if real != tipo and tipo != "v":
                c = self.castear(c, real, tipo)
            self.salida.append("{}{} = {};".format(p, nodo.nombre, c))
        elif isinstance(nodo, Si):
            cond, _ = self.expr(nodo.condicion, entorno)
            self.salida.append("{}if ({}) {{".format(p, cond))
            self.bloque(nodo.entonces, dict(entorno), indent + 1)
            self.salida.append(p + "}")
            if nodo.sino:
                if isinstance(nodo.sino, Si):
                    self.instruccion(nodo.sino, entorno, indent)
                else:
                    self.salida.append("{}else {{".format(p))
                    self.bloque(nodo.sino, dict(entorno), indent + 1)
                    self.salida.append(p + "}")
        elif isinstance(nodo, Mientras):
            cond, _ = self.expr(nodo.condicion, entorno)
            self.salida.append("{}while ({}) {{".format(p, cond))
            self.bloque(nodo.cuerpo, dict(entorno), indent + 1)
            self.salida.append(p + "}")
        elif isinstance(nodo, ParaRango):
            var = nodo.variable
            ini, _ = self.expr(nodo.inicio, entorno)
            fin, _ = self.expr(nodo.fin, entorno)
            paso = "1.0"
            if nodo.paso is not None:
                paso, _ = self.expr(nodo.paso, entorno)
            self.salida.append(
                "{}for (double {} = {}; {} < {}; {} = {} + {}) {{".format(
                    p, var, ini, var, fin, var, var, paso))
            entorno[var] = "n"
            self.bloque(nodo.cuerpo, dict(entorno), indent + 1)
            self.salida.append(p + "}")
        elif isinstance(nodo, Retornar):
            if nodo.valor is None:
                self.salida.append("{}return 0;".format(p))
            else:
                c, _ = self.expr(nodo.valor, entorno)
                self.salida.append("{}return {};".format(p, c))
        elif isinstance(nodo, Romper):
            self.salida.append(p + "break;")
        elif isinstance(nodo, Continuar):
            self.salida.append(p + "continue;")
        elif isinstance(nodo, Llamada):
            if isinstance(nodo.funcion, Identificador) and nodo.funcion.nombre in ("imprimir", "escribir"):
                partes = []
                for _, a in nodo.argumentos:
                    c, t = self.expr(a, entorno)
                    n = c if t != "s" else "0"
                    s = c if t == "s" else "0"
                    partes.append('codice_print("{}", {}, {})'.format(t, n, s))
                self.salida.append(p + "{}".format(" ".join(x + ";" for x in partes)))
                if nodo.funcion.nombre == "imprimir":
                    self.salida.append(p + 'printf("\\n");')
            else:
                c, _ = self.llamada(nodo, entorno)
                self.salida.append(p + "{};".format(c))
        elif isinstance(nodo, Funcion):
            return
        elif isinstance(nodo, (ParaCada, ListaExpr, DiccionarioExpr, Indice, Rebanada, Atributo,
                              AsignacionIndice, AsignacionAtributo, Clase, Importar, Intentar, Lanzar)):
            raise ErrorCompilacion("esta construccion aun no se compila: {}".format(
                type(nodo).__name__))
        else:
            raise ErrorCompilacion("sentencia no compilable: {}".format(type(nodo).__name__))

    def castear(self, expr, de, a):
        if de == a:
            return expr
        if a == "s":
            return self.a_texto(expr, de)
        if a == "n":
            return "codice_texto_a_numero({})".format(self.a_texto(expr, de))
        if a == "b":
            return "({} ? 1 : 0)".format(expr)
        return expr

    # ---------------------------------------------------------------- funciones
    def preparar_funciones(self, sentencias):
        for s in sentencias:
            if isinstance(s, Funcion):
                entorno = {p[0]: "n" for p in s.parametros}
                self.recolectar(s.cuerpo, entorno)
                ret = "double"
                for st in s.cuerpo:
                    if isinstance(st, Retornar) and st.valor is not None:
                        ret = self.tipo(st.valor, entorno)
                        break
                self.funciones[s.nombre] = {
                    "params": [p[0] for p in s.parametros],
                    "tipo_params": ["n"] * len(s.parametros),
                    "ret": ret,
                }

    def recolectar(self, nodos, entorno):
        for st in nodos:
            if isinstance(st, DeclaracionVariable):
                entorno.setdefault(st.nombre, "n")
            for attr in ("entonces", "sino", "cuerpo"):
                hijo = getattr(st, attr, None)
                if isinstance(hijo, list):
                    self.recolectar(hijo, entorno)
                elif isinstance(hijo, (Si, Mientras, ParaRango, ParaCada)):
                    self.recolectar(getattr(hijo, attr, None) or [], entorno)

    def emitir_funciones(self, sentencias):
        for s in sentencias:
            if not isinstance(s, Funcion):
                continue
            info = self.funciones[s.nombre]
            params = ", ".join("double {}".format(p[0]) for p in s.parametros)
            self.salida.append("{} {}({});".format(TIPOS.get(info["ret"], "double"),
                                                s.nombre, params))
        for s in sentencias:
            if not isinstance(s, Funcion):
                continue
            info = self.funciones[s.nombre]
            params = ", ".join("double {}".format(p[0]) for p in s.parametros)
            self.salida.append("{} {} ({}) {{".format(TIPOS.get(info["ret"], "double"),
                                                    s.nombre, params))
            entorno = {p[0]: "n" for p in s.parametros}
            self.bloque(s.cuerpo, entorno, 1)
            self.salida.append("}")

    def generar(self, sentencias):
        self.salida = [RUNTIME]
        self.preparar_funciones(sentencias)
        self.salida.append("")
        self.emitir_funciones(sentencias)
        self.salida.append("int main(void) {")
        self.bloque(sentencias, {}, 1)
        self.salida.append("    return 0;")
        self.salida.append("}")
        return "\n".join(self.salida) + "\n"


def compilar(codigo, ruta_c):
    ast = parsear(codigo)
    if not isinstance(ast, list):
        ast = list(ast)
    c = Compilador()
    texto = c.generar(ast)
    with open(ruta_c, "w", encoding="utf-8") as f:
        f.write(texto)
    return texto


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python compilar.py <programa.codice> <salida.c>")
        raise SystemExit(2)
    with open(sys.argv[1], encoding="utf-8") as f:
        codigo = f.read()
    try:
        compilar(codigo, sys.argv[2])
    except ErrorCompilacion as e:
        print("No se pudo compilar: {}".format(e))
        raise SystemExit(1)
    print("Generado {}".format(sys.argv[2]))
