# -*- coding: utf-8 -*-
"""Generador de reportes en PDF para el lenguaje Codice (reportlab)."""

import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, ListFlowable, ListItem, PageBreak,
                                Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

from interprete.errores import ErrorEjecucion

AZUL = colors.HexColor("#0d2a54")
AZUL_CLARO = colors.HexColor("#1f5aa8")
DORADO = colors.HexColor("#c89b3c")
GRIS = colors.HexColor("#666666")


def _escapar(texto):
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


class ReportePDF:
    """Documento PDF con metodos en espanol: titulo, parrafo, tabla, guardar..."""

    def __init__(self, ruta, titulo="", pagina="carta", autor=""):
        self.ruta = ruta
        self.titulo_documento = titulo
        self.pagina = pagina
        self.autor = autor
        self.historia = []
        tamano = A4 if str(pagina).lower() in ("a4", "oficio") else letter
        try:
            self.doc = SimpleDocTemplate(
                ruta, pagesize=tamano, leftMargin=1.8 * cm,
                rightMargin=1.8 * cm, topMargin=1.6 * cm, bottomMargin=1.6 * cm,
                title=titulo, author=autor)
        except Exception as e:
            raise ErrorEjecucion("No se pudo crear el PDF: {}".format(e))

        estilos = getSampleStyleSheet()
        self.estilo_titulo = ParagraphStyle("CodiceTitulo", parent=estilos["Title"],
                                           fontSize=20, textColor=AZUL,
                                           spaceAfter=10)
        self.estilo_subtitulo = ParagraphStyle(
            "CodiceSubtitulo", parent=estilos["Normal"], fontSize=12,
            textColor=GRIS, alignment=TA_CENTER, spaceAfter=14)
        self.estilo_encabezado = ParagraphStyle(
            "CodiceEncabezado", parent=estilos["Heading2"], fontSize=13,
            textColor=AZUL_CLARO, spaceBefore=12, spaceAfter=6)
        self.estilo_parrafo = ParagraphStyle(
            "CodiceParrafo", parent=estilos["Normal"], fontSize=10,
            leading=14, spaceAfter=6, alignment=TA_LEFT)
        self.estilo_nota = ParagraphStyle(
            "CodiceNota", parent=estilos["Normal"], fontSize=9,
            leading=12, textColor=GRIS)
        self._paginas = []

        self.metodos_codice = {
            "titulo": lambda r, texto: r.titulo(texto),
            "subtitulo": lambda r, texto: r.subtitulo(texto),
            "encabezado": lambda r, texto: r.encabezado(texto),
            "parrafo": lambda r, texto: r.parrafo(texto),
            "texto": lambda r, texto: r.parrafo(texto),
            "nota": lambda r, texto: r.nota(texto),
            "linea": lambda r: r.linea(),
            "espacio": lambda r, n=6: r.espacio(n),
            "saltar_pagina": lambda r: r.saltar_pagina(),
            "saltar": lambda r: r.saltar_pagina(),
            "tabla": lambda r, filas, anchos=None: r.tabla(filas, anchos),
            "imagen": lambda r, ruta_imagen, ancho=None, alto=None:
                r.imagen(ruta_imagen, ancho, alto),
            "lista": lambda r, elementos: r.lista(elementos),
            "grafica_barras": lambda r, categorias, valores, titulo="":
                r.grafica_barras(categorias, valores, titulo=titulo),
            "grafica_lineas": lambda r, categorias, valores, titulo="":
                r.grafica_lineas(categorias, valores, titulo=titulo),
            "grafica_pastel": lambda r, categorias, valores, titulo="":
                r.grafica_pastel(categorias, valores, titulo=titulo),
            "guardar": lambda r: r.guardar(),
        }

    # ---- contenido ----
    def titulo(self, texto):
        self.historia.append(Paragraph(_escapar(texto), self.estilo_titulo))
        return self

    def subtitulo(self, texto):
        self.historia.append(Paragraph(_escapar(texto), self.estilo_subtitulo))
        return self

    def encabezado(self, texto):
        self.historia.append(Paragraph(_escapar(texto), self.estilo_encabezado))
        return self

    def parrafo(self, texto):
        self.historia.append(Paragraph(_escapar(texto), self.estilo_parrafo))
        return self

    def nota(self, texto):
        self.historia.append(Paragraph(_escapar(texto), self.estilo_nota))
        return self

    def linea(self):
        linea = Table([[""]], colWidths=[self.doc.width],
                      rowHeights=[0.02 * cm])
        linea.setStyle(TableStyle([
            ("LINEBELOW", (0, 0), (-1, -1), 0.8, DORADO),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        self.historia.append(linea)
        self.historia.append(Spacer(1, 6))
        return self

    def espacio(self, n=6):
        self.historia.append(Spacer(1, n))
        return self

    def saltar_pagina(self):
        self.historia.append(PageBreak())
        return self

    def saltar(self):
        return self.saltar_pagina()

    def tabla(self, filas, anchos=None):
        if not filas:
            return self
        datos = [[Paragraph(_escapar(celda), self.estilo_parrafo)
                  for celda in fila] for fila in filas]
        try:
            tabla = Table(datos, colWidths=anchos, repeatRows=1)
        except Exception as e:
            raise ErrorEjecucion("No se pudo armar la tabla: {}".format(e))
        estilo = [
            ("BACKGROUND", (0, 0), (-1, 0), AZUL),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#bbbbbb")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#f2f5fa")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]
        tabla.setStyle(TableStyle(estilo))
        self.historia.append(tabla)
        self.historia.append(Spacer(1, 8))
        return self

    def imagen(self, ruta_imagen, ancho=None, alto=None):
        if not os.path.isfile(ruta_imagen):
            raise ErrorEjecucion("No se encontro la imagen '{}'".format(ruta_imagen))
        try:
            self.historia.append(Image(ruta_imagen, width=ancho, height=alto))
            self.historia.append(Spacer(1, 6))
        except Exception as e:
            raise ErrorEjecucion("No se pudo insertar la imagen: {}".format(e))
        return self

    def lista(self, elementos):
        items = [ListItem(Paragraph(_escapar(x), self.estilo_parrafo), leftIndent=6)
                 for x in elementos]
        self.historia.append(ListFlowable(items, bulletType="bullet",
                                          start="square", leftIndent=14))
        self.historia.append(Spacer(1, 6))
        return self

    # ---- graficas ----
    def grafica_barras(self, categorias, valores, titulo=""):
        from reportlab.graphics.charts.barcharts import VerticalBarChart
        from reportlab.graphics.shapes import Drawing, String
        ancho, alto = 460, 260
        dibujo = Drawing(ancho, alto)
        barras = VerticalBarChart()
        barras.x, barras.y = 45, 45
        barras.width, barras.height = ancho - 80, alto - 90
        barras.data = [list(valores)]
        barras.categoryAxis.categoryNames = [str(c) for c in categorias]
        barras.bars[0].fillColor = AZUL_CLARO
        maximo = max(valores) if valores else 1
        barras.valueAxis.valueMin = 0
        barras.valueAxis.valueMax = maximo * 1.15 if maximo else 1
        barras.categoryAxis.labels.dy = -5
        barras.categoryAxis.labels.fontSize = 8
        dibujo.add(barras)
        if titulo:
            dibujo.add(String(ancho / 2, alto - 16, str(titulo),
                              textAnchor="middle", fontSize=11, fillColor=AZUL))
        self.historia.append(dibujo)
        self.historia.append(Spacer(1, 8))
        return self

    def grafica_lineas(self, categorias, valores, titulo=""):
        from reportlab.graphics.charts.linecharts import HorizontalLineChart
        from reportlab.graphics.shapes import Drawing, String
        ancho, alto = 460, 260
        dibujo = Drawing(ancho, alto)
        lineas = HorizontalLineChart()
        lineas.x, lineas.y = 45, 40
        lineas.width, lineas.height = ancho - 80, alto - 85
        lineas.data = [list(valores)]
        lineas.categoryAxis.categoryNames = [str(c) for c in categorias]
        lineas.lines[0].strokeColor = AZUL_CLARO
        lineas.lines[0].strokeWidth = 2
        maximo = max(valores) if valores else 1
        minimo = min(valores) if valores else 0
        lineas.valueAxis.valueMin = 0 if minimo >= 0 else minimo * 1.1
        lineas.valueAxis.valueMax = maximo * 1.15 if maximo else 1
        lineas.categoryAxis.labels.dy = -5
        lineas.categoryAxis.labels.fontSize = 8
        dibujo.add(lineas)
        if titulo:
            dibujo.add(String(ancho / 2, alto - 14, str(titulo),
                              textAnchor="middle", fontSize=11, fillColor=AZUL))
        self.historia.append(dibujo)
        self.historia.append(Spacer(1, 8))
        return self

    def grafica_pastel(self, categorias, valores, titulo=""):
        from reportlab.graphics.charts.piecharts import Pie
        from reportlab.graphics.shapes import Drawing, String
        ancho, alto = 420, 300
        dibujo = Drawing(ancho, alto)
        pastel = Pie()
        pastel.x = 140
        pastel.y = 40
        pastel.width = 160
        pastel.height = 160
        pastel.data = list(valores)
        pastel.labels = [str(c) for c in categorias]
        pastel.sideLabels = 1
        pastel.simpleLabels = 0
        try:
            from reportlab.lib import colors as _colores
            paleta = [_colores.HexColor(c) for c in
                      ("#1f5aa8", "#c89b3c", "#4caf7d", "#b0524f", "#7d5ba6",
                       "#3aa6a6", "#d98c3f", "#5a7fb5")]
            for i in range(len(valores)):
                pastel.slices[i].fillColor = paleta[i % len(paleta)]
        except Exception:
            pass
        dibujo.add(pastel)
        if titulo:
            dibujo.add(String(ancho / 2, alto - 12, str(titulo),
                              textAnchor="middle", fontSize=11, fillColor=AZUL))
        self.historia.append(dibujo)
        self.historia.append(Spacer(1, 8))
        return self

    # ---- salida ----
    def _pie(self, canvas, documento):
        canvas.saveState()
        canvas.setStrokeColor(DORADO)
        canvas.setLineWidth(0.7)
        canvas.line(1.8 * cm, 1.25 * cm, self.doc.pagesize[0] - 1.8 * cm, 1.25 * cm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(GRIS)
        if self.titulo_documento:
            canvas.drawString(1.8 * cm, 0.9 * cm, str(self.titulo_documento))
        canvas.drawRightString(self.doc.pagesize[0] - 1.8 * cm, 0.9 * cm,
                               "Pagina {}".format(documento.page))
        canvas.restoreState()

    def guardar(self):
        try:
            self.doc.build(self.historia, onFirstPage=self._pie,
                           onLaterPages=self._pie)
        except Exception as e:
            raise ErrorEjecucion("No se pudo guardar el PDF: {}".format(e))
        return self.ruta

    def __repr__(self):
        return "<reporte pdf {}>".format(self.ruta)
