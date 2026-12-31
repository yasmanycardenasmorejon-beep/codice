# -*- coding: utf-8 -*-
"""Genera los iconos PNG de Codice Designer (32x32, fondo transparente)."""

import os
from PIL import Image, ImageDraw

SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "iconos")
os.makedirs(SALIDA, exist_ok=True)

TAM = 32
AZUL = (52, 120, 200, 255)
AZUL_OSC = (30, 80, 150, 255)
GRIS = (90, 90, 90, 255)
GRIS_CLARO = (200, 200, 200, 255)
BLANCO = (255, 255, 255, 255)
VERDE = (46, 160, 67, 255)
ROJO = (200, 60, 60, 255)
NEGRO = (40, 40, 40, 255)


def nuevo():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([7, 3, 25, 29], fill=BLANCO, outline=GRIS, width=2)
    d.line([17, 3, 25, 11], fill=GRIS, width=2)
    d.line([17, 11, 25, 11], fill=GRIS, width=2)
    d.line([11, 17, 23, 17], fill=AZUL, width=2)
    d.line([11, 22, 23, 22], fill=AZUL, width=2)
    return img


def abrir():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 7, 29, 26], fill=(230, 190, 90, 255), outline=GRIS, width=2)
    d.rectangle([3, 4, 15, 11], fill=(230, 190, 90, 255), outline=GRIS, width=2)
    d.line([5, 15, 27, 15], fill=BLANCO, width=2)
    d.line([5, 20, 27, 20], fill=BLANCO, width=2)
    return img


def guardar():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([5, 3, 27, 29], fill=(90, 130, 200, 255), outline=NEGRO, width=2)
    d.rectangle([8, 3, 24, 12], fill=(220, 220, 220, 255), outline=NEGRO, width=2)
    d.rectangle([8, 19, 24, 29], fill=BLANCO, outline=NEGRO, width=2)
    d.rectangle([12, 22, 20, 26], fill=AZUL, width=1)
    return img


def ver():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 6, 29, 26], fill=BLANCO, outline=GRIS, width=2)
    d.line([8, 12, 24, 12], fill=NEGRO, width=2)
    d.line([8, 17, 24, 17], fill=NEGRO, width=2)
    d.line([8, 22, 20, 22], fill=NEGRO, width=2)
    return img


def ejecutar():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([3, 3, 29, 29], fill=BLANCO, outline=VERDE, width=2)
    d.polygon([(12, 9), (12, 23), (23, 16)], fill=VERDE)
    return img


def marco():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([4, 4, 28, 28], outline=GRIS, width=3)
    d.rectangle([8, 8, 24, 24], outline=AZUL, width=2)
    return img


def boton():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 9, 29, 23], fill=GRIS_CLARO, outline=GRIS, width=2)
    d.line([8, 16, 24, 16], fill=NEGRO, width=2)
    return img


def etiqueta():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((9, 5), "A", fill=AZUL, font=None)
    d.line([5, 25, 27, 25], fill=GRIS, width=2)
    return img


def campo():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 9, 29, 23], fill=BLANCO, outline=GRIS, width=2)
    d.line([7, 11, 7, 21], fill=NEGRO, width=2)
    return img


def area():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 6, 29, 26], fill=BLANCO, outline=GRIS, width=2)
    for y in (11, 15, 19, 23):
        d.line([7, y, 25, y], fill=GRIS_CLARO, width=2)
    return img


def lista():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 5, 29, 27], fill=BLANCO, outline=GRIS, width=2)
    for y in (10, 16, 22):
        d.ellipse([7, y - 2, 11, y + 2], fill=AZUL)
        d.line([14, y, 26, y], fill=GRIS_CLARO, width=2)
    return img


def casilla():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([5, 5, 19, 19], fill=BLANCO, outline=GRIS, width=2)
    d.line([8, 12, 11, 16], fill=VERDE, width=2)
    d.line([11, 16, 18, 8], fill=VERDE, width=2)
    d.line([22, 12, 28, 12], fill=GRIS_CLARO, width=2)
    return img


def desplegable():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 8, 29, 24], fill=BLANCO, outline=GRIS, width=2)
    d.rectangle([20, 8, 29, 24], fill=GRIS_CLARO, outline=GRIS, width=2)
    d.polygon([(23, 15), (26, 15), (24, 19)], fill=NEGRO)
    d.line([7, 16, 18, 16], fill=GRIS_CLARO, width=2)
    return img


def barra_progreso():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 11, 29, 21], fill=BLANCO, outline=GRIS, width=2)
    d.rectangle([4, 12, 20, 20], fill=VERDE)
    return img


def lienzo():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 5, 29, 27], fill=BLANCO, outline=GRIS, width=2)
    d.line([7, 22, 14, 14], fill=AZUL, width=2)
    d.line([14, 14, 20, 19], fill=AZUL, width=2)
    d.line([20, 19, 26, 10], fill=AZUL, width=2)
    return img


def eliminar():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, 24, 28], fill=ROJO, outline=NEGRO, width=2)
    d.rectangle([5, 5, 27, 9], fill=ROJO, outline=NEGRO, width=2)
    d.line([13, 12, 13, 24], fill=BLANCO, width=2)
    d.line([19, 12, 19, 24], fill=BLANCO, width=2)
    return img


def ventana():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([4, 6, 28, 28], fill=BLANCO, outline=GRIS, width=2)
    d.rectangle([4, 6, 28, 13], fill=AZUL, outline=GRIS, width=1)
    d.rectangle([22, 7, 27, 12], fill=ROJO, outline=NEGRO, width=1)
    d.line([23, 8, 26, 11], fill=BLANCO, width=1)
    d.line([26, 8, 23, 11], fill=BLANCO, width=1)
    return img


def compilar():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([4, 12, 20, 28], fill=VERDE, outline=NEGRO, width=2)
    d.polygon([(22, 6), (22, 18), (29, 12)], fill=AZUL, outline=NEGRO)
    d.line([7, 18, 17, 18], fill=BLANCO, width=2)
    d.line([7, 23, 17, 23], fill=BLANCO, width=2)
    return img


def escala():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([4, 16, 28, 16], fill=GRIS, width=3)
    d.rectangle([12, 10, 20, 22], fill=AZUL, outline=NEGRO, width=2)
    d.line([16, 12, 16, 20], fill=BLANCO, width=2)
    return img


def pestanas():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 8, 29, 28], fill=BLANCO, outline=GRIS, width=2)
    d.rectangle([3, 8, 15, 17], fill=AZUL, outline=GRIS, width=1)
    d.rectangle([15, 8, 29, 17], fill=GRIS_CLARO, outline=GRIS, width=1)
    d.line([3, 17, 29, 17], fill=GRIS, width=2)
    return img


def separador():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([3, 16, 29, 16], fill=GRIS, width=2)
    for x in (8, 16, 24):
        d.ellipse([x - 2, 14, x + 2, 18], fill=GRIS)
    return img


def tabla():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 5, 29, 27], fill=BLANCO, outline=GRIS, width=2)
    d.line([3, 11, 29, 11], fill=AZUL, width=2)
    d.line([3, 16, 29, 16], fill=GRIS, width=1)
    d.line([3, 21, 29, 21], fill=GRIS, width=1)
    d.line([16, 5, 16, 27], fill=GRIS, width=1)
    return img


def arbol():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 5, 29, 27], fill=BLANCO, outline=GRIS, width=2)
    d.line([8, 9, 8, 13], fill=AZUL, width=2)
    d.line([8, 11, 14, 11], fill=AZUL, width=2)
    d.line([14, 8, 22, 8], fill=NEGRO, width=2)
    d.line([14, 14, 22, 14], fill=NEGRO, width=2)
    d.line([8, 19, 8, 23], fill=AZUL, width=2)
    d.line([8, 21, 14, 21], fill=AZUL, width=2)
    d.line([14, 18, 22, 18], fill=NEGRO, width=2)
    d.line([14, 24, 22, 24], fill=NEGRO, width=2)
    return img


def panel_icono():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([4, 6, 28, 28], fill=BLANCO, outline=GRIS, width=2)
    d.rectangle([4, 6, 28, 12], fill=GRIS_CLARO, outline=GRIS, width=1)
    return img


def radio_icono():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([6, 6, 20, 20], fill=BLANCO, outline=GRIS, width=2)
    d.ellipse([11, 11, 15, 15], fill=AZUL)
    d.line([23, 13, 28, 13], fill=GRIS_CLARO, width=2)
    return img


def imagen_icono():
    img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 6, 29, 26], fill=BLANCO, outline=GRIS, width=2)
    d.polygon([(6, 23), (14, 12), (20, 20), (24, 15), (27, 23)], fill=VERDE)
    d.ellipse([7, 9, 11, 13], fill=AZUL)
    return img


ICONOS = {
    "nuevo": nuevo, "abrir": abrir, "guardar": guardar, "ver": ver,
    "ejecutar": ejecutar, "marco": marco, "boton": boton, "etiqueta": etiqueta,
    "campo": campo, "area": area, "lista": lista, "casilla": casilla,
    "desplegable": desplegable, "barra": barra_progreso, "lienzo": lienzo,
    "eliminar": eliminar, "ventana": ventana, "compilar": compilar,
    "escala": escala, "pestanas": pestanas, "separador": separador,
    "tabla": tabla, "arbol": arbol, "panel": panel_icono, "radio": radio_icono,
    "imagen": imagen_icono,
}


def main():
    for nombre, funcion in ICONOS.items():
        ruta = os.path.join(SALIDA, nombre + ".png")
        funcion().save(ruta)
        print("generado", ruta)
    print("Total:", len(ICONOS), "iconos en", SALIDA)


if __name__ == "__main__":
    main()
