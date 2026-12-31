# -*- coding: utf-8 -*-
"""Motor de applications de escritorio con Qt6 (PySide6) para el lenguaje Codice.

Los widgets se posicionan de forma absoluta (colocar/dimensionar), igual que en
el motor clasico de Tkinter, para que el lenguaje tenga una unica forma de
diseñar aplicaciones.
"""

import os

try:
    from PySide6.QtCore import Qt, QTimer, Signal, QObject, QEvent, QSettings
    from PySide6.QtGui import (QAction, QColor, QFont, QIcon, QKeySequence,
                               QPen, QBrush, QPixmap, QShortcut, QTextCursor)
    from PySide6.QtWidgets import (
        QApplication, QCalendarWidget, QCheckBox, QColorDialog, QComboBox,
        QDateEdit, QDateTimeEdit, QDial, QDialog, QDoubleSpinBox, QFrame,
        QFileDialog, QGraphicsEllipseItem, QGraphicsLineItem,
        QGraphicsPixmapItem, QGraphicsRectItem, QGraphicsScene,
        QGraphicsSimpleTextItem, QGraphicsView, QGridLayout, QGroupBox,
        QHBoxLayout, QInputDialog, QLCDNumber, QLabel, QLineEdit, QListWidget,
        QMainWindow, QMenu, QMenuBar, QMessageBox, QProgressBar, QPushButton,
        QRadioButton, QScrollArea, QSlider, QSpinBox, QSplitter,
        QStackedWidget, QStatusBar, QTabWidget, QTableWidget, QTableWidgetItem,
        QTextEdit, QToolBar, QTreeWidget, QTreeWidgetItem,
        QVBoxLayout, QWidget,
    )
except Exception as _error:  # pragma: no cover
    raise ImportError("Qt6 (PySide6) no esta disponible: {}".format(_error))

# Nombres de color en espanol (mismos que la libreria escritorio).
# QColor no los conoce y los renderizaba como negro: todo el disenador
# salia oscuro e invisible. Se traducen antes de crear QPen/QBrush.
_COLORES = {
    "blanco": "white", "negro": "black", "rojo": "red", "verde": "green",
    "azul": "blue", "amarillo": "yellow", "gris": "gray", "gris_claro": "lightgray",
    "naranja": "orange", "morado": "purple", "rosa": "pink", "cian": "cyan",
    "marron": "brown", "dorado": "gold", "plata": "silver", "turquesa": "turquoise",
}


def _color(nombre):
    if nombre is None:
        return None
    return _COLORES.get(str(nombre), str(nombre))


class VentanaQt:
    """Ventana principal de Qt6 con widgets en posicion absoluta."""

    def __init__(self, titulo="Codice Qt6", ancho=800, alto=600):
        self.root = QMainWindow()
        self.root.setWindowTitle(titulo)
        self.root.resize(int(ancho), int(alto))
        self.central = QWidget(self.root)
        self.root.setCentralWidget(self.central)
        self.titulo = titulo
        self.temporizadores = {}
        self.metodos_codice = {
            "titulo": lambda v, texto: v.cambiar_titulo(texto),
            "mostrar": lambda v: v.mostrar(),
            "ejecutar": lambda v: v.ejecutar(),
            "cerrar": lambda v: v.cerrar(),
        }

    def cambiar_titulo(self, texto):
        self.root.setWindowTitle(str(texto))

    def mostrar(self):
        self.root.show()

    def cerrar(self):
        self.root.close()

    def ejecutar(self):
        self.root.show()
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        app.exec()


class DialogoQt(VentanaQt):
    def __init__(self, titulo="Codice Qt6", ancho=480, alto=320):
        self.root = QDialog()
        self.root.setWindowTitle(titulo)
        self.root.resize(int(ancho), int(alto))
        self.central = QWidget(self.root)
        self.root.setLayout(QVBoxLayout())
        self.root.layout().addWidget(self.central)
        self.titulo = titulo
        self.temporizadores = {}
        self.metodos_codice = {
            "titulo": lambda v, texto: v.cambiar_titulo(texto),
            "mostrar": lambda v: v.mostrar(),
            "ejecutar": lambda v: v.ejecutar(),
            "cerrar": lambda v: v.cerrar(),
        }

    def move(self, x, y):
        self.root.move(int(x), int(y))

    def resize(self, ancho, alto):
        self.root.resize(int(ancho), int(alto))

    def ejecutar(self):
        self.root.exec()


def _app():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def _padre_de(ventana):
    if isinstance(ventana, VentanaQt):
        return ventana.central
    if isinstance(ventana, QWidget):
        return ventana
    from interprete.errores import ErrorEjecucion
    raise ErrorEjecucion("No es una ventana de Qt6 valida")


def _invocar(interp, funcion):
    def ejecutar(*args):
        try:
            interp._llamar_funcion(funcion, [], None)
        except Exception as e:
            mensaje = e.texto() if hasattr(e, "texto") else str(e)
            QMessageBox.critical(None, "Error en el programa", mensaje)
    return ejecutar


# ------------------------------------------------------------------
# Ventanas
# ------------------------------------------------------------------
def aplicacion(interp, titulo="Codice Qt6", ancho=800, alto=600):
    _app()
    return VentanaQt(titulo, ancho, alto)


def dialogo(interp, titulo="Codice Qt6", ancho=480, alto=320):
    _app()
    return DialogoQt(titulo, ancho, alto)


def ventana_secundaria(interp, titulo="Codice", ancho=700, alto=520, padre=None):
    _app()
    v = VentanaQt(titulo, ancho, alto)
    if isinstance(padre, VentanaQt):
        # Mantenerla como ventana independiente (flag Window): sin el,
        # setParent la incrustaba como widget hijo y sus controles se
        # dibujaban encima de la ventana padre.
        v.root.setParent(padre.root, Qt.WindowType.Window)
        g = padre.root.geometry()
        v.root.move(g.x() + max(0, (g.width() - int(ancho)) // 2),
                    g.y() + max(0, (g.height() - int(alto)) // 2))
    return v


def ventana_mostrar(interp, ventana):
    ventana.mostrar()
    return True


def ventana_cerrar(interp, ventana):
    ventana.cerrar()
    return True


def ventana_titulo(interp, ventana):
    return ventana.titulo


def ventana_cambiar_titulo(interp, ventana, texto):
    ventana.cambiar_titulo(texto)
    return True


def ventana_tamano(interp, ventana):
    return [ventana.root.width(), ventana.root.height()]


# ------------------------------------------------------------------
# Widgets b\ud00e1sicos
# ------------------------------------------------------------------
def etiqueta(interp, ventana, texto=""):
    w = QLabel(str(texto), _padre_de(ventana))
    w.adjustSize()
    return w


def boton(interp, ventana, texto="", accion=None):
    w = QPushButton(str(texto), _padre_de(ventana))
    if accion is not None:
        w.clicked.connect(_invocar(interp, accion))
    return w


def campo(interp, ventana, texto=""):
    w = QLineEdit(str(texto), _padre_de(ventana))
    return w


def area(interp, ventana, texto="", alto=8):
    w = QTextEdit(str(texto), _padre_de(ventana))
    return w


def casilla(interp, ventana, texto="", accion=None):
    w = QCheckBox(str(texto), _padre_de(ventana))
    if accion is not None:
        w.stateChanged.connect(lambda *a: _invocar(interp, accion)())
    return w


def radio(interp, ventana, texto="", accion=None):
    w = QRadioButton(str(texto), _padre_de(ventana))
    if accion is not None:
        w.toggled.connect(lambda *a: _invocar(interp, accion)())
    return w


def desplegable(interp, ventana, elementos=None, accion=None):
    w = QComboBox(_padre_de(ventana))
    for e in (elementos or []):
        w.addItem(str(e))
    if accion is not None:
        w.currentIndexChanged.connect(lambda *a: _invocar(interp, accion)())
    return w


def lista(interp, ventana, elementos=None):
    w = QListWidget(_padre_de(ventana))
    for e in (elementos or []):
        w.addItem(str(e))
    return w


def barra(interp, ventana, maximo=100, valor=0):
    w = QProgressBar(_padre_de(ventana))
    w.setMaximum(int(maximo))
    w.setValue(int(valor))
    return w


def escala(interp, ventana, minimo=0, maximo=100, accion=None):
    w = QSlider(Qt.Orientation.Horizontal, _padre_de(ventana))
    w.setMinimum(int(minimo))
    w.setMaximum(int(maximo))
    if accion is not None:
        w.valueChanged.connect(lambda *a: _invocar(interp, accion)())
    return w


def deslizador_vertical(interp, ventana, minimo=0, maximo=100, accion=None):
    w = QSlider(Qt.Orientation.Vertical, _padre_de(ventana))
    w.setMinimum(int(minimo))
    w.setMaximum(int(maximo))
    if accion is not None:
        w.valueChanged.connect(lambda *a: _invocar(interp, accion)())
    return w


def dial(interp, ventana, minimo=0, maximo=100, accion=None):
    w = QDial(_padre_de(ventana))
    w.setMinimum(int(minimo))
    w.setMaximum(int(maximo))
    if accion is not None:
        w.valueChanged.connect(lambda *a: _invocar(interp, accion)())
    return w


def separador(interp, ventana, horizontal=True):
    w = QFrame(_padre_de(ventana))
    w.setFrameShape(QFrame.Shape.HLine if horizontal else QFrame.Shape.VLine)
    return w


def panel(interp, ventana, texto=""):
    w = QGroupBox(str(texto), _padre_de(ventana))
    return w


def marco(interp, ventana, texto=""):
    w = QGroupBox(str(texto), _padre_de(ventana))
    return w

def reporte(interp, ventana, texto=""):
    """Control de reporte: el PDF se genera al iniciar la aplicacion (nativos
    reporte_datos / reporte_lista). Muestra la cabecera del reporte."""
    w = QGroupBox(str(texto) if texto else "Reporte", _padre_de(ventana))
    return w


# ------------------------------------------------------------------
# Datos y contenedores
# ------------------------------------------------------------------
def tabla(interp, ventana, columnas=None):
    columnas = [str(c) for c in (columnas or ["Columna 1", "Columna 2"])]
    w = QTableWidget(_padre_de(ventana))
    w.setColumnCount(len(columnas))
    w.setHorizontalHeaderLabels(columnas)
    w.setRowCount(0)
    return w


def tabla_agregar(interp, tabla_control, valores):
    fila = tabla_control.rowCount()
    tabla_control.insertRow(fila)
    for i, valor in enumerate(valores):
        tabla_control.setItem(fila, i, QTableWidgetItem(str(valor)))
    return True


def tabla_limpiar(interp, tabla_control):
    tabla_control.setRowCount(0)
    return True


def arbol(interp, ventana, columnas=None):
    columnas = [str(c) for c in (columnas or ["Elemento"])]
    w = QTreeWidget(_padre_de(ventana))
    w.setHeaderLabels(columnas)
    return w


def arbol_agregar(interp, arbol_control, padre, texto):
    from PySide6.QtWidgets import QTreeWidgetItem
    if padre in ("", "raiz", "ra\u00edz"):
        return arbol_control.addTopLevelItem(QTreeWidgetItem([str(texto)]))
    return padre.addChild(QTreeWidgetItem([str(texto)]))


def pestanas(interp, ventana):
    return QTabWidget(_padre_de(ventana))


def pestana(interp, cuaderno, titulo):
    from PySide6.QtWidgets import QWidget
    pagina = QWidget()
    cuaderno.addTab(pagina, str(titulo))
    return pagina


def imagen_control(interp, ventana, ruta):
    from PySide6.QtGui import QPixmap
    w = QLabel(_padre_de(ventana))
    try:
        w.setPixmap(QPixmap(str(ruta)))
    except Exception:
        pass
    w.adjustSize()
    return w


def pestana_elegir(interp, cuaderno, indice):
    cuaderno.setCurrentIndex(int(indice))
    return True


def separador_widget(interp, ventana):
    return QFrame(_padre_de(ventana))


def apilador(interp, ventana):
    return QStackedWidget(_padre_de(ventana))


def divisor(interp, ventana, horizontal=True):
    w = QSplitter(Qt.Orientation.Horizontal if horizontal else Qt.Orientation.Vertical,
                  _padre_de(ventana))
    return w


class LienzoQt(QGraphicsView):
    """Lienzo de dibujo del Designer: escena con rectangulos, lineas, texto..."""

    senal_clic = Signal(int, int)
    senal_doble = Signal(int, int)
    senal_arrastrar = Signal(int, int)
    senal_soltar = Signal(int, int)

    def __init__(self, padre):
        super().__init__(padre)
        self.escena = QGraphicsScene(self)
        self.setScene(self.escena)
        self._items = []

    def _punto(self, evento):
        p = self.mapToScene(evento.pos())
        return int(p.x()), int(p.y())

    def mousePressEvent(self, evento):
        if evento.button() == Qt.MouseButton.LeftButton:
            x, y = self._punto(evento)
            self.senal_clic.emit(x, y)
        super().mousePressEvent(evento)

    def mouseDoubleClickEvent(self, evento):
        x, y = self._punto(evento)
        self.senal_doble.emit(x, y)
        super().mouseDoubleClickEvent(evento)

    def mouseMoveEvent(self, evento):
        if evento.buttons() & Qt.MouseButton.LeftButton:
            x, y = self._punto(evento)
            self.senal_arrastrar.emit(x, y)
        super().mouseMoveEvent(evento)

    def mouseReleaseEvent(self, evento):
        if evento.button() == Qt.MouseButton.LeftButton:
            x, y = self._punto(evento)
            self.senal_soltar.emit(x, y)
        super().mouseReleaseEvent(evento)

    def limpiar(self):
        self.escena.clear()
        self._items = []

    def linea(self, x1, y1, x2, y2, color="black", ancho=1):
        self._items.append(self.escena.addLine(
            float(x1), float(y1), float(x2), float(y2),
            QPen(QColor(_color(color)), float(ancho))))

    def rectangulo(self, x1, y1, x2, y2, relleno=None, borde="black", ancho=1):
        xa, ya = min(x1, x2), min(y1, y2)
        item = QGraphicsRectItem(float(xa), float(ya),
                                 float(abs(x2 - x1)), float(abs(y2 - y1)))
        item.setPen(QPen(QColor(_color(borde)), float(ancho)))
        item.setBrush(QBrush(QColor(_color(relleno))) if relleno
                      else Qt.BrushStyle.NoBrush)
        self.escena.addItem(item)
        self._items.append(item)

    def rectangulo_redondo(self, x1, y1, x2, y2, radio=4, relleno=None,
                           borde="black", ancho=1):
        from PySide6.QtGui import QPainterPath
        from PySide6.QtWidgets import QGraphicsPathItem
        xa, ya = min(x1, x2), min(y1, y2)
        ruta = QPainterPath()
        ruta.addRoundedRect(float(xa), float(ya), float(abs(x2 - x1)),
                            float(abs(y2 - y1)), float(radio), float(radio))
        item = QGraphicsPathItem(ruta)
        item.setPen(QPen(QColor(_color(borde)), float(ancho)))
        item.setBrush(QBrush(QColor(_color(relleno))) if relleno
                      else Qt.BrushStyle.NoBrush)
        self.escena.addItem(item)
        self._items.append(item)

    def ovalo(self, x1, y1, x2, y2, relleno=None, borde="black", ancho=1):
        xa, ya = min(x1, x2), min(y1, y2)
        item = QGraphicsEllipseItem(float(xa), float(ya),
                                    float(abs(x2 - x1)), float(abs(y2 - y1)))
        item.setPen(QPen(QColor(_color(borde)), float(ancho)))
        item.setBrush(QBrush(QColor(_color(relleno))) if relleno
                      else Qt.BrushStyle.NoBrush)
        self.escena.addItem(item)
        self._items.append(item)

    def arco(self, x1, y1, x2, y2, inicio=0, grados=90, relleno=None,
             borde="black", ancho=1):
        xa, ya = min(x1, x2), min(y1, y2)
        item = QGraphicsEllipseItem(float(xa), float(ya),
                                    float(abs(x2 - x1)), float(abs(y2 - y1)))
        item.setStartAngle(int(inicio) * 16)
        item.setSpanAngle(int(grados) * 16)
        item.setPen(QPen(QColor(_color(borde)), float(ancho)))
        item.setBrush(QBrush(QColor(_color(relleno))) if relleno
                      else Qt.BrushStyle.NoBrush)
        self.escena.addItem(item)
        self._items.append(item)

    def punto(self, x, y, color="black", radio=3):
        item = QGraphicsEllipseItem(float(x - radio), float(y - radio),
                                    float(radio * 2), float(radio * 2))
        item.setPen(QPen(QColor(_color(color)), 1))
        item.setBrush(QBrush(QColor(_color(color))))
        self.escena.addItem(item)
        self._items.append(item)

    def texto(self, x, y, contenido, color="black", tamano=12):
        item = QGraphicsSimpleTextItem(str(contenido))
        item.setPos(float(x), float(y))
        item.setBrush(QBrush(QColor(_color(color))))
        fuente = QFont()
        fuente.setPointSize(int(tamano))
        item.setFont(fuente)
        self.escena.addItem(item)
        self._items.append(item)

    def imagen(self, ruta, x=0, y=0):
        item = QGraphicsPixmapItem(QPixmap(str(ruta)))
        item.setPos(float(x), float(y))
        self.escena.addItem(item)
        self._items.append(item)


def _lienzo_de(control):
    if not isinstance(control, LienzoQt):
        from interprete.errores import ErrorEjecucion
        raise ErrorEjecucion("No es un lienzo valido")
    return control


def lienzo(interp, ventana, ancho=400, alto=300, fondo=None):
    w = LienzoQt(_padre_de(ventana))
    w.resize(int(ancho), int(alto))
    if fondo:
        w.setBackgroundBrush(QBrush(QColor(_color(fondo))))
        w.setStyleSheet("background-color: {};".format(_color(fondo)))
    return w


def lienzo_limpiar(interp, control):
    _lienzo_de(control).limpiar()
    return True


def lienzo_linea(interp, control, x1, y1, x2, y2, color="black", ancho=1):
    _lienzo_de(control).linea(x1, y1, x2, y2, color, ancho)
    return True


def lienzo_rectangulo(interp, control, x1, y1, x2, y2, relleno=None,
                      borde="black", ancho=1):
    _lienzo_de(control).rectangulo(x1, y1, x2, y2, relleno, borde, ancho)
    return True


def lienzo_rectangulo_redondo(interp, control, x1, y1, x2, y2, radio=4,
                              relleno=None, borde="black", ancho=1):
    _lienzo_de(control).rectangulo_redondo(x1, y1, x2, y2, radio, relleno,
                                           borde, ancho)
    return True


def lienzo_ovalo(interp, control, x1, y1, x2, y2, relleno=None,
                 borde="black", ancho=1):
    _lienzo_de(control).ovalo(x1, y1, x2, y2, relleno, borde, ancho)
    return True


def lienzo_arco(interp, control, x1, y1, x2, y2, inicio=0, grados=90,
                relleno=None, borde="black", ancho=1):
    _lienzo_de(control).arco(x1, y1, x2, y2, inicio, grados, relleno, borde, ancho)
    return True


def lienzo_punto(interp, control, x, y, color="black", radio=3):
    _lienzo_de(control).punto(x, y, color, radio)
    return True


def lienzo_texto(interp, control, x, y, contenido, color="black", tamano=12):
    _lienzo_de(control).texto(x, y, contenido, color, tamano)
    return True


def lienzo_imagen(interp, control, ruta, x=0, y=0):
    _lienzo_de(control).imagen(ruta, x, y)
    return True


def area_desplazable(interp, ventana):
    return QScrollArea(_padre_de(ventana))


def calendario(interp, ventana):
    return QCalendarWidget(_padre_de(ventana))


def fecha(interp, ventana):
    return QDateEdit(_padre_de(ventana))


def fecha_hora(interp, ventana):
    return QDateTimeEdit(_padre_de(ventana))


def numero_entero(interp, ventana, minimo=0, maximo=100, valor=0):
    w = QSpinBox(_padre_de(ventana))
    w.setMinimum(int(minimo))
    w.setMaximum(int(maximo))
    w.setValue(int(valor))
    return w


def numero_decimal(interp, ventana, minimo=0.0, maximo=100.0, valor=0.0):
    w = QDoubleSpinBox(_padre_de(ventana))
    w.setMinimum(float(minimo))
    w.setMaximum(float(maximo))
    w.setValue(float(valor))
    return w


def contador(interp, ventana, valor=0, digitos=3):
    w = QLCDNumber(_padre_de(ventana))
    w.display(int(valor))
    w.setDigitCount(int(digitos))
    return w


def barra_estado(interp, ventana, texto="Listo"):
    barra_w = ventana.root.statusBar()
    barra_w.showMessage(str(texto))
    return barra_w


# ------------------------------------------------------------------
# Posicion y tamano
# ------------------------------------------------------------------
def colocar(interp, control, x=None, y=None, ancho=None, alto=None):
    if x is not None:
        control.move(int(x), int(y or 0))
    if ancho is not None:
        control.resize(int(ancho), int(alto or control.height()))
    elif alto is not None:
        control.resize(int(control.width()), int(alto))
    return True


def dimensionar(interp, control, ancho, alto):
    control.resize(int(ancho), int(alto))
    return True


# ------------------------------------------------------------------
# Valores
# ------------------------------------------------------------------
def texto_de(interp, control):
    if isinstance(control, (QLineEdit, QTextEdit)):
        return control.toPlainText() if isinstance(control, QTextEdit) else control.text()
    if isinstance(control, (QLabel, QPushButton, QCheckBox, QRadioButton, QGroupBox)):
        return control.text()
    if isinstance(control, QComboBox):
        return control.currentText()
    if isinstance(control, QListWidget):
        item = control.currentItem()
        return item.text() if item is not None else ""
    if isinstance(control, QProgressBar):
        return str(control.value())
    if isinstance(control, (QSlider, QDial, QSpinBox, QDoubleSpinBox)):
        return str(control.value())
    if isinstance(control, QLCDNumber):
        return str(control.intValue())
    if isinstance(control, QTableWidget):
        fila = control.currentRow()
        return ", ".join(str(control.item(fila, c).text() if control.item(fila, c) else "")
                         for c in range(control.columnCount()))
    return ""


def establecer(interp, control, valor):
    if isinstance(control, (QLineEdit, QTextEdit)):
        if isinstance(control, QTextEdit):
            control.setPlainText(str(valor))
        else:
            control.setText(str(valor))
    elif isinstance(control, (QLabel, QPushButton, QCheckBox, QRadioButton, QGroupBox)):
        control.setText(str(valor))
    elif isinstance(control, QComboBox):
        control.setCurrentText(str(valor))
    elif isinstance(control, (QSlider, QDial, QSpinBox, QDoubleSpinBox)):
        control.setValue(float(valor))
    elif isinstance(control, QProgressBar):
        control.setValue(int(valor))
    elif isinstance(control, QLCDNumber):
        control.display(int(valor))
    elif isinstance(control, QTableWidget):
        tabla_agregar(interp, control, [valor])
    return True


def verificar(interp, control):
    if isinstance(control, QCheckBox):
        return control.isChecked()
    if isinstance(control, QRadioButton):
        return control.isChecked()
    return False


def marcar(interp, control, valor):
    control.setChecked(bool(valor))
    return True


# ------------------------------------------------------------------
# Listas y arboles
# ------------------------------------------------------------------
def lista_agregar(interp, lista_control, texto):
    lista_control.addItem(str(texto))
    return True


def lista_quitar(interp, lista_control, indice):
    lista_control.takeItem(int(indice))
    return True


def lista_vaciar(interp, lista_control):
    lista_control.clear()
    return True


def lista_indice(interp, lista_control):
    if isinstance(lista_control, QComboBox):
        return int(lista_control.currentIndex())
    return int(lista_control.currentRow())


def lista_texto(interp, lista_control, indice):
    if isinstance(lista_control, QComboBox):
        return lista_control.itemText(int(indice))
    item = lista_control.item(int(indice))
    return item.text() if item is not None else ""


def lista_seleccionar(interp, lista_control, indice):
    lista_control.setCurrentRow(int(indice))
    return True


def lista_evento(interp, lista_control, manejador):
    lista_control.currentItemChanged.connect(lambda *a: _invocar(interp, manejador)())
    return True


# ------------------------------------------------------------------
# Menus y barras
# ------------------------------------------------------------------
def menu(interp, ventana, nombre):
    cache = getattr(ventana, "_menus_qt", None)
    if cache is None:
        cache = {}
        ventana._menus_qt = cache
    if nombre in cache:
        return cache[nombre]
    barra_w = ventana.root.menuBar()
    for accion in barra_w.actions():
        if accion.text() == nombre:
            menu_w = accion.menu()
            cache[nombre] = menu_w
            return menu_w
    menu_w = QMenu(nombre, barra_w)
    barra_w.addMenu(menu_w)
    cache[nombre] = menu_w
    return menu_w


def opcion_menu(interp, ventana, nombre_menu, texto, accion):
    menu_w = menu(interp, ventana, nombre_menu)
    accion_w = QAction(str(texto), ventana.root)
    accion_w.triggered.connect(_invocar(interp, accion))
    menu_w.addAction(accion_w)
    return True


def barra_herramientas(interp, ventana, texto="Herramientas"):
    barra_w = QToolBar(str(texto), ventana.root)
    ventana.root.addToolBar(barra_w)
    return barra_w


def boton_barra(interp, barra_control, texto, accion):
    accion_w = QAction(str(texto), ventana=None)
    accion_w.triggered.connect(_invocar(interp, accion))
    barra_control.addAction(accion_w)
    return accion_w


# ------------------------------------------------------------------
# Eventos y dialogos
# ------------------------------------------------------------------
def evento(interp, control, nombre, accion):
    if isinstance(control, VentanaQt) and nombre == "redimensionar":
        filtro = _FiltroRedimension(interp, accion)
        control.root.installEventFilter(filtro)
        control._filtro_redimension = filtro
        return True
    if isinstance(control, LienzoQt):
        senales_lienzo = {"clic": "senal_clic", "doble_clic": "senal_doble",
                          "arrastrar": "senal_arrastrar", "soltar": "senal_soltar"}
        senal = senales_lienzo.get(nombre)
        if senal is None:
            from interprete.errores import ErrorEjecucion
            raise ErrorEjecucion("Evento desconocido: " + str(nombre))
        getattr(control, senal).connect(_invocar_evento(interp, accion))
        return True
    senales = {
        "clic": "clicked",
        "doble_clic": None,
        "cambio_texto": "textChanged",
        "tecla_enter": "returnPressed",
        "cambio": "currentIndexChanged",
        "cambio_valor": "valueChanged",
        "cambio_estado": "stateChanged",
        "elemento": "itemClicked",
    }
    senal = senales.get(nombre)
    if senal is None:
        from interprete.errores import ErrorEjecucion
        raise ErrorEjecucion("Evento de Qt6 desconocido: " + nombre)
    emisor = getattr(control, senal, None)
    if emisor is None:
        from interprete.errores import ErrorEjecucion
        raise ErrorEjecucion("Ese control no tiene el evento " + nombre)
    emisor.connect(lambda *a: _invocar(interp, accion)())
    return True


def mensaje(interp, ventana, titulo, texto):
    QMessageBox.information(ventana.root if isinstance(ventana, VentanaQt) else None,
                           str(titulo), str(texto))
    return True


def mensaje_error(interp, ventana, titulo, texto):
    QMessageBox.critical(ventana.root if isinstance(ventana, VentanaQt) else None,
                         str(titulo), str(texto))
    return True


def aviso(interp, ventana, titulo, texto):
    QMessageBox.warning(ventana.root if isinstance(ventana, VentanaQt) else None,
                        str(titulo), str(texto))
    return True


def pedir_carpeta(interp, ventana, titulo="Elegir carpeta"):
    from PySide6.QtWidgets import QFileDialog
    padre = ventana.root if isinstance(ventana, VentanaQt) else None
    return QFileDialog.getExistingDirectory(padre, str(titulo))


def pedir_texto(interp, ventana, titulo, etiqueta):
    texto, ok = QInputDialog.getText(
        ventana.root if isinstance(ventana, VentanaQt) else None, str(titulo), str(etiqueta))
    return texto if ok else ""


def pedir_numero(interp, ventana, titulo, etiqueta, valor=0):
    numero, ok = QInputDialog.getInt(
        ventana.root if isinstance(ventana, VentanaQt) else None, str(titulo),
        str(etiqueta), int(valor))
    return numero if ok else valor


def pedir_archivo(interp, ventana, titulo):
    ruta, _ = QFileDialog.getOpenFileName(
        ventana.root if isinstance(ventana, VentanaQt) else None, str(titulo))
    return ruta


def guardar_archivo(interp, ventana, titulo, nombre="archivo.txt"):
    ruta, _ = QFileDialog.getSaveFileName(
        ventana.root if isinstance(ventana, VentanaQt) else None, str(titulo), str(nombre))
    return ruta


def elegir_color(interp, ventana, titulo="Color"):
    from PySide6.QtWidgets import QColorDialog
    from PySide6.QtGui import QColor
    color = QColorDialog.getColor(QColor("blanco"),
                                  ventana.root if isinstance(ventana, VentanaQt) else None,
                                  str(titulo))
    return color.name() if color.isValid() else ""


def elegir_fuente(interp, ventana, titulo="Fuente"):
    from PySide6.QtWidgets import QFontDialog
    from PySide6.QtGui import QFont
    fuente, ok = QFontDialog.getFont(QFont("Segoe UI", 10),
                                     ventana.root if isinstance(ventana, VentanaQt) else None,
                                     str(titulo))
    return fuente.family() if ok else ""


# ------------------------------------------------------------------
# Ejecucion
# ------------------------------------------------------------------
def ejecutar(interp, ventana):
    ventana.ejecutar()
    return None


def salir(interp, codigo=0):
    app = QApplication.instance()
    if app is not None:
        app.quit()
    import sys
    sys.exit(int(codigo))


def ruta_recurso(interp, relativa):
    base = getattr(__import__("sys"), "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    candidatos = [os.path.join(base, relativa),
                  os.path.join(os.path.dirname(base), relativa)]
    for candidato in candidatos:
        # Archivos y tambien carpetas (librerias, assets, manual).
        if os.path.isfile(candidato) or os.path.isdir(candidato):
            return candidato
    return candidatos[0]


def icono_archivo(interp, ruta):
    return QIcon(str(ruta))


def temporizador(interp, ventana, milisegundos, accion, repetir=False):
    timer = QTimer(ventana.root)
    timer.setInterval(int(milisegundos))
    timer.setSingleShot(not repetir)
    timer.timeout.connect(_invocar(interp, accion))
    timer.start()
    identificador = len(ventana.temporizadores)
    ventana.temporizadores[identificador] = timer
    # Devolver el id para que temporizador_cancelar pueda detenerlo.
    return identificador


def temporizador_cancelar(interp, ventana, identificador):
    timer = ventana.temporizadores.pop(int(identificador), None)
    if timer is not None:
        timer.stop()
    return True


# ==================================================================
# Extras para el Designer (barra de opciones, arboles, consola, dialogos)
# ==================================================================
_ARBOL_IDS = {}
_ARBOL_CONTADOR = [0]


def caja(interp, ventana, texto=""):
    """Marco con titulo (equivalente a 'caja' del motor clasico)."""
    return marco(interp, ventana, texto)


def marco_plano(interp, ventana, fondo="#2d2d30", borde=None):
    """Marco plano sin titulo: barra de opciones y paneles."""
    w = QFrame(_padre_de(ventana))
    w.setStyleSheet("background-color: {}; border: 1px solid {};".format(
        _color(fondo), _color(borde) if borde else _color(fondo)))
    return w


def area_texto(interp, ventana, alto=8, texto=""):
    """Area de texto multilinea (alto en lineas)."""
    w = QTextEdit(_padre_de(ventana))
    if texto:
        w.setPlainText(str(texto))
    return w


def geometria(interp, control):
    if isinstance(control, VentanaQt):
        control = control.root
    return [int(control.x()), int(control.y()),
            int(control.width()), int(control.height())]


def tabla_vincular(interp, tabla_control, ruta, nombre_tabla, columnas=None):
    """Carga una tabla SQLite en el widget tabla (filas y encabezados)."""
    from interprete.sql import ConexionSQL
    from PySide6.QtWidgets import QTableWidgetItem
    conn = ConexionSQL(ruta)
    filas = conn.consultar('SELECT * FROM "{}"'.format(nombre_tabla))
    if columnas:
        cols = [str(c) for c in columnas]
    elif filas:
        cols = list(filas[0].keys())
    else:
        cols = [c["nombre"] for c in conn.columnas(nombre_tabla)]
    tabla_control.setColumnCount(len(cols))
    tabla_control.setHorizontalHeaderLabels(cols)
    tabla_control.setRowCount(0)
    for fila in filas:
        r = tabla_control.rowCount()
        tabla_control.insertRow(r)
        for j, c in enumerate(cols):
            valor = fila.get(c)
            tabla_control.setItem(r, j, QTableWidgetItem(
                "" if valor is None else str(valor)))
    return len(filas)


def lista_vincular(interp, control, ruta, nombre_tabla, columnas=None):
    """Llena una lista o desplegable con valores de una tabla SQLite.

    columnas puede ser un texto (una columna) o una lista de columnas
    (sus valores se unen con ' - '). Se toman valores distintos.
    """
    from interprete.sql import ConexionSQL
    if isinstance(columnas, str):
        columnas = [columnas]
    if not columnas:
        columnas = None
    conn = ConexionSQL(ruta)
    filas = conn.consultar('SELECT * FROM "{}"'.format(nombre_tabla))
    if columnas is None:
        columnas = [c["nombre"] for c in conn.columnas(nombre_tabla)][:1]
    valores = []
    vistos = set()
    for fila in filas:
        partes = [str(fila.get(c, "")) for c in columnas]
        valor = " - ".join(partes)
        if valor not in vistos:
            vistos.add(valor)
            valores.append(valor)
    control.clear()
    for v in valores:
        control.addItem(v)
    return len(valores)


def insertar_codigo(interp, area, texto):
    cursor = area.textCursor()
    cursor.insertText(str(texto))
    area.setTextCursor(cursor)
    return True


def control_visible(interp, control, activo):
    w = control.root if isinstance(control, VentanaQt) else control
    w.setVisible(bool(activo))
    return True


def tabla_celda(interp, tabla_control, fila, columna):
    item = tabla_control.item(int(fila), int(columna))
    return item.text() if item is not None else ""


def tabla_establecer_celda(interp, tabla_control, fila, columna, valor):
    from PySide6.QtWidgets import QTableWidgetItem
    tabla_control.setItem(int(fila), int(columna), QTableWidgetItem(str(valor)))
    return True


def tabla_contar_filas(interp, tabla_control):
    return tabla_control.rowCount()


def tabla_contar_columnas(interp, tabla_control):
    return tabla_control.columnCount()


def tabla_quitar_fila(interp, tabla_control, fila):
    tabla_control.removeRow(int(fila))
    return True


def tabla_fila_actual(interp, tabla_control):
    return tabla_control.currentRow()


def tabla_definir_columnas(interp, tabla_control, titulos):
    titulos = [str(t) for t in titulos]
    tabla_control.setColumnCount(len(titulos))
    tabla_control.setHorizontalHeaderLabels(titulos)
    tabla_control.setRowCount(0)
    return True


def tabla_titulo(interp, tabla_control, columna, titulo):
    if not isinstance(tabla_control, QTableWidget):
        from interprete.errores import ErrorEjecucion
        raise ErrorEjecucion("No es una tabla valida")
    col = int(columna)
    item = tabla_control.horizontalHeaderItem(col)
    if item is None:
        tabla_control.setHorizontalHeaderItem(col, QTableWidgetItem(str(titulo)))
    else:
        item.setText(str(titulo))
    return True


def _arbol_item(arbol_control, padre, texto):
    _ARBOL_CONTADOR[0] += 1
    identificador = _ARBOL_CONTADOR[0]
    # El padre puede llegar como id numerico (arbol_agregar_id): resolverlo
    # al item real antes de crear el hijo (antes fallaba con TypeError).
    if isinstance(padre, int):
        padre = _ARBOL_IDS.get(padre)
    if padre in (None, "", "raiz"):
        item = QTreeWidgetItem([str(texto)])
        arbol_control.addTopLevelItem(item)
    else:
        item = QTreeWidgetItem(padre, [str(texto)])
    item.setData(0, Qt.ItemDataRole.UserRole, identificador)
    _ARBOL_IDS[identificador] = item
    return identificador


def arbol_agregar_id(interp, arbol_control, padre, texto):
    return _arbol_item(arbol_control, padre, texto)


def arbol_limpiar(interp, arbol_control):
    # Purgar del registro global los ids de este arbol (antes se acumulaban
    # referencias a items muertos en cada rebuild).
    ids = set()

    def recoger(item):
        ids.add(item.data(0, Qt.ItemDataRole.UserRole))
        for i in range(item.childCount()):
            recoger(item.child(i))

    for i in range(arbol_control.topLevelItemCount()):
        recoger(arbol_control.topLevelItem(i))
    for ident in ids:
        _ARBOL_IDS.pop(ident, None)
    arbol_control.clear()
    return True


def arbol_seleccion(interp, arbol_control):
    item = arbol_control.currentItem()
    if item is None:
        return ""
    return item.data(0, Qt.ItemDataRole.UserRole) or ""


def arbol_texto_seleccion(interp, arbol_control):
    item = arbol_control.currentItem()
    return item.text(0) if item is not None else ""


def arbol_elegir(interp, arbol_control, iid):
    try:
        item = _ARBOL_IDS.get(int(iid))
    except (TypeError, ValueError):
        item = None
    if item is not None:
        arbol_control.setCurrentItem(item)
        arbol_control.scrollToItem(item)
    return True


def arbol_expander(interp, arbol_control):
    arbol_control.expandAll()
    return True


def arbol_evento(interp, arbol_control, manejador):
    arbol_control.currentItemChanged.connect(
        lambda *a: _invocar(interp, manejador)())
    return True


def cuaderno_actual(interp, cuaderno):
    return int(cuaderno.currentIndex())


def pestana_cerrar(interp, cuaderno, indice):
    idx = int(indice)
    widget = cuaderno.widget(idx)
    cuaderno.removeTab(idx)
    if widget is not None:
        widget.deleteLater()
    return True


def preguntar(interp, ventana, titulo, texto):
    padre = ventana.root if isinstance(ventana, VentanaQt) else None
    respuesta = QMessageBox.question(
        padre, str(titulo), str(texto),
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    return respuesta == QMessageBox.StandardButton.Yes


def menu_contextual(interp, ventana, opciones):
    padre = _padre_de(ventana)
    padre.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

    def mostrar(pos):
        menu_w = QMenu(padre)
        for opcion in opciones:
            etiqueta = str(opcion[0])
            if len(opcion) > 1:
                accion_w = QAction(etiqueta, padre)
                accion_w.triggered.connect(_invocar(interp, opcion[1]))
                menu_w.addAction(accion_w)
            else:
                accion_w = menu_w.addAction(etiqueta)
                accion_w.setEnabled(False)
        menu_w.exec(padre.mapToGlobal(pos))

    padre.customContextMenuRequested.connect(mostrar)
    return True


def tecla(interp, ventana, nombre, funcion):
    from PySide6.QtGui import QKeySequence, QShortcut
    if not isinstance(ventana, VentanaQt):
        from interprete.errores import ErrorEjecucion
        raise ErrorEjecucion("tecla() necesita una ventana de Qt6")
    atajo = QShortcut(QKeySequence(str(nombre)), ventana.root)
    atajo.activated.connect(_invocar(interp, funcion))
    return True


def zona_txt(interp, ventana, alto=8, texto="", scrollbar=True):
    w = QTextEdit(_padre_de(ventana))
    if texto:
        w.setPlainText(str(texto))
    return w


def consola_append(interp, area, texto):
    """Anexa una linea al final sin leer ni reescribir todo el texto.

    Inserta con formato por defecto para no heredar el rojo/negrita de
    un error previo (append() heredaba el formato del bloque anterior).
    """
    if not isinstance(area, QTextEdit):
        from interprete.errores import ErrorEjecucion
        raise ErrorEjecucion("El primer argumento debe ser un area de texto")
    from PySide6.QtGui import QTextCharFormat
    cursor = area.textCursor()
    cursor.movePosition(QTextCursor.MoveOperation.End)
    cursor.insertBlock()
    cursor.setCharFormat(QTextCharFormat())
    cursor.insertText(str(texto))
    area.setTextCursor(cursor)
    return True


def consola_error(interp, area, texto):
    if not isinstance(area, QTextEdit):
        from interprete.errores import ErrorEjecucion
        raise ErrorEjecucion("El primer argumento debe ser un area de texto")
    area.moveCursor(QTextCursor.End)
    formato = area.currentCharFormat()
    rojo = type(formato)(formato)
    rojo.setForeground(QColor("#f85149"))
    rojo.setFontWeight(QFont.Weight.Bold)
    area.setCurrentCharFormat(rojo)
    area.insertPlainText(str(texto) + "\n")
    # Restaurar el formato previo: el texto siguiente no debe salir rojo.
    area.setCurrentCharFormat(formato)
    area.moveCursor(QTextCursor.End)
    return True


def boton_icono(interp, ventana, ruta, texto="", accion=None):
    w = QPushButton(str(texto), _padre_de(ventana))
    w.setIcon(QIcon(str(ruta)))
    if accion is not None:
        w.clicked.connect(_invocar(interp, accion))
    return w


class _FiltroRedimension(QObject):
    def __init__(self, interp, funcion):
        super().__init__()
        self.interp = interp
        self.funcion = funcion

    def eventFilter(self, obj, evento):
        if evento.type() == QEvent.Type.Resize:
            try:
                self.interp._llamar_funcion(self.funcion, [], None)
            except Exception:
                pass
        return False


class _FiltroDoble(QObject):
    def __init__(self, interp, funcion):
        super().__init__()
        self.interp = interp
        self.funcion = funcion

    def eventFilter(self, obj, evento):
        if evento.type() == QEvent.Type.MouseButtonDblClick:
            try:
                x = int(evento.pos().x())
                y = int(evento.pos().y())
            except Exception:
                x, y = 0, 0
            try:
                _llamar_con_evento(self.interp, self.funcion, {"x": x, "y": y})
            except Exception:
                pass
        return False


def _llamar_con_evento(interp, funcion, e):
    """Llama al manejador con 'e' si acepta parametros; si no, sin argumentos."""
    declaracion = getattr(funcion, "declaracion", None)
    parametros = getattr(declaracion, "parametros", None)
    if parametros is not None and len(parametros) == 0:
        interp._llamar_funcion(funcion, [], None)
    else:
        interp._llamar_funcion(funcion, [("e", e)], None)


def doble_clic(interp, control, funcion):
    if isinstance(control, LienzoQt):
        # Pasar el evento con las coordenadas reales del doble clic.
        control.senal_doble.connect(_invocar_evento(interp, funcion))
        return True
    filtro = _FiltroDoble(interp, funcion)
    control.installEventFilter(filtro)
    control._filtro_doble = filtro
    return True


def _invocar_evento(interp, funcion, x=0, y=0):
    def ejecutar(*args):
        # Usar las coordenadas emitidas por la senal (antes se ignoraban
        # y el disenador siempre recibia x=0, y=0).
        ex, ey = x, y
        if len(args) >= 2:
            ex, ey = args[0], args[1]
        try:
            interp._llamar_funcion(funcion, [("e", {"x": ex, "y": ey})], None)
        except Exception as e:
            mensaje = e.texto() if hasattr(e, "texto") else str(e)
            QMessageBox.critical(None, "Error en el programa", mensaje)
    return ejecutar


# ------------------------------------------------------------------
# Nuevas utilidades (portapapeles, ajustes, layouts, accesos)
# ------------------------------------------------------------------
def portapapeles_copiar(interp, texto=""):
    _app().clipboard().setText(str(texto))
    return True


def portapapeles_pegar(interp):
    return _app().clipboard().text()


def ajustes_guardar(interp, clave, valor=""):
    config = QSettings("CodiOS", "CodiOS")
    config.setValue(str(clave), valor)
    config.sync()
    return True


def ajustes_recuperar(interp, clave, defecto=""):
    config = QSettings("CodiOS", "CodiOS")
    return config.value(str(clave), defecto)


def caja_vertical(interp, ventana):
    return QVBoxLayout(_padre_de(ventana))


def caja_horizontal(interp, ventana):
    return QHBoxLayout(_padre_de(ventana))


def rejilla(interp, ventana):
    return QGridLayout(_padre_de(ventana))


def agregar_a_caja(interp, caja, control):
    caja.addWidget(control)
    return True


def agregar_a_rejilla(interp, rejilla_control, control, fila=0, columna=0):
    rejilla_control.addWidget(control, int(fila), int(columna))
    return True


def icono_ventana(interp, ventana, ruta):
    icono = QIcon(str(ruta))
    if isinstance(ventana, VentanaQt):
        ventana.root.setWindowIcon(icono)
    elif isinstance(ventana, QWidget):
        ventana.setWindowIcon(icono)
    else:
        from interprete.errores import ErrorEjecucion
        raise ErrorEjecucion("No es una ventana de Qt6 valida")
    return True


def hiperenlace(interp, ventana, texto="", url=""):
    w = QLabel(_padre_de(ventana))
    w.setText('<a href="%s">%s</a>' % (str(url), str(texto)))
    w.setOpenExternalLinks(True)
    return w


def atajo_teclado(interp, ventana, tecla="", accion=None):
    acceso = QShortcut(QKeySequence(str(tecla)), _padre_de(ventana))
    if accion is not None:
        acceso.activated.connect(lambda *a: _invocar(interp, accion)())
    return acceso
