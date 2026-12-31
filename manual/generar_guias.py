# -*- coding: utf-8 -*-
"""Genera los PDF de guia de publicacion y de comandos de compilacion."""
import os

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer

RAIZ = os.path.dirname(os.path.abspath(__file__))
DESTINO = RAIZ

ESTILOS = getSampleStyleSheet()
TITULO = ParagraphStyle("TituloCodice", parent=ESTILOS["Title"], fontSize=22, spaceAfter=12)
SUB = ParagraphStyle("Sub", parent=ESTILOS["Normal"], fontSize=12, textColor="#555555", spaceAfter=10)
H2 = ParagraphStyle("H2C", parent=ESTILOS["Heading2"], fontSize=15, spaceBefore=14, spaceAfter=6)
NORMAL = ParagraphStyle("NormalC", parent=ESTILOS["Normal"], fontSize=10.5, spaceAfter=5)
CODE = ParagraphStyle("CodeC", parent=ESTILOS["Code"], fontSize=9.5, backColor="#f0f0f0",
                      borderPadding=6, spaceAfter=8)


def lista(items):
    return ListFlowable(
        [ListItem(Paragraph(item, NORMAL), leftIndent=10) for item in items],
        bulletType="bullet", start="square", leftIndent=14)


def construir(nombre, bloques):
    ruta = os.path.join(DESTINO, nombre)
    documento = SimpleDocTemplate(ruta, pagesize=letter,
                                leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                                topMargin=1.6 * cm, bottomMargin=1.6 * cm,
                                title=nombre)
    historia = []
    for bloque in bloques:
        historia.append(bloque)
    documento.build(historia)
    return ruta


def publicar():
    bloques = [
        Paragraph("Guia para publicar Códice (y protegerlo)", TITULO),
        Paragraph("Version 1.0.0 - 2026", SUB),
        Paragraph("1. Protege tu obra antes de publicar", H2),
        lista([
            "Ya incluye la licencia MIT (LICENCIA.txt): define que cualquiera puede usarlo, "
            "pero el codigo sigue siendo tuyo.",
            "Guarda una copia de seguridad fechada (ZIP) antes de subir nada.",
            "Registra la fecha de creacion (documentacion, capturas, commits): sirve como prueba de autoria.",
            "Si no quieres revelar el codigo, publica solo los ejecutables y el manual; "
            "el repositorio puede ser privado.",
            "Publica con tu nombre o el de tu marca; evita usar marcas de otros.",
        ]),
        Paragraph("2. Prepara el lanzamiento", H2),
        lista([
            "Sube de version en CHANGELOG.md (p. ej. 1.0.0).",
            "Construye la release: python3 construir_todo.py",
            "Comprueba que el instalador funciona en un Windows limpio.",
            "Firma el instalador con un certificado de firma de codigo (OV/EV) "
            "para evitar el aviso de Windows.",
            "Genera los paquetes para Linux (AppImage) y macOS (.dmg) desde esos sistemas.",
        ]),
        Paragraph("3. Publica", H2),
        lista([
            "Crea un repositorio (GitHub) con README, capturas, licencia y ejemplos.",
            "Sube la pagina (pagina_web/) a GitHub Pages, Netlify o Vercel.",
            "Copia el instalador a pagina_web/descargas/.",
            "Redacta la release v1.0.0 con el instalador y el ZIP adjuntos.",
            "Comparte el enlace en foros y redes; recoge el primer feedback.",
        ]),
        Paragraph("4. Mantenimiento", H2),
        lista([
            "Responde los problemas y organiza las ideas en incidencias.",
            "Publica mejoras como 1.1.0, 1.2.0... y actualiza CHANGELOG.md.",
            "Revisa las librerias publicadas por la comunidad antes de incluirlas.",
        ]),
    ]
    return construir("GUIA_PUBLICAR.pdf", bloques)


def compilar():
    bloques = [
        Paragraph("Comandos de compilacion y librerias", TITULO),
        Paragraph("Códice 1.0.0", SUB),
        Paragraph("Compilar tus programas", H2),
        Paragraph("Códice compila un .codice a un ejecutable autocontenido con un "
                  "lanzador y las librerias incluidas.", NORMAL),
        Paragraph("codice compilar programa.codice --plataforma windows", CODE),
        Paragraph("codice compilar programa.codice --plataforma linux", CODE),
        Paragraph("codice compilar programa.codice --plataforma macos", CODE),
        Paragraph("El ejecutable se crea en la carpeta dist/. En Linux y macOS "
                  "se genera un binario sin extension; el comando debe ejecutarse "
                  "en el sistema de destino. Android requiere Buildozer (Linux) "
                  "o Termux; no se puede generar un .apk desde Windows.", NORMAL),
        Paragraph("Compilar desde Codice Designer", H2),
        lista([
            "Pulsa Compilar en la barra superior.",
            "Elige la plataforma en el desplegable y confirmar.",
            "El .exe se guarda en dist/<nombre>/.",
        ]),
        Paragraph("Librerias necesarias", H2),
        Paragraph("El compilador incluye automaticamente el interprete y las "
                  "librerias que usa tu programa. Las librerias del lenguaje son:", NORMAL),
        lista([
            "base_de_datos (SQLite), reportes_pdf y graficas (reportlab).",
            "escritorio (Tkinter) y qt6 (PySide6).",
            "matematicas, textos, listas, fechas, archivos, finanzas, datos_json, "
            "sistema, comandos, red, compresion, calculos.",
        ]),
        Paragraph("Descargar librerias", H2),
        Paragraph("codice publicar mimodulo.codice mimodulo", CODE),
        Paragraph("codice paquetes", CODE),
        Paragraph("codice instalar mimodulo", CODE),
        Paragraph("codice nueva-libreria nombre", CODE),
        Paragraph("Instalar Códice", H2),
        Paragraph("Ejecuta InstaladorCodice.exe; instala la terminal, las 15 "
                  "librerias, los ejemplos y el manual.", NORMAL),
        Paragraph("Documentacion", H2),
        Paragraph("codice docs  abre el manual en PDF. COMANDOS.md lista los "
                  "operadores y comandos.", NORMAL),
    ]
    return construir("COMANDOS_COMPILAR.pdf", bloques)


def repositorio():
    bloques = [
        Paragraph("Como subir el repositorio y monetizar", TITULO),
        Paragraph("Códice 1.0.0 - 2026", SUB),
        Paragraph("1. Crear el repositorio", H2),
        lista([
            "Crea una cuenta en github.com (o gitlab.com).",
            "Pulsa \"New repository\": nombre codice (o codice-lenguaje), "
            "descripcion breve, publico.",
            "Marca \"Add a README file\" solo si aun no tienes uno.",
            "No subas claves, contrasenias ni archivos .env: usa .gitignore.",
        ]),
        Paragraph("2. Subir el codigo (git)", H2),
        Paragraph("git init", CODE),
        Paragraph("git add .", CODE),
        Paragraph("git commit -m \"Códice 1.1.0: lenguaje en espanol\"", CODE),
        Paragraph("git branch -M main", CODE),
        Paragraph("git remote add origin https://github.com/TU_USUARIO/codice.git", CODE),
        Paragraph("git push -u origin main", CODE),
        Paragraph("Si no tienes git: instala git-scm.com y reinicia la terminal.", NORMAL),
        Paragraph("3. Publicar la pagina y las descargas", H2),
        lista([
            "Copia el instalador y los PDF a pagina_web/descargas/.",
            "En GitHub: Settings -> Pages -> Source: main /(root).",
            "La pagina queda en https://TU_USUARIO.github.io/codice/.",
            "Tambien puedes usar Netlify o Vercel arrastrando la carpeta.",
        ]),
        Paragraph("4. Crear la primera release", H2),
        lista([
            "En GitHub: Releases -> Draft a new release.",
            "Etiqueta: v1.1.0. Adjunta InstaladorCodice.exe y el ZIP.",
            "Escribe las novedades (CHANGELOG.md) y publica.",
        ]),
        Paragraph("5. Licencia y ganancias", H2),
        Paragraph("Tres caminos para cobrar sin cerrar el codigo:", NORMAL),
        lista([
            "Licencia semi-libre propia (LICENCIA_SEMILIBRE.txt): gratis para uso "
            "personal/educativo; el uso comercial requiere licencia de pago.",
            "Business Source License (BSL): el codigo es visible, pero el uso "
            "comercial esta restringido hasta una fecha; luego pasa a MIT/GPL.",
            "Doble licencia: MIT para la comunidad + licencia comercial con "
            "soporte y garantias.",
            "Ingresos extra: soporte, formacion, librerias premium y alojamiento "
            "de proyectos hechos con Códice.",
        ]),
        Paragraph("6. Proteger tu obra", H2),
        lista([
            "Conserva la licencia y una copia fechada del codigo (ZIP).",
            "Registra la fecha de creacion (documentacion y commits).",
            "No uses el nombre Códice en otro producto sin permiso.",
            "Revisa la licencia con un abogado antes de vender.",
        ]),
    ]
    return construir("GUIA_REPOSITORIO.pdf", bloques)


def subir():
    bloques = [
        Paragraph("Que subir y como: Códice", TITULO),
        Paragraph("Carpeta de publicacion - 2026", SUB),
        Paragraph("1. Que hay en la carpeta", H2),
        lista([
            "InstaladorCodice.exe: el instalador principal (el que descarga la gente).",
            "CodiceDesigner.exe, CodiceIDE.exe, codice.exe, DesinstaladorCodice.exe: "
            "programas sueltos, opcionales.",
            "manual/: MANUAL.pdf, GUIA_PUBLICAR.pdf, GUIA_REPOSITORIO.pdf, "
            "COMANDOS_COMPILAR.pdf, GUIA_SUBIR_CODICE.pdf.",
            "fuentes/: el codigo fuente (codice.py, interprete/, ide/, instalador/, "
            "pruebas/, assets/, ejemplos/, librerias/).",
            "pagina_web/: la web con descargas/ (instalador y PDF).",
            "README.md, LICENCIA_SEMILIBRE.txt, LICENCIA.txt, CHANGELOG.md, "
            "COMANDOS.md.",
        ]),
        Paragraph("2. Que subir al repositorio (GitHub)", H2),
        Paragraph("Sube el CODIGO, no los .exe (pesan cientos de MB y GitHub limita "
                  "los archivos de release a 2 GB):", NORMAL),
        lista([
            "fuentes/, ejemplos/, librerias/, manual/, README.md, LICENCIA_SEMILIBRE.txt, "
            ".gitignore, CHANGELOG.md, COMANDOS.md.",
            "pagina_web/ también puede ir, con la carpeta descargas/.",
        ]),
        Paragraph("git init", CODE),
        Paragraph("git add .", CODE),
        Paragraph("git commit -m \"Códice 1.1.0\"", CODE),
        Paragraph("git branch -M main", CODE),
        Paragraph("git remote add origin https://github.com/TU_USUARIO/codice.git", CODE),
        Paragraph("git push -u origin main", CODE),
        Paragraph("3. Donde van los .exe", H2),
        lista([
            "Copia InstaladorCodice.exe a pagina_web/descargas/ (ya esta).",
            "GitHub: Releases -> Draft a new release -> etiqueta v1.1.0.",
            "Adjunta InstaladorCodice.exe y el ZIP de seguridad.",
            "Tambien puedes adjuntar los otros .exe si quieres ofrecerlos sueltos.",
            "GitHub Pages: Settings -> Pages -> Source: main /(root).",
        ]),
        Paragraph("4. Licencia y proteccion", H2),
        lista([
            "El repositorio lleva LICENCIA_SEMILIBRE.txt (uso comercial de pago).",
            "No subas claves, .env ni bases de datos de prueba.",
            "Conserva el ZIP fechado como prueba de autoría.",
            "Revisa la licencia con un abogado antes de cobrar.",
        ]),
    ]
    return construir("GUIA_SUBIR_CODICE.pdf", bloques)


if __name__ == "__main__":
    print(publicar())
    print(compilar())
    print(repositorio())
    print(subir())
