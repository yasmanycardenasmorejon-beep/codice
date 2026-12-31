# -*- coding: utf-8 -*-
"""Informes PDF/HTML para Codice.

API de las pruebas:
  - informe(titulo): crea un informe
  - campo(nombre, valor) / campo(nombre): agrega o consulta un campo
  - parrafo(texto), listado(elementos), tabla(reporte, filas)
  - guardar_informe(rep, ruta)
"""
import os
import struct
import zlib

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                   TableStyle)
    from reportlab.lib.styles import getSampleStyleSheet
    _HAS_REPORTELAB = True
except Exception:
    _HAS_REPORTELAB = False

from interprete.errores import ErrorEjecucion
from interprete.valores import FuncionNativa

_INFORME_ACTUAL = None


def _esc_texto(txt):
    return str(txt).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _pdf_minimo(ruta, titulo, campos, parrafos, elementos, tablas):
    """PDF valido minimo (A4, Helvetica) sin dependencias externas."""
    lineas = []
    y = 800

    def texto(tamano, cadena, x=50):
        nonlocal y
        lineas.append("BT /F1 %d Tf %d %d Td (%s) Tj ET" %
                      (tamano, x, y, _esc_texto(cadena)))
        y -= 16
        if y < 50:
            lineas.append("ET")
            y = 800

    texto(18, titulo)
    for campo in campos:
        texto(11, str(campo.get("nombre", "")) + ": " + str(campo.get("valor", "")))
    for parrafo in parrafos:
        texto(11, str(parrafo))
    for elem in elementos:
        for item in elem.get("elementos", []):
            texto(11, "- " + str(item))
    for tabla in tablas:
        if isinstance(tabla, list) and tabla and isinstance(tabla[0], list):
            for fila in tabla:
                texto(10, " | ".join(str(c) for c in fila))
        else:
            texto(11, str(tabla))

    contenido = ("BT /F1 11 Tf 14 TL\n" + "\n".join(lineas) + "\nET").encode("latin-1", "replace")
    objs = []
    objs.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objs.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objs.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>")
    objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objs.append(b"<< /Length " + str(len(contenido)).encode() + b" >>\nstream\n" + contenido + b"\nendstream")
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, obj in enumerate(objs, 1):
        offsets.append(len(out))
        out += str(i).encode() + b" 0 obj\n" + obj + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 " + str(len(objs) + 1).encode() + b"\n"
    out += b"0000000000 65535 f \n"
    for off in offsets[1:]:
        out += ("%010d 00000 n \n" % off).encode()
    out += (b"trailer\n<< /Size " + str(len(objs) + 1).encode() +
            b" /Root 1 0 R >>\nstartxref\n" + str(xref).encode() + b"\n%%EOF\n")
    with open(ruta, "wb") as f:
        f.write(out)
    return True


class Informe:
    def __init__(self, titulo="Informe"):
        self._titulo = titulo
        self.campos = []
        self.parrafos = []
        self.elementos = []
        self.tablas_data = []
        self.fecha = None
        self._formato = "pdf"

    def titulo(self, valor=None):
        if valor is None:
            return self._titulo
        self._titulo = valor
        return None

    def campo(self, nome, valor):
        self.campos.append({"nombre": nome, "valor": valor})
        return self

    def parrafo(self, texto):
        self.parrafos.append(texto)
        return self

    def listado(self, elementos):
        self.elementos.append({"tipo": "lista", "elementos": elementos})
        return self

    def tabla(self, filas, anchos=None):
        self.tablas_data.append(filas)
        return self

    def guardar(self, ruta):
        if _HAS_REPORTELAB and self._formato in ("pdf", "PDF"):
            return self._guardar_pdf(ruta)
        return _pdf_minimo(ruta, self._titulo, self.campos, self.parrafos,
                          self.elementos, self.tablas_data)

    def _guardar_pdf(self, ruta):
        doc = SimpleDocTemplate(ruta, pagesize=A4,
                                leftMargin=2 * cm, rightMargin=2 * cm,
                                topMargin=2 * cm, bottomMargin=2 * cm)
        styles = getSampleStyleSheet()
        elementos = [Paragraph("<b>{}</b>".format(self._titulo), styles["Title"]),
                     Spacer(1, 12)]
        for campo in self.campos:
            elementos.append(Paragraph("<b>{}</b>: {}".format(campo["nombre"], campo["valor"]),
                                      styles["Normal"]))
        for parrafo in self.parrafos:
            elementos.append(Paragraph(parrafo, styles["Normal"]))
        for elem in self.elementos:
            for item in elem["elementos"]:
                elementos.append(Paragraph("- {}".format(item), styles["Normal"]))
        for tabla in self.tablas_data:
            if isinstance(tabla, list) and tabla and isinstance(tabla[0], list):
                elementos.append(Table(tabla))
        doc.build(elementos)
        return True


def _informe(titulo="Informe"):
    global _INFORME_ACTUAL
    _INFORME_ACTUAL = Informe(titulo)
    return _INFORME_ACTUAL


def _campo(nome, valor=None):
    global _INFORME_ACTUAL
    if valor is None:
        rep = _INFORME_ACTUAL
        if rep is None:
            raise ErrorEjecucion("No hay informe activo")
        for campo in rep.campos:
            if campo["nombre"] == nome:
                return campo["valor"]
        return None
    if _INFORME_ACTUAL is None:
        _INFORME_ACTUAL = Informe()
    _INFORME_ACTUAL.campo(nome, valor)
    return None


def _parrafo(texto):
    global _INFORME_ACTUAL
    if _INFORME_ACTUAL is None:
        _INFORME_ACTUAL = Informe()
    _INFORME_ACTUAL.parrafo(texto)
    return None


def _listado(elementos):
    global _INFORME_ACTUAL
    if _INFORME_ACTUAL is None:
        _INFORME_ACTUAL = Informe()
    _INFORME_ACTUAL.listado(elementos)
    return None


def _tabla(reporte, filas=None):
    global _INFORME_ACTUAL
    if filas is None:
        if _INFORME_ACTUAL is None:
            _INFORME_ACTUAL = Informe()
        _INFORME_ACTUAL.tabla(reporte)
    else:
        reporte.tabla(filas)
    return None


def _guardar_informe(informe, ruta):
    if not isinstance(informe, Informe):
        raise ErrorEjecucion("El primer argumento debe ser un informe")
    return informe.guardar(ruta)


def _instalar_modulos(g):
    g.definir("informe", FuncionNativa("informe", _informe))
    g.definir("campo", FuncionNativa("campo", _campo))
    g.definir("parrafo", FuncionNativa("parrafo", _parrafo))
    g.definir("listado", FuncionNativa("listado", _listado))
    g.definir("tabla", FuncionNativa("tabla", _tabla))
    g.definir("guardar_informe", FuncionNativa("guardar_informe", _guardar_informe))
