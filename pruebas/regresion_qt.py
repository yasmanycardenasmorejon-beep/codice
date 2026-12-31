# -*- coding: utf-8 -*-
"""Regresion del motor Qt6 de Codice: senales con coordenadas reales,
temporizadores cancelables, purga de ids de arbol, consola y disenador.
No abre ventanas visibles (plataforma offscreen) ni entra en mainloop.
"""
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

try:
    from PySide6.QtWidgets import QApplication, QLabel
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
except Exception as e:
    print("SKIP regresion_qt: PySide6 no disponible ({})".format(e))
    sys.exit(0)

from interprete.interprete import Interprete
from interprete.valores import FuncionNativa
from interprete.parser import parsear
from interprete.nucleo import ejecutar_codigo
from interprete import qt

APP = QApplication.instance() or QApplication([])
RESULTADOS = []


def prueba(nombre, fn):
    try:
        detalle = fn()
        RESULTADOS.append((nombre, True, detalle or ""))
    except Exception as e:
        RESULTADOS.append((nombre, False, "{}: {}".format(type(e).__name__, str(e)[:120])))


def interp_con_manejador(codigo, eventos):
    interp = Interprete(salida=lambda t: None)
    interp.entorno_global.definir(
        "registrar", FuncionNativa("registrar", lambda x, y: eventos.append((x, y))))
    for s in parsear(codigo):
        interp.ejecutar(s, interp.entorno_global)
    return interp


def t_lienzo_clic_coordenadas():
    eventos = []
    interp = interp_con_manejador(
        "funcion manejador(e)\n registrar(e[\"x\"], e[\"y\"])\nfin", eventos)
    lienzo = qt.LienzoQt(None)
    fn = interp.entorno_global.obtener("manejador")
    qt.evento(interp, lienzo, "clic", fn)
    lienzo.senal_clic.emit(123, 456)
    assert eventos == [(123, 456)], eventos
    return "coordenadas reales"


def t_lienzo_doble_coordenadas():
    eventos = []
    interp = interp_con_manejador(
        "funcion manejador(e)\n registrar(e[\"x\"], e[\"y\"])\nfin", eventos)
    lienzo = qt.LienzoQt(None)
    fn = interp.entorno_global.obtener("manejador")
    qt.doble_clic(interp, lienzo, fn)
    lienzo.senal_doble.emit(7, 9)
    assert eventos == [(7, 9)], eventos
    return "evento con x/y"


def t_doble_clic_control():
    eventos = []
    interp = interp_con_manejador(
        "funcion manejador(e)\n registrar(e[\"x\"], e[\"y\"])\nfin", eventos)
    etiqueta = QLabel("hola")
    fn = interp.entorno_global.obtener("manejador")
    qt.doble_clic(interp, etiqueta, fn)
    ev = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(5, 6),
                     Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
                     Qt.KeyboardModifier.NoModifier)
    APP.sendEvent(etiqueta, ev)
    assert eventos == [(5, 6)], eventos
    return "evento con x/y"


def t_doble_clic_sin_parametros():
    llamadas = []
    interp = Interprete(salida=lambda t: None)
    interp.entorno_global.definir(
        "registrar", FuncionNativa("registrar", lambda: llamadas.append(1)))
    for s in parsear("funcion manejador()\n registrar()\nfin"):
        interp.ejecutar(s, interp.entorno_global)
    etiqueta = QLabel("hola")
    fn = interp.entorno_global.obtener("manejador")
    qt.doble_clic(interp, etiqueta, fn)
    ev = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(1, 2),
                     Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
                     Qt.KeyboardModifier.NoModifier)
    APP.sendEvent(etiqueta, ev)
    assert llamadas == [1], llamadas
    return "compatible sin parametros"


def t_temporizador_cancelable():
    interp = Interprete(salida=lambda t: None)
    ventana = qt.aplicacion(interp)
    fn = FuncionNativa("nada", lambda: None)
    ident = qt.temporizador(interp, ventana, 100000, fn, True)
    assert isinstance(ident, int), ident
    assert ident in ventana.temporizadores
    qt.temporizador_cancelar(interp, ventana, ident)
    assert ident not in ventana.temporizadores
    return "id devuelto y cancelado"


def t_arbol_ids_purga():
    interp = Interprete(salida=lambda t: None)
    ventana = qt.aplicacion(interp)
    arbol = qt.arbol(interp, ventana)
    ident = qt.arbol_agregar_id(interp, arbol, "raiz", "nodo")
    assert ident in qt._ARBOL_IDS
    qt.arbol_limpiar(interp, arbol)
    assert ident not in qt._ARBOL_IDS, "fuga de ids"
    return "registro purgado"


def t_consola_formato_restaurado():
    from PySide6.QtGui import QFont, QTextCursor
    interp = Interprete(salida=lambda t: None)
    ventana = qt.aplicacion(interp)
    area = qt.zona_txt(interp, ventana)
    qt.consola_error(interp, area, "fallo")
    qt.consola_append(interp, area, "texto normal")
    area.moveCursor(QTextCursor.End)
    formato = area.currentCharFormat()
    assert formato.fontWeight() != QFont.Weight.Bold, "el texto sigue en negrita"
    assert "fallo" in area.toPlainText() and "texto normal" in area.toPlainText()
    return "formato restaurado"


def t_menu_cache():
    interp = Interprete(salida=lambda t: None)
    ventana = qt.aplicacion(interp)
    m1 = qt.menu(interp, ventana, "Archivo")
    m2 = qt.menu(interp, ventana, "Archivo")
    assert m1 is m2
    return "menu reutilizado"


def t_tabla_agregar():
    interp = Interprete(salida=lambda t: None)
    ventana = qt.aplicacion(interp)
    tabla = qt.tabla(interp, ventana, ["a", "b"])
    qt.tabla_agregar(interp, tabla, [1, "dos"])
    assert tabla.rowCount() == 1
    assert tabla.item(0, 1).text() == "dos"
    return "fila insertada"


def t_qt6_wrapper_imagen():
    ejecutar_codigo(
        'importar "qt6" como qt\n'
        'variable v = qt.aplicacion()\n'
        'variable img = qt.imagen(v, "assets/logo.png")\n',
        salida=lambda t: None)
    return "wrapper imagen existe"


def t_disenador_parsea():
    with open(os.path.join(RAIZ, "ide", "disenador_codice.py"), encoding="utf-8") as f:
        fuente = f.read()
    sentencias = parsear(fuente)
    assert len(sentencias) > 100
    return "{} sentencias".format(len(sentencias))


def t_colores_espanol():
    from PySide6.QtGui import QColor
    lienzo = qt.LienzoQt(None)
    lienzo.rectangulo(0, 0, 10, 10, "blanco", "azul", 1)
    item = lienzo._items[-1]
    assert item.brush().color() == QColor("white"), item.brush().color().name()
    assert item.pen().color() == QColor("blue"), item.pen().color().name()
    lienzo.texto(0, 0, "hola", "negro", 10)
    assert lienzo._items[-1].brush().color() == QColor("black")
    return "colores reales"


def t_arbol_padre_id():
    interp = Interprete(salida=lambda t: None)
    ventana = qt.aplicacion(interp)
    arbol = qt.arbol(interp, ventana)
    raiz = qt.arbol_agregar_id(interp, arbol, "raiz", "Solucion")
    hijo = qt.arbol_agregar_id(interp, arbol, raiz, "ventana1")
    qt.arbol_agregar_id(interp, arbol, hijo, "boton1")
    assert arbol.topLevelItemCount() == 1, arbol.topLevelItemCount()
    top = arbol.topLevelItem(0)
    assert top.childCount() == 1, top.childCount()
    assert top.child(0).childCount() == 1, top.child(0).childCount()
    return "jerarquia completa"


def t_rectangulo_redondo():
    lienzo = qt.LienzoQt(None)
    lienzo.rectangulo_redondo(0, 0, 50, 20, 4, "blanco", "gris", 1)
    assert len(lienzo._items) == 1
    return "item creado"


def t_plantillas_validas():
    import json
    carpeta = os.path.join(RAIZ, "plantillas")
    archivos = [f for f in os.listdir(carpeta) if f.endswith(".json")]
    assert len(archivos) >= 3, archivos
    for f in archivos:
        with open(os.path.join(carpeta, f), encoding="utf-8") as fh:
            datos = json.load(fh)
        assert "ventanas" in datos and datos["ventanas"], f
        for v in datos["ventanas"]:
            assert "controles" in v and v["controles"], f
    return "{} plantillas".format(len(archivos))


def t_ventana_secundaria_independiente():
    interp = Interprete(salida=lambda t: None)
    padre = qt.aplicacion(interp, "Padre", 800, 600)
    hija = qt.ventana_secundaria(interp, "Hija", 400, 300, padre)
    assert hija.root.isWindow(), "la ventana secundaria debe ser top-level"
    assert hija.root.parent() is padre.root
    return "top-level con padre"


def main():
    prueba("lienzo_clic_coordenadas", t_lienzo_clic_coordenadas)
    prueba("lienzo_doble_coordenadas", t_lienzo_doble_coordenadas)
    prueba("doble_clic_control", t_doble_clic_control)
    prueba("doble_clic_sin_parametros", t_doble_clic_sin_parametros)
    prueba("temporizador_cancelable", t_temporizador_cancelable)
    prueba("arbol_ids_purga", t_arbol_ids_purga)
    prueba("consola_formato_restaurado", t_consola_formato_restaurado)
    prueba("menu_cache", t_menu_cache)
    prueba("tabla_agregar", t_tabla_agregar)
    prueba("qt6_wrapper_imagen", t_qt6_wrapper_imagen)
    prueba("disenador_parsea", t_disenador_parsea)
    prueba("colores_espanol", t_colores_espanol)
    prueba("arbol_padre_id", t_arbol_padre_id)
    prueba("rectangulo_redondo", t_rectangulo_redondo)
    prueba("plantillas_validas", t_plantillas_validas)
    prueba("ventana_secundaria_independiente", t_ventana_secundaria_independiente)
    pasaron = sum(1 for _, ok, _ in RESULTADOS if ok)
    for nombre, ok, detalle in RESULTADOS:
        print("{} {:32s} {}".format("OK  " if ok else "FALLO", nombre, detalle))
    print("\nResultado regresion_qt: {} pruebas, {} pasaron, {} fallaron".format(
        len(RESULTADOS), pasaron, len(RESULTADOS) - pasaron))
    return 0 if pasaron == len(RESULTADOS) else 1


if __name__ == "__main__":
    sys.exit(main())
