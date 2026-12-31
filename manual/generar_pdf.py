# -*- coding: utf-8 -*-
"""Genera el manual en PDF a partir de MANUAL.md (reportlab)."""

import os
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (ListFlowable, ListItem, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer)

CARPETA = os.path.dirname(os.path.abspath(__file__))
AZUL = colors.HexColor("#0d2a54")
DORADO = colors.HexColor("#c89b3c")


def leer_markdown(ruta):
    with open(ruta, "r", encoding="utf-8") as f:
        return f.read()


def construir_historia(texto):
    estilos = getSampleStyleSheet()
    titulo = ParagraphStyle("Titulo", parent=estilos["Title"], fontSize=26,
                            textColor=AZUL, spaceAfter=14)
    portada = ParagraphStyle("Portada", parent=estilos["Title"], fontSize=34,
                             textColor=AZUL, spaceAfter=8)
    subtitulo = ParagraphStyle("Subtitulo", parent=estilos["Normal"], fontSize=14,
                               textColor=colors.HexColor("#444444"),
                               alignment=TA_LEFT, spaceAfter=24)
    seccion = ParagraphStyle("Seccion", parent=estilos["Heading2"], fontSize=15,
                             textColor=AZUL, spaceBefore=14, spaceAfter=8)
    subseccion = ParagraphStyle("Subseccion", parent=estilos["Heading3"],
                                fontSize=12, textColor=colors.HexColor("#1f5aa8"),
                                spaceBefore=10, spaceAfter=6)
    cuerpo = ParagraphStyle("Cuerpo", parent=estilos["Normal"], fontSize=10,
                            leading=14, spaceAfter=6)
    codigo = ParagraphStyle("Codigo", parent=estilos["Code"], fontSize=8.5,
                            leading=11, textColor=colors.HexColor("#222222"),
                            backColor=colors.HexColor("#f4f6f8"),
                            leftIndent=6, rightIndent=6, spaceBefore=4,
                            spaceAfter=8)

    historia = [Paragraph("Manual de Códice", portada),
                Paragraph("Lenguaje de programación en español", subtitulo),
                Spacer(1, 12)]
    lineas = texto.split("\n")
    i = 0
    while i < len(lineas):
        linea = lineas[i]
        if linea.startswith("```"):
            bloque = []
            i += 1
            while i < len(lineas) and not lineas[i].startswith("```"):
                bloque.append(lineas[i])
                i += 1
            historia.append(Paragraph("<br/>".join(
                _escapar(l) for l in bloque), codigo))
            i += 1
            continue
        if linea.startswith("# "):
            historia.append(Paragraph(_escapar(linea[2:].strip()), titulo))
        elif linea.startswith("## "):
            historia.append(Paragraph(_escapar(linea[3:].strip()), seccion))
        elif linea.startswith("### "):
            historia.append(Paragraph(_escapar(linea[4:].strip()), subseccion))
        elif linea.startswith("|"):
            # tablas: agrupar el bloque y dibujar una lista sencilla
            bloque = []
            while i < len(lineas) and lineas[i].startswith("|"):
                bloque.append(lineas[i])
                i += 1
            i -= 1
            elementos = []
            for fila in bloque:
                celdas = [c.strip() for c in fila.strip("|").split("|")]
                if all(re.fullmatch(r":?-{2,}:?", c) for c in celdas if c):
                    continue
                elementos.append(ListItem(Paragraph(
                    " &nbsp;&nbsp; ".join(_escapar(c) for c in celdas), cuerpo),
                    leftIndent=6))
            if elementos:
                historia.append(ListFlowable(elementos, bulletType="bullet",
                                             start="square", leftIndent=12))
                historia.append(Spacer(1, 6))
        elif re.match(r"^\s*([-*]|\d+\.)\s+", linea):
            elementos = []
            while i < len(lineas) and re.match(r"^\s*([-*]|\d+\.)\s+", lineas[i]):
                elementos.append(ListItem(Paragraph(
                    _escapar(re.sub(r"^\s*([-*]|\d+\.)\s+", "", lineas[i])),
                    cuerpo), leftIndent=6))
                i += 1
            i -= 1
            historia.append(ListFlowable(elementos, bulletType="bullet",
                                         start="square", leftIndent=12))
            historia.append(Spacer(1, 6))
        elif linea.strip() == "---":
            historia.append(Spacer(1, 8))
        elif linea.strip():
            historia.append(Paragraph(_escapar(linea), cuerpo))
        i += 1
    return historia


def _escapar(texto):
    return (texto.replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def principal():
    md = os.path.join(CARPETA, "MANUAL.md")
    pdf = os.path.join(CARPETA, "MANUAL.pdf")
    doc = SimpleDocTemplate(pdf, pagesize=letter,
                            leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                            title="Manual de Códice",
                            author="Códice")
    historia = construir_historia(leer_markdown(md))

    def pie(canvas, documento):
        canvas.saveState()
        canvas.setStrokeColor(DORADO)
        canvas.setLineWidth(0.8)
        canvas.line(2 * cm, 1.3 * cm, letter[0] - 2 * cm, 1.3 * cm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawString(2 * cm, 0.9 * cm, "Códice - Manual")
        canvas.drawRightString(letter[0] - 2 * cm, 0.9 * cm,
                               "Pagina {}".format(documento.page))
        canvas.restoreState()

    doc.build(historia, onFirstPage=pie, onLaterPages=pie)
    print("PDF generado:", pdf)


if __name__ == "__main__":
    principal()
