# -*- coding: utf-8 -*-
"""Datos tabulares y herramientas de datos para Codice.
Proporciona:
  - Tabla: estructura de datos con columnas y filas
  - csv_leer() / csv_escribir(): I/O de CSV
  - json_codificar() / json_decodificar(): JSON
  - hash(): calculo de hash
  - str_pad() / str_join() / str_split(): texto
"""

from interprete.errores import ErrorEjecucion
from interprete.valores import FuncionNativa

import json
import csv
import hashlib


def _obtener_interprete_atual():
    try:
        from interprete.interprete import _interprete_atual
        return _interprete_atual()
    except Exception:
        return None


class Tabla:
    def __init__(self, columnas=None):
        self._columnas = list(columnas or [])
        self._definiciones = {}
        self._filaActual = 0
        self._dados = {}

    def _verificar(self, fila):
        for coluna in self._columnas:
            if coluna not in fila:
                raise ErrorEjecucion('A fila le falta a columna: {}'.format(coluna))

    def add(self, fila):
        if not isinstance(fila, dict):
            raise ErrorEjecucion('A fila ten de ser un obxeto')
        self._verificar(fila)
        self._filaActual += 1
        self._dados[self._filaActual] = dict(fila)
        return None

    def get(self, pos):
        if isinstance(pos, str):
            if pos not in self._columnas:
                raise ErrorEjecucion('A columna non existe: {}'.format(pos))
            return [self._dados[i].get(pos) for i in sorted(self._dados)]
        idx = int(pos)
        if idx == 0 and self._filaActual >= 1:
            idx = 1
        if idx < 1 or idx > self._filaActual:
            raise ErrorEjecucion('Indice fora de rango')
        return dict(self._dados[idx])

    def set(self, pos, fila):
        if isinstance(pos, str):
            if pos not in self._columnas:
                raise ErrorEjecucion('A columna non existe: {}'.format(pos))
            for i in self._dados:
                self._dados[i][pos] = fila.get(pos, self._dados[i].get(pos))
            return None
        idx = int(pos)
        if idx == 0 and self._filaActual >= 1:
            idx = 1
        if idx < 1 or idx > self._filaActual:
            raise ErrorEjecucion('Indice fora de rango')
        self._verificar(fila)
        self._dados[idx] = dict(fila)
        return None

    def remove(self, pos):
        if isinstance(pos, str):
            if pos not in self._columnas:
                raise ErrorEjecucion('A columna non existe: {}'.format(pos))
            self._columnas.remove(pos)
            for i in self._dados:
                self._dados[i].pop(pos, None)
            return None
        idx = int(pos)
        if idx < 1 or idx > self._filaActual:
            raise ErrorEjecucion('Indice fora de rango')
        del self._dados[idx]
        return None

    def clear(self):
        self._filaActual = 0
        self._dados = {}
        return None

    def count(self):
        return self._filaActual

    def first(self, n=10):
        return [self._dados[i] for i in sorted(self._dados)[:int(n)]]

    def last(self, n=10):
        return [self._dados[i] for i in sorted(self._dados)[-int(n):]]

    def select(self, condicion):
        interp = _obtener_interprete_atual()
        if interp is not None:
            resultado = []
            for i in sorted(self._dados):
                if interp.ejecutar(condicion, interp.entorno_global):
                    resultado.append(self._dados[i])
            return resultado
        raise ErrorEjecucion('Non se pode avaliar a condicion no modulo db')

    def order(self, coluna, reverse=False):
        try:
            self._dados = dict(sorted(self._dados.items(),
                                       key=lambda x: x[1].get(coluna),
                                       reverse=reverse))
        except Exception as e:
            raise ErrorEjecucion('Non se puido ordenar: {}'.format(e))
        return None

    def groupby(self, coluna):
        interp = _obtener_interprete_atual()
        if interp is not None:
            resultado = {}
            for i in sorted(self._dados):
                chave = self._dados[i].get(coluna)
                if chave not in resultado:
                    resultado[chave] = []
                resultado[chave].append(self._dados[i])
            return resultado
        raise ErrorEjecucion('Non se puido agrupar no modulo db')

    def join(self, other, coluna_left=None):
        interp = _obtener_interprete_atual()
        if interp is not None:
            if coluna_left is None:
                coluna_left = self._columnas[0]
            if not isinstance(other, Tabla):
                raise ErrorEjecucion('O outro obxeto debe ser unha Tabla')
            resultado = []
            for linha1 in self._dados.values():
                chave = linha1.get(coluna_left)
                for linha2 in other._dados.values():
                    if linha2.get(coluna_left) == chave:
                        resultado.append({**linha1, **linha2})
            return resultado
        raise ErrorEjecucion('Non se puido unir no modulo db')

    def obtener(self, pos, coluna=None):
        if isinstance(pos, str):
            if coluna is None:
                return self._columnas
            if coluna not in self._columnas:
                raise ErrorEjecucion('A columna non existe')
            return [self._dados[i].get(coluna) for i in sorted(self._dados)]
        idx = int(pos)
        if idx == 0 and self._filaActual >= 1:
            idx = 1
        if idx < 1 or idx > self._filaActual:
            raise ErrorEjecucion('Indice fora de rango')
        return self._dados[idx]

    def columnas(self):
        return list(self._columnas)

    def count(self):
        return self._filaActual

    def filas(self):
        return self.count()

    def tamano(self):
        return self._filaActual

    def tamaño(self):
        return self._filaActual

    def remove(self, pos):
        if isinstance(pos, str):
            return self.eliminar(pos)
        idx = int(pos)
        if idx == 0 and self._filaActual >= 1:
            idx = 1
        if idx < 1 or idx > self._filaActual:
            raise ErrorEjecucion('Indice fora de rango')
        del self._dados[idx]
        self._filaActual -= 1
        reordenado = {}
        for k in sorted(self._dados):
            reordenado[k - 1 if k > idx else k] = self._dados[k]
        self._dados = reordenado
        return None

    def definir(self, coluna, valores=None, tipo='TEXT'):
        if coluna in self._columnas:
            raise ErrorEjecucion('A columna xa existe: {}'.format(coluna))
        self._columnas.append(coluna)
        if valores is not None:
            if len(valores) != self._filaActual:
                raise ErrorEjecucion('O numero de valores e diferente')
            for i, val in enumerate(valores):
                self._dados[i+1][coluna] = val
        self._definiciones[coluna] = tipo
        return None

    def eliminar(self, coluna):
        if coluna not in self._columnas:
            raise ErrorEjecucion('A columna non existe')
        self._columnas.remove(coluna)
        for i in self._dados:
            self._dados[i].pop(coluna, None)
        return None

    def obtener_colunas(self):
        return list(self._columnas)

    def tamanho(self):
        return len(self._columnas)

    def total(self):
        return self._filaActual

    def __repr__(self):
        return '<Tabela {} linhas x {} colunas>'.format(self._filaActual, len(self._columnas))


def _csv_leer(ruta):
    interp = _obtener_interprete_atual()
    if interp is not None:
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                lector = csv.reader(f)
                colunas = next(lector)
                tab = Tabla(colunas)
                for linha in lector:
                    if len(linha) != len(colunas):
                        raise ErrorEjecucion('Liña con numero diferente de columnas')
                    tab.add(dict(zip(colunas, linha)))
                return tab
        except Exception as e:
            raise ErrorEjecucion('Erro no CSV: {}'.format(e))
    with open(ruta, 'r', encoding='utf-8') as f:
        lector = csv.reader(f)
        colunas = next(lector)
        tab = Tabla(colunas)
        for linha in lector:
            if len(linha) != len(colunas):
                raise ErrorEjecucion('Liña con numero diferente de columnas')
            tab.add(dict(zip(colunas, linha)))
        return tab


def _csv_escribir(tab, ruta, cabecalho=True):
    interp = _obtener_interprete_atual()
    if interp is not None:
        try:
            with open(ruta, 'w', encoding='utf-8', newline='') as f:
                escritor = csv.writer(f)
                if cabecalho:
                    escritor.writerow(tab.columnas)
                for fila in tab.datos.values():
                    escritor.writerow([fila[c] for c in tab.columnas])
            return True
        except Exception as e:
            raise ErrorEjecucion('Erro ao escribir CSV: {}'.format(e))
    with open(ruta, 'w', encoding='utf-8', newline='') as f:
        escritor = csv.writer(f)
        if cabecalho:
            escritor.writerow(tab.columnas)
        for fila in tab.datos.values():
            escritor.writerow([fila[c] for c in tab.columnas])
    return True


def _json_codificar(valor, bonito=False):
    interp = _obtener_interprete_atual()
    if interp is not None:
        try:
            if bonito:
                return json.dumps(valor, indent=2)
            else:
                return json.dumps(valor)
        except Exception as e:
            raise ErrorEjecucion('Erro a codificar JSON: {}'.format(e))
    else:
        if bonito:
            return json.dumps(valor, indent=2)
        else:
            return json.dumps(valor)


def _json_decodificar(dados):
    interp = _obtener_interprete_atual()
    if interp is not None:
        try:
            return json.loads(dados)
        except Exception as e:
            raise ErrorEjecucion('Erro a decodificar JSON: {}'.format(e))
    return json.loads(dados)


def _hash(texto, algoritmo='sha256'):
    h = hashlib.new(algoritmo)
    h.update(texto.encode('utf-8'))
    return h.hexdigest()


def _str_pad(texto, tamanho, relleno=' ', alineacion='d'):
    if alineacion == 'e':
        return texto.ljust(tamanho, relleno)
    elif alineacion == 'd':
        return texto.rjust(tamanho, relleno)
    else:
        return texto.center(tamanho, relleno)


def _str_join(separador, partes):
    return separador.join([str(p) for p in partes])


def _str_split(texto, separador=',', maximo=-1):
    return str(texto).split(separador, maximo)


def _instalar_modulos(g):
    g.definir('tabla', FuncionNativa('tabla', lambda c=None: Tabla(c)))
    g.definir('csv_leer', FuncionNativa('csv_leer', _csv_leer))
    g.definir('csv_escribir', FuncionNativa('csv_escribir', _csv_escribir))
    g.definir('json_codificar', FuncionNativa('json_codificar', _json_codificar))
    g.definir('json_decodificar', FuncionNativa('json_decodificar', _json_decodificar))
    g.definir('hash', FuncionNativa('hash', _hash))
    g.definir('str_pad', FuncionNativa('str_pad', _str_pad))
    g.definir('str_join', FuncionNativa('str_join', _str_join))
    g.definir('str_split', FuncionNativa('str_split', _str_split))
