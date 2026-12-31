# -*- coding: utf-8 -*-
"""Genera el logo e icono de Codice con PIL."""

import os
from PIL import Image, ImageDraw, ImageFont

CARPETA = os.path.dirname(os.path.abspath(__file__))

AZUL = (13, 42, 84, 255)
AZUL_CLARO = (32, 90, 158, 255)
DORADO = (240, 196, 88, 255)
BLANCO = (240, 244, 250, 255)


def fuente(nombre, tamaño):
    candidatos = [
        "C:/Windows/Fonts/" + nombre,
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for c in candidatos:
        if os.path.isfile(c):
            try:
                return ImageFont.truetype(c, tamaño)
            except Exception:
                continue
    return ImageFont.load_default()


def redondear(draw, caja, radio, color):
    draw.rounded_rectangle(caja, radius=radio, fill=color)


def crear_logo(tamano=512):
    imagen = Image.new("RGBA", (tamano, tamano), (0, 0, 0, 0))
    d = ImageDraw.Draw(imagen)
    m = tamano * 0.04
    redondear(d, [m, m, tamano - m, tamano - m], tamano * 0.18, AZUL)
    # franja superior
    redondear(d, [m, m, tamano - m, tamano * 0.28], tamano * 0.18, AZUL_CLARO)
    d.rectangle([m, tamano * 0.2, tamano - m, tamano * 0.30], fill=AZUL_CLARO)

    # simbolo de codigo </>
    f_code = fuente("consola.ttf", int(tamano * 0.34))
    texto = "</>"
    bbox = d.textbbox((0, 0), texto, font=f_code)
    ancho = bbox[2] - bbox[0]
    alto = bbox[3] - bbox[1]
    x = tamano * 0.5 - ancho / 2 - bbox[0]
    y = tamano * 0.46 - alto / 2 - bbox[1]
    d.text((x, y), texto, font=f_code, fill=BLANCO)

    # letra C
    f_c = fuente("arialbd.ttf", int(tamano * 0.30))
    d.text((tamano * 0.16, tamano * 0.10), "C", font=f_c, fill=DORADO)
    # tres puntos de ventana
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = tamano * (0.62 + i * 0.10)
        cy = tamano * 0.135
        d.ellipse([cx, cy, cx + tamano * 0.035, cy + tamano * 0.035], fill=color)
    # borde dorado inferior
    d.rounded_rectangle([tamano * 0.18, tamano * 0.80,
                         tamano * 0.82, tamano * 0.84],
                        radius=tamano * 0.02, fill=DORADO)
    return imagen


def main():
    logo = crear_logo(512)
    logo.save(os.path.join(CARPETA, "logo.png"))
    logo.save(os.path.join(CARPETA, "logo_128.png"),
              size=(128, 128))
    icono = crear_logo(256)
    icono.save(os.path.join(CARPETA, "icono.ico"),
               sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
                      (64, 64), (128, 128), (256, 256)])
    print("logo.png, logo_128.png e icono.ico generados en", CARPETA)


if __name__ == "__main__":
    main()
