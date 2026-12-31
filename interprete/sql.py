# -*- coding: utf-8 -*-
"""Motor de bases de datos SQLite para el lenguaje Codice."""

import json
import sqlite3

from interprete.errores import ErrorEjecucion


def _limpiar(valor):
    """Convierte valores del lenguaje a tipos aceptados por SQLite."""
    if isinstance(valor, (list, dict)):
        return json.dumps(valor, ensure_ascii=False)
    return valor


def _limpiar_lista(valores):
    return [_limpiar(v) for v in valores]


class ConexionSQL:
    """Conexion a una base de datos SQLite con metodos en espanol."""

    def __init__(self, ruta):
        try:
            self.conexion = sqlite3.connect(ruta)
            self.conexion.row_factory = sqlite3.Row
        except sqlite3.Error as e:
            raise ErrorEjecucion("No se pudo abrir la base de datos: {}".format(e))
        self.ruta = ruta
        self._en_transaccion = False
        self.metodos_codice = {
            "ejecutar": lambda c, sql, parametros=[]: c.ejecutar(sql, parametros),
            "consultar": lambda c, sql, parametros=[]: c.consultar(sql, parametros),
            "tablas": lambda c: c.tablas(),
            "columnas": lambda c, tabla: c.columnas(tabla),
            "ultimo_id": lambda c: c.ultimo_id(),
            "filas_afectadas": lambda c: c.filas_afectadas(),
            "muchos": lambda c, sql, filas: c.muchos(sql, filas),
            "comenzar": lambda c: c.comenzar(),
            "confirmar": lambda c: c.confirmar(),
            "deshacer": lambda c: c.deshacer(),
            "cerrar": lambda c: c.cerrar(),
        }

    def _cursor(self):
        return self.conexion.cursor()

    def ejecutar(self, sql, parametros=None):
        parametros = parametros or []
        if str(sql).strip() == "":
            raise ErrorEjecucion("SQL requerido: la base de datos no recibe una sentencia vacía. Indica la tabla o la consulta en la ventana de código.")
        try:
            cursor = self.conexion.execute(sql, _limpiar_lista(parametros))
            # Dentro de una transaccion explicita no se commitea cada sentencia:
            # confirmar/deshacer deciden el destino de todo el lote.
            if not self._en_transaccion:
                self.conexion.commit()
            self._ultimo_id = cursor.lastrowid
            self._filas = cursor.rowcount
            return cursor.rowcount
        except sqlite3.Error as e:
            raise ErrorEjecucion("Error en la base de datos: {}".format(e))

    def consultar(self, sql, parametros=None):
        parametros = parametros or []
        if str(sql).strip() == "":
            raise ErrorEjecucion("SQL requerido: la consulta no puede estar vacía. Usa sql_columnas(conn, tabla) para obtener las columnas de una tabla.")
        try:
            cursor = self.conexion.execute(sql, _limpiar_lista(parametros))
            return [dict(fila) for fila in cursor.fetchall()]
        except sqlite3.Error as e:
            raise ErrorEjecucion("Error en la base de datos: {}".format(e))

    def muchos(self, sql, filas):
        if str(sql).strip() == "":
            raise ErrorEjecucion("SQL requerido: la operación no puede ser sobre una sentencia vacía.")
        try:
            self.conexion.executemany(sql, [_limpiar_lista(f) for f in filas])
            if not self._en_transaccion:
                self.conexion.commit()
            return len(filas)
        except sqlite3.Error as e:
            raise ErrorEjecucion("Error en la base de datos: {}".format(e))

    def tablas(self):
        filas = self.consultar(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")
        return [fila["name"] for fila in filas]

    def columnas(self, tabla):
        if str(tabla).strip() == "":
            raise ErrorEjecucion("tabla requerida: no se puede leer la estructura de una tabla vacía. Selecciona una tabla real con bd.tablas(conn).")
        # Citar el identificador para admitir nombres legitimos con espacios
        citado = '"' + str(tabla).replace('"', '""') + '"'
        filas = self.consultar("PRAGMA table_info({})".format(citado))
        resultado = []
        for fila in filas:
            resultado.append({
                "nombre": fila["name"],
                "tipo": fila["type"],
                "obligatorio": fila["notnull"] == 1,
                "primaria": fila["pk"] == 1,
            })
        return resultado

    def ultimo_id(self):
        return getattr(self, "_ultimo_id", None)

    def filas_afectadas(self):
        return getattr(self, "_filas", 0)

    def comenzar(self):
        try:
            if self.conexion.in_transaction:
                self.conexion.commit()
            self.conexion.execute("BEGIN")
            self._en_transaccion = True
            return True
        except sqlite3.Error as e:
            raise ErrorEjecucion("Error en la base de datos: {}".format(e))

    def confirmar(self):
        try:
            self.conexion.commit()
            self._en_transaccion = False
            return True
        except sqlite3.Error as e:
            raise ErrorEjecucion("Error en la base de datos: {}".format(e))

    def deshacer(self):
        try:
            self.conexion.rollback()
            self._en_transaccion = False
            return True
        except sqlite3.Error as e:
            raise ErrorEjecucion("Error en la base de datos: {}".format(e))

    def cerrar(self):
        try:
            self.conexion.close()
            return True
        except sqlite3.Error:
            return False

    def __repr__(self):
        return "<base de datos {}>".format(self.ruta)
