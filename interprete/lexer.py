# -*- coding: utf-8 -*-
"""Analizador lexico (tokens) del lenguaje Codice.

Todo el lenguaje esta escrito en espanol: palabras clave, operadores
y mensajes de error.
"""

from .errores import ErrorLexico

PALABRAS_CLAVE = {
    "variable", "funcion", "fin", "si", "sino", "mientras", "para", "cada",
    "en", "retornar", "clase", "hereda", "importar", "como", "intentar",
    "atrapar", "finalmente", "lanzar", "romper", "continuar", "verdadero",
    "falso", "nulo", "y", "o", "no", "esto", "div", "mod", "crear",
    "tambien", "tampoco", "entonces", "todo", "as",
}

OPERADORES = [
    "==", "!=", "<=", ">=", "//",
    "+", "-", "*", "/", "%", "^",
    "(", ")", "[", "]", "{", "}",
    ",", ".", ":", "=", "<", ">", "!",
]


class Token:
    __slots__ = ("tipo", "valor", "linea", "columna", "partes")

    def __init__(self, tipo, valor, linea, columna, partes=None):
        self.tipo = tipo
        self.valor = valor
        self.linea = linea
        self.columna = columna
        self.partes = partes  # solo para cadenas interpoladas

    def __repr__(self):
        return "Token({}, {!r})".format(self.tipo, self.valor)


class Lexer:
    """Convierte codigo fuente en una lista de tokens."""

    def __init__(self, codigo):
        self.codigo = codigo
        self.pos = 0
        self.linea = 1
        self.columna = 1
        self.tokens = []
        self.agrupacion = 0

    # ---- utilidades ----
    def _actual(self):
        if self.pos < len(self.codigo):
            return self.codigo[self.pos]
        return ""

    def _siguiente(self):
        self.pos += 1
        self.columna += 1

    def _espacio_blanco(self):
        while self._actual() in (" ", "\t", "\r"):
            self._siguiente()

    def _fin_linea(self):
        if self._actual() == "\n":
            self._siguiente()
            self.linea += 1
            self.columna = 1
            return True
        return False

    def tokenizar(self):
        while True:
            self._espacio_blanco()
            c = self._actual()
            if c == "":
                self.tokens.append(Token("FIN_ARCHIVO", None, self.linea, self.columna))
                break
            if c == "\n":
                if self.agrupacion == 0:
                    anterior = self.tokens[-1] if self.tokens else None
                    continuar = False
                    if anterior is not None:
                        if anterior.tipo == "OPERADOR" and anterior.valor in (
                                "+", "-", "*", "/", "%", "^", ",", ".", "(", "[", "{"):
                            continuar = True
                        elif anterior.tipo == "PALABRA_CLAVE" and anterior.valor in (
                                "y", "o", "entonces", "div", "mod", "si", "sino"):
                            previo = self.tokens[-2] if len(self.tokens) >= 2 else None
                            if not (previo is not None and previo.tipo == "OPERADOR" and previo.valor == "="):
                                continuar = True
                    if not continuar:
                        self.tokens.append(Token("FIN_LINEA", None, self.linea, self.columna))
                self._fin_linea()
                continue
            if c == "#":
                while self._actual() not in ("\n", ""):
                    self._siguiente()
                continue
            if c == "\\":
                # continuacion de linea: backslash seguido de salto
                if self._actual2() == "\n":
                    self._siguiente()
                    self._fin_linea()
                    continue
                if self._actual2() == "\r":
                    self._siguiente()
                    if self._actual() == "\n":
                        self._siguiente()
                    self.linea += 1
                    self.columna = 1
                    continue
                raise ErrorLexico(
                    "El caracter '\\' solo se usa para continuar una linea",
                    self.linea, self.columna)
            if c.isdigit() or (c == "." and self._actual2().isdigit()):
                self._numero()
                continue
            if c in ('"', "'"):
                self._cadena(c)
                continue
            if c.isalpha() or c == "_":
                self._identificador()
                continue
            if self._operador():
                continue
            raise ErrorLexico(
                "El caracter '{}' no pertenece al lenguaje".format(c),
                self.linea, self.columna,
            )
        return self.tokens

    def _actual2(self):
        if self.pos + 1 < len(self.codigo):
            return self.codigo[self.pos + 1]
        return ""

    def _identificador(self):
        inicio = self.pos
        linea, col = self.linea, self.columna
        while self._actual().isalnum() or self._actual() == "_":
            self._siguiente()
        texto = self.codigo[inicio:self.pos]
        tipo = "PALABRA_CLAVE" if texto in PALABRAS_CLAVE else "IDENTIFICADOR"
        self.tokens.append(Token(tipo, texto, linea, col))

    def _numero(self):
        inicio = self.pos
        linea, col = self.linea, self.columna
        prefijo = self.codigo[inicio:inicio + 2].lower()
        if prefijo in ("0x", "0b", "0o"):
            base = {"0x": 16, "0b": 2, "0o": 8}[prefijo]
            digitos = "0123456789abcdef" if base == 16 else (
                "01" if base == 2 else "01234567")
            self._siguiente()
            self._siguiente()
            while self._actual().lower() in digitos:
                self._siguiente()
            texto = self.codigo[inicio:self.pos]
            try:
                valor = int(texto, base)
            except ValueError:
                raise ErrorLexico("Numero invalido '{}'".format(texto), linea, col)
            self.tokens.append(Token("NUMERO", valor, linea, col))
            return
        while self._actual().isdigit():
            self._siguiente()
        es_decimal = False
        if self._actual() == "." and self._actual2() != ".":
            es_decimal = True
            self._siguiente()
            while self._actual().isdigit():
                self._siguiente()
        if self._actual() in ("e", "E"):
            es_decimal = True
            self._siguiente()
            if self._actual() in ("+", "-"):
                self._siguiente()
            while self._actual().isdigit():
                self._siguiente()
        texto = self.codigo[inicio:self.pos]
        if "," in texto and "." in texto and texto.rfind(",") > texto.rfind("."):
            texto = texto.replace(".", "").replace(",", ".")
        valor = float(texto) if es_decimal else int(texto)
        self.tokens.append(Token("NUMERO", valor, linea, col))

    def _cadena(self, comilla):
        linea, col = self.linea, self.columna
        self._siguiente()  # abre comilla
        partes = []  # lista de ("texto", str) o ("expresion", codigo)
        buffer = []
        while True:
            c = self._actual()
            if c == "":
                raise ErrorLexico("Cadena sin cerrar", linea, col)
            if c == comilla:
                self._siguiente()
                break
            if c == "\\":
                self._siguiente()
                e = self._actual()
                if e == "":
                    raise ErrorLexico("Cadena sin cerrar", linea, col)
                escapes = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\",
                           '"': '"', "'": "'", "0": "\0"}
                buffer.append(escapes.get(e, e))
                self._siguiente()
                continue
            if c == "\n":
                buffer.append(c)
                self._siguiente()
                self.linea += 1
                self.columna = 1
                continue
            if c == "{":
                fin = self.codigo.find("}", self.pos + 1)
                interior = self.codigo[self.pos + 1:fin] if fin != -1 else ""
                if fin != -1 and interior.strip().lstrip("+-").isdigit():
                    buffer.append(self.codigo[self.pos:fin + 1])
                    self.pos = fin + 1
                    self.columna = fin - self.pos + 1
                    continue
                if buffer:
                    partes.append(("texto", "".join(buffer)))
                    buffer = []
                expr, self.pos, self.linea, self.columna = self._leer_interpolacion()
                partes.append(("expresion", expr))
                continue
            buffer.append(c)
            self._siguiente()
        if buffer:
            partes.append(("texto", "".join(buffer)))
        self.tokens.append(Token("CADENA", partes, linea, col))

    def _leer_interpolacion(self):
        """Lee el contenido de {...} respetando llaves y cadenas anidadas."""
        # self._actual() == '{'
        self._siguiente()
        profundidad = 1
        inicio = self.pos
        buffer = []
        while True:
            c = self._actual()
            if c == "":
                raise ErrorLexico("Interpolacion sin cerrar", self.linea, self.columna)
            if c in ('"', "'"):
                comilla = c
                buffer.append(c)
                self._siguiente()
                while True:
                    d = self._actual()
                    if d == "":
                        raise ErrorLexico("Cadena sin cerrar", self.linea, self.columna)
                    if d == "\\":
                        buffer.append(d)
                        self._siguiente()
                        if self._actual():
                            buffer.append(self._actual())
                            self._siguiente()
                        continue
                    if d == comilla:
                        buffer.append(d)
                        self._siguiente()
                        break
                    buffer.append(d)
                    self._siguiente()
                continue
            if c == "{":
                profundidad += 1
            elif c == "}":
                profundidad -= 1
                if profundidad == 0:
                    self._siguiente()
                    break
            buffer.append(c)
            self._siguiente()
        return "".join(buffer), self.pos, self.linea, self.columna

    def _operador(self):
        linea, col = self.linea, self.columna
        for op in OPERADORES:
            if self.codigo.startswith(op, self.pos):
                self.pos += len(op)
                self.columna += len(op)
                if op in ("(", "[", "{"):
                    self.agrupacion += 1
                elif op in (")", "]", "}"):
                    self.agrupacion = max(0, self.agrupacion - 1)
                self.tokens.append(Token("OPERADOR", op, linea, col))
                return True
        return False


def tokenizar(codigo):
    return Lexer(codigo).tokenizar()
