# -*- coding: utf-8 -*-
"""Aplicaciones de escritorio (Tkinter) para el lenguaje Codice.

Las funciones reciben el interprete como primer argumento y las llama el
propio interprete al ejecutar 'importar \"escritorio\"'.
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from interprete.errores import ErrorEjecucion


def aplicar_tema_oscuro():
    """Aplica un tema oscuro estilo Visual Studio a todos los widgets ttk."""
    colores = {
        "fondo": "#1e1e1e",
        "panel": "#252526",
        "borde": "#3c3c3c",
        "texto": "#e6e6e6",
        "acento": "#007acc",
        "seleccion": "#264f78",
    }
    estilo = ttk.Style()
    try:
        estilo.theme_use("clam")
    except Exception:
        pass
    fondo = colores["fondo"]
    panel = colores["panel"]
    borde = colores["borde"]
    texto = colores["texto"]
    acento = colores["acento"]
    seleccion = colores["seleccion"]
    estilo.configure(".", background=fondo, foreground=texto,
                     fieldbackground="#1e1e1e", bordercolor=borde,
                     lightcolor=panel, darkcolor=panel, insertcolor=texto)
    estilo.configure("TFrame", background=fondo)
    estilo.configure("TLabel", background=fondo, foreground=texto)
    estilo.configure("TLabelframe", background=panel, foreground=texto,
                     bordercolor=borde)
    estilo.configure("TLabelframe.Label", background=panel, foreground=texto)
    estilo.configure("TButton", background=panel, foreground=texto,
                     bordercolor=borde)
    estilo.map("TButton", background=[("active", "#2d2d30"), ("pressed", acento)],
               foreground=[("disabled", "#6a6a6a")])
    estilo.configure("TEntry", fieldbackground="#1e1e1e", foreground=texto,
                     insertcolor=texto, bordercolor=borde)
    estilo.configure("TCombobox", fieldbackground="#1e1e1e", background=panel,
                     foreground=texto, arrowcolor=texto)
    estilo.configure("TNotebook", background=fondo, bordercolor=borde)
    estilo.configure("TNotebook.Tab", background=panel, foreground=texto,
                     bordercolor=borde, padding=[10, 4])
    estilo.map("TNotebook.Tab", background=[("selected", acento)],
               foreground=[("selected", "#ffffff")])
    estilo.configure("Treeview", background="#1e1e1e", fieldbackground="#1e1e1e",
                     foreground=texto, bordercolor=borde)
    estilo.map("Treeview", background=[("selected", seleccion)],
               foreground=[("selected", "#ffffff")])
    estilo.configure("Treeview.Heading", background=panel, foreground=texto,
                     bordercolor=borde)
    estilo.configure("Vertical.TScrollbar", background=panel, troughcolor=fondo,
                     bordercolor=borde, arrowcolor=texto)
    estilo.configure("Horizontal.TScrollbar", background=panel, troughcolor=fondo,
                     bordercolor=borde, arrowcolor=texto)
    estilo.configure("TSeparator", background=borde)
    estilo.configure("TPanedwindow", background=fondo)
    return colores


class VentanaCodice:
    def __init__(self, titulo="Códice", ancho=800, alto=600, root=None):
        self.root = root if root is not None else tk.Tk()
        try:
            aplicar_tema_oscuro()
        except Exception:
            pass
        self.root.title(titulo)
        self.root.geometry("{}x{}".format(int(ancho), int(alto)))
        try:
            self.root.configure(background="#1e1e1e")
        except Exception:
            pass
        self.titulo = titulo
        self.temporizadores = {}
        self.metodos_codice = {
            "titulo": lambda v, texto: v.cambiar_titulo(texto),
            "mostrar": lambda v: v.mostrar(),
            "ejecutar": lambda v: v.ejecutar(),
            "cerrar": lambda v: v.cerrar(),
            "icono": lambda v, ruta: v.icono(ruta),
        }

    def cambiar_titulo(self, texto):
        self.titulo = texto
        self.root.title(texto)
        return self

    def mostrar(self):
        try:
            self.root.deiconify()
        except Exception:
            pass
        return self

    def ejecutar(self):
        self.root.mainloop()
        return self

    def cerrar(self):
        try:
            self.root.destroy()
        except Exception:
            pass
        return self

    def icono(self, ruta):
        try:
            if os.path.isfile(ruta):
                self.root.iconbitmap(ruta)
        except Exception:
            pass
        return self

    def _invocar(self, interp, funcion):
        def ejecutar(*args):
            try:
                interp._llamar_funcion(funcion, [], None)
            except Exception as e:
                mensaje = e.texto() if hasattr(e, "texto") else str(e)
                messagebox.showerror("Error en el programa", mensaje)
        return ejecutar


class MarcoCodice:
    """Adaptador para crear controles dentro de un marco o pestana."""

    def __init__(self, widget, interp=None):
        self.root = widget
        self.temporizadores = {}
        self.interp = interp

    def _invocar(self, interp, funcion):
        def ejecutar(*args):
            try:
                (self.interp or interp)._llamar_funcion(funcion, [], None)
            except Exception as e:
                mensaje = e.texto() if hasattr(e, "texto") else str(e)
                messagebox.showerror("Error en el programa", mensaje)
        return ejecutar


def _ventana_de(ventana, interp=None):
    if isinstance(ventana, VentanaCodice):
        return ventana
    if isinstance(ventana, tk.Widget):
        return MarcoCodice(ventana, interp)
    raise ErrorEjecucion("No es una ventana de escritorio valida")


def _opciones(widget, opciones):
    if not isinstance(opciones, dict):
        return
    if "fuente" in opciones:
        try:
            widget.config(font=(opciones["fuente"], int(opciones.get("tamano", 10))))
        except Exception:
            pass
    if "color" in opciones:
        try:
            widget.config(foreground=str(opciones["color"]))
        except Exception:
            pass
    if "fondo" in opciones:
        try:
            widget.config(background=str(opciones["fondo"]))
        except Exception:
            pass


# ------------------------------------------------------------------
# Ventanas
# ------------------------------------------------------------------
def ventana(interp, titulo="Códice", ancho=800, alto=600):
    return VentanaCodice(titulo, ancho, alto)


def ventana_secundaria(interp, titulo="Codice", ancho=700, alto=520, padre=None):
    root = tk.Toplevel(padre.root) if isinstance(padre, VentanaCodice) else tk.Toplevel()
    return VentanaCodice(titulo, ancho, alto, root=root)


def ventana_tamano(interp, ventana):
    v = _ventana_de(ventana, interp)
    try:
        v.root.update_idletasks()
    except Exception:
        pass
    return [v.root.winfo_width(), v.root.winfo_height()]


def ventana_maximizar(interp, ventana):
    v = _ventana_de(ventana, interp)
    try:
        v.root.state("zoomed")
    except Exception:
        try:
            v.root.attributes("-zoomed", True)
        except Exception:
            pass
    return True


def geometria(interp, control):
    try:
        control.update_idletasks()
    except Exception:
        pass
    return [control.winfo_manager(), control.winfo_x(), control.winfo_y(),
            control.winfo_width(), control.winfo_height()]


def ventana_hijos(interp, ventana):
    v = _ventana_de(ventana, interp)
    try:
        v.root.update_idletasks()
    except Exception:
        pass
    resultado = []
    for hijo in v.root.winfo_children():
        resultado.append(type(hijo).__name__)
    return resultado


def ventana_cerrar(interp, ventana):
    return _ventana_de(ventana, interp).cerrar()


def ventana_titulo(interp, ventana, texto):
    return _ventana_de(ventana, interp).cambiar_titulo(texto)


def ventana_mostrar(interp, ventana):
    return _ventana_de(ventana, interp).mostrar()


def ventana_ejecutar(interp, ventana):
    return _ventana_de(ventana, interp).ejecutar()


def ventana_icono(interp, ventana, ruta):
    return _ventana_de(ventana, interp).icono(ruta)


# ------------------------------------------------------------------
# Widgets
# ------------------------------------------------------------------
def etiqueta(interp, ventana, texto="", opciones=None):
    v = _ventana_de(ventana, interp)
    w = ttk.Label(v.root, text=texto)
    _opciones(w, opciones)
    w.pack(fill="x", padx=8, pady=2)
    return w


def marco(interp, ventana, texto=""):
    v = _ventana_de(ventana, interp)
    w = ttk.LabelFrame(v.root, text=texto)
    w.pack(fill="both", expand=True, padx=8, pady=6)
    return w


def marco_plano(interp, ventana, fondo="#2d2d30", borde=None):
    """Marco plano sin titulo: sirve de barra de opciones y paneles."""
    v = _ventana_de(ventana, interp)
    resalto = borde if borde else fondo
    w = tk.Frame(v.root, background=fondo,
                 highlightbackground=resalto,
                 highlightthickness=1 if borde else 0)
    w.pack(fill="both", expand=True, padx=0, pady=0)
    return w


def boton(interp, ventana, texto, accion, opciones=None):
    v = _ventana_de(ventana, interp)
    w = ttk.Button(v.root, text=texto, command=v._invocar(interp, accion))
    _opciones(w, opciones)
    w.pack(padx=8, pady=3)
    return w


def entrada(interp, ventana, texto=""):
    v = _ventana_de(ventana, interp)
    w = ttk.Entry(v.root)
    if texto:
        w.insert(0, str(texto))
    w.pack(fill="x", padx=8, pady=3)
    return w


def area_texto(interp, ventana, alto=8, texto=""):
    """Area de texto con numeros de linea a la izquierda."""
    return _area_con_numeros(interp, ventana, alto, texto)


def lista(interp, ventana, elementos=None):
    v = _ventana_de(ventana, interp)
    w = tk.Listbox(v.root, background="#1e1e1e", foreground="#e6e6e6",
                   selectbackground="#264f78", selectforeground="#ffffff",
                   relief="flat")
    for elemento in (elementos or []):
        w.insert("end", str(elemento))
    w.pack(fill="both", expand=True, padx=8, pady=3)
    return w


def barra(interp, ventana, maximo=100, valor=0):
    v = _ventana_de(ventana, interp)
    w = ttk.Progressbar(v.root, maximum=int(maximo), value=int(valor))
    w.pack(fill="x", padx=8, pady=3)
    return w


def pestanas(interp, ventana):
    v = _ventana_de(ventana, interp)
    w = ttk.Notebook(v.root)
    w.pack(fill="both", expand=True, padx=6, pady=6)
    return w


def pestana_anadir(interp, cuaderno, titulo):
    if not isinstance(cuaderno, ttk.Notebook):
        raise ErrorEjecucion("No es un conjunto de pestañas valido")
    marco_w = ttk.Frame(cuaderno)
    cuaderno.add(marco_w, text=titulo)
    return marco_w


def panel_control(interp, ventana, texto=""):
    v = _ventana_de(ventana, interp)
    w = ttk.LabelFrame(v.root, text=texto)
    w.pack(fill="both", expand=True, padx=6, pady=4)
    return w


def reporte(interp, ventana, texto=""):
    """Control de reporte: el PDF se genera al iniciar la aplicacion (nativos
    reporte_datos / reporte_lista). Muestra la cabecera del reporte."""
    v = _ventana_de(ventana, interp)
    w = ttk.LabelFrame(v.root, text=("Reporte: " + texto) if texto else "Reporte")
    w.pack(fill="both", expand=True, padx=6, pady=4)
    return w


def radio(interp, ventana, texto, accion=None):
    v = _ventana_de(ventana, interp)
    variable = tk.BooleanVar()
    w = ttk.Radiobutton(v.root, text=texto, variable=variable,
                        command=(v._invocar(interp, accion) if accion else None))
    w.pack(anchor="w", padx=8, pady=2)
    return w


def tabla(interp, ventana, columnas=None, titulos=None):
    v = _ventana_de(ventana, interp)
    columnas = [str(c) for c in (columnas or ["Columna 1", "Columna 2"])]
    w = ttk.Treeview(v.root, columns=columnas, show="headings", height=8)
    for indice, c in enumerate(columnas):
        titulo = str(titulos[indice]) if titulos and indice < len(titulos) else c
        w.heading(c, text=titulo)
        w.column(c, width=100, anchor="w")
    w.pack(fill="both", expand=True, padx=6, pady=4)
    return w


def tabla_titulo(interp, tabla_control, columna, titulo):
    if not isinstance(tabla_control, ttk.Treeview):
        raise ErrorEjecucion("No es una tabla valida")
    try:
        tabla_control.heading(str(columna), text=str(titulo))
    except Exception:
        pass
    return True


def tabla_agregar(interp, tabla_control, valores):
    if not isinstance(tabla_control, ttk.Treeview):
        raise ErrorEjecucion("No es una tabla valida")
    tabla_control.insert("", "end", values=[str(v) for v in valores])
    return True


def tabla_limpiar(interp, tabla_control):
    if not isinstance(tabla_control, ttk.Treeview):
        raise ErrorEjecucion("No es una tabla valida")
    for fila in tabla_control.get_children():
        tabla_control.delete(fila)
    return True


def arbol(interp, ventana):
    v = _ventana_de(ventana, interp)
    w = ttk.Treeview(v.root, show="tree headings", height=8)
    w.pack(fill="both", expand=True, padx=6, pady=4)
    return w


def arbol_agregar(interp, arbol_control, padre, texto):
    if not isinstance(arbol_control, ttk.Treeview):
        raise ErrorEjecucion("No es un arbol valido")
    return arbol_control.insert(padre, "end", text=str(texto))


def arbol_limpiar(interp, arbol_control):
    if not isinstance(arbol_control, ttk.Treeview):
        raise ErrorEjecucion("No es un arbol valido")
    for item in arbol_control.get_children():
        arbol_control.delete(item)
    return True


def arbol_expander(interp, arbol_control):
    if not isinstance(arbol_control, ttk.Treeview):
        raise ErrorEjecucion("No es un arbol valido")

    def expandir(item):
        arbol_control.item(item, open=True)
        for hijo in arbol_control.get_children(item):
            expandir(hijo)

    for item in arbol_control.get_children():
        expandir(item)
    return True


def arbol_seleccion(interp, arbol_control):
    if not isinstance(arbol_control, ttk.Treeview):
        return ""
    sel = arbol_control.selection()
    return sel[0] if sel else ""


def arbol_texto_seleccion(interp, arbol_control):
    if not isinstance(arbol_control, ttk.Treeview):
        return ""
    sel = arbol_control.selection()
    if not sel:
        return ""
    return arbol_control.item(sel[0], "text")


def arbol_elegir(interp, arbol_control, iid):
    if isinstance(arbol_control, ttk.Treeview):
        try:
            arbol_control.selection_set(str(iid))
            arbol_control.see(str(iid))
        except Exception:
            pass
    return True


def arbol_evento(interp, arbol_control, manejador):
    def invocar(*args):
        try:
            interp._llamar_funcion(manejador, [], None)
        except Exception as e:
            messagebox.showerror("Error en el programa", str(e))
    if isinstance(arbol_control, ttk.Treeview):
        arbol_control.bind("<<TreeviewSelect>>", invocar)
    return True


def barra_estado(interp, ventana, texto="Listo"):
    v = _ventana_de(ventana, interp)
    w = tk.Label(v.root, text=texto, anchor="w", background="#007acc",
                 foreground="#ffffff", relief="flat")
    w.pack(fill="x", side="bottom", padx=0, pady=0)
    return w


def imagen_control(interp, ventana, ruta):
    v = _ventana_de(ventana, interp)
    try:
        img = tk.PhotoImage(file=ruta)
    except Exception as e:
        raise ErrorEjecucion("No se pudo cargar la imagen: " + str(e))
    w = ttk.Label(v.root, image=img)
    w.codice_imagen = img
    w.pack(padx=6, pady=4)
    return w


def pestana_elegir(interp, cuaderno, indice):
    if not isinstance(cuaderno, ttk.Notebook):
        raise ErrorEjecucion("No es un conjunto de pestañas valido")
    try:
        cuaderno.select(int(indice))
    except Exception:
        pass
    return True


def menu_contextual(interp, ventana, opciones):
    v = _ventana_de(ventana, interp)
    menu = tk.Menu(v.root, tearoff=0)

    def invocar(opcion):
        def ejecutar():
            if len(opcion) > 1:
                interp._llamar_funcion(opcion[1], [], None)
        return ejecutar

    for opcion in opciones:
        etiqueta = str(opcion[0])
        if len(opcion) > 1:
            menu.add_command(label=etiqueta, command=invocar(opcion))
        else:
            menu.add_command(label=etiqueta, state="disabled")

    def mostrar(evento):
        try:
            menu.tk_popup(evento.x_root, evento.y_root)
        finally:
            try:
                menu.grab_release()
            except Exception:
                pass

    try:
        v.root.bind("<Button-3>", mostrar, add=True)
    except Exception:
        pass
    return menu


def pestana_cerrar(interp, cuaderno, indice):
    if not isinstance(cuaderno, ttk.Notebook):
        raise ErrorEjecucion("No es un conjunto de pestañas valido")
    try:
        idx = int(indice)
        paginas = list(cuaderno.tabs())
        if idx < 0 or idx >= len(paginas):
            return None
        pagina = paginas[idx]
        cuaderno.forget(idx)
        try:
            pagina.destroy()
        except Exception:
            pass
    except Exception:
        pass
    return None


def cuaderno_actual(interp, cuaderno):
    if not isinstance(cuaderno, ttk.Notebook):
        return 0
    try:
        return int(cuaderno.index("current"))
    except Exception:
        return 0


def casilla(interp, ventana, texto, accion=None):
    v = _ventana_de(ventana, interp)
    variable = tk.BooleanVar()
    w = ttk.Checkbutton(v.root, text=texto, variable=variable,
                        command=(v._invocar(interp, accion) if accion else None))
    w.pack(anchor="w", padx=8, pady=2)
    w.codice_variable = variable
    return w


def opcion(interp, ventana, elementos=None, accion=None):
    v = _ventana_de(ventana, interp)
    w = ttk.Combobox(v.root, values=[str(e) for e in (elementos or [])],
                     state="readonly")
    if elementos:
        w.current(0)
    if accion:
        w.bind("<<ComboboxSelected>>", v._invocar(interp, accion))
    w.pack(fill="x", padx=8, pady=3)
    return w


def escala(interp, ventana, minimo=0, maximo=100, accion=None):
    v = _ventana_de(ventana, interp)
    w = ttk.Scale(v.root, from_=int(minimo), to=int(maximo))
    if accion:
        w.bind("<ButtonRelease-1>", v._invocar(interp, accion))
    w.pack(fill="x", padx=8, pady=3)
    return w


def lienzo(interp, ventana, ancho=320, alto=220, fondo="white"):
    v = _ventana_de(ventana, interp)
    w = tk.Canvas(v.root, width=int(ancho), height=int(alto),
                  background=fondo)
    w.pack(fill="both", expand=True, padx=8, pady=6)
    return w


def menu(interp, ventana, nombre, accion=None):
    v = _ventana_de(ventana, interp)
    if not hasattr(v.root, "codice_menu"):
        v.root.codice_menu = tk.Menu(v.root)
        v.root.config(menu=v.root.codice_menu)
    submenu = tk.Menu(v.root.codice_menu, tearoff=0)
    if accion is not None:
        submenu.add_command(label=nombre, command=v._invocar(interp, accion))
    else:
        submenu.add_command(label=nombre)
    v.root.codice_menu.add_cascade(label=nombre, menu=submenu)
    return submenu


def menu_item(interp, ventana, nombre_menu, texto, accion):
    v = _ventana_de(ventana, interp)
    if not hasattr(v.root, "codice_menu"):
        raise ErrorEjecucion("Primero crea un menu con menu()")
    for indice in range(v.root.codice_menu.index("end") + 1):
        try:
            etiqueta = v.root.codice_menu.entrycget(indice, "label")
        except Exception:
            continue
        if etiqueta == nombre_menu:
            nombre_submenu = v.root.codice_menu.entrycget(indice, "menu")
            submenu = v.root.nametowidget(nombre_submenu)
            submenu.add_command(label=texto, command=v._invocar(interp, accion))
            return True
    raise ErrorEjecucion("No existe el menu '{}'".format(nombre_menu))


# ------------------------------------------------------------------
# Consulta y escritura de controles
# ------------------------------------------------------------------
def _actualizar_lineas_numeros(numero, editor):
    try:
        texto = editor.get("1.0", "end-1c")
        if texto.endswith("\n"):
            texto = texto[:-1]
        total = texto.count("\n") + 1
    except Exception:
        return
    numero.configure(state="normal")
    numero.delete("1.0", "end")
    for i in range(1, total + 1):
        numero.insert("end", "{:>4}  ".format(i))
    numero.configure(state="disabled")


def _actualizar_altura_numero(numero, editor):
    try:
        h = editor.winfo_height()
        if h > 12:
            numero.configure(height=max(1, int(h / 14)))
    except Exception:
        pass


def _area_con_numeros(interp, ventana, alto=8, texto=""):
    """Crea un area de texto con numeros de linea a la izquierda."""
    v = _ventana_de(ventana, interp)
    master = v.root
    editor = tk.Text(master, height=int(alto), wrap="word",
                     background="#1e1e1e", foreground="#e6e6e6",
                     insertbackground="#ffffff", selectbackground="#264f78",
                     relief="flat")
    editor.pack(fill="both", expand=True, padx=8, pady=3)
    if texto:
        editor.insert("1.0", str(texto))
    numero = tk.Text(master, width=36, height=int(alto), font=("Consolas", 9),
                     background="#252526", foreground="#9b949e",
                     insertbackground="#9b949e", borderwidth=0,
                     highlightthickness=1, highlightbackground="#363636",
                     highlightcolor="#9b949e", selectbackground="#264f78",
                     relief="flat", wrap="none")
    numero.pack(side="left", fill="y", padx=(0, 4), pady=3)
    editor._linea_numero = numero
    editor.bind("<<Modified>>", lambda e=None:
                _actualizar_lineas_numeros(numero, editor))
    editor.bind("<Button-4>", lambda e=None: numero.yview_scroll(-1, "units"))
    editor.bind("<Button-5>", lambda e=None: numero.yview_scroll(1, "units"))
    editor.bind("<MouseWheel>", lambda e=None:
                numero.yview_scroll(-1 if e.delta > 0 else 1, "units"))
    numero.bind("<MouseWheel>", lambda e=None:
                editor.yview_scroll(-1 if e.delta > 0 else 1, "units"))
    numero.bind("<Button-4>", lambda e=None: editor.yview_scroll(-1, "units"))
    numero.bind("<Button-5>", lambda e=None: editor.yview_scroll(1, "units"))
    numero.bind("<Button-1>", lambda e=None: editor.focus_set())
    numero.bind("<Configure>", lambda e=None:
                _actualizar_altura_numero(numero, editor))
    return editor


def zona_txt(interp, ventana, alto=8, texto="", scrollbar=True):
    """Area de texto con barra de desplazamiento vertical."""
    v = _ventana_de(ventana, interp)
    root = v.root
    area = tk.Text(root, height=int(alto), wrap="word",
                   background="#1e1e1e", foreground="#e6e6e6",
                   insertbackground="#ffffff", selectbackground="#264f78",
                   relief="flat", borderwidth=0,
                   highlightthickness=1, highlightbackground="#363636",
                   highlightcolor="#9b949e")
    area.pack(fill="both", expand=True, padx=8, pady=3)
    if scrollbar:
        barra = tk.Scrollbar(root, orient="vertical", command=area.yview)
        barra.pack(side="right", fill="y")
        area.config(yscrollcommand=barra.set)
    if texto:
        area.insert("1.0", str(texto))
    return area


def consola_error(interp, area, texto):
    """Añade una linea de error con color rojo al area de consola."""
    if not isinstance(area, tk.Text):
        raise ErrorEjecucion("El primer argumento debe ser un area de texto")
    area.configure(state="normal")
    area.insert("end", texto + "\n")
    area.tag_add("error", "end-2l", "end-1l")
    area.tag_config("error", foreground="#f85149",
                    font=("Consolas", 9, "bold"))
    area.configure(state="disabled")
    area.see("end")
    return True
def texto_de(interp, control):
    if isinstance(control, (tk.Entry, ttk.Entry, ttk.Combobox)):
        return control.get()
    if isinstance(control, tk.Text):
        return control.get("1.0", "end-1c")
    if isinstance(control, (tk.Label, ttk.Label)):
        return control.cget("text")
    if isinstance(control, tk.Listbox):
        seleccion = control.curselection()
        if seleccion:
            return control.get(seleccion[0])
        return ""
    if isinstance(control, ttk.Checkbutton):
        return control.codice_variable.get()
    if isinstance(control, tk.Canvas):
        return None
    raise ErrorEjecucion("No se puede leer ese control")


def establecer_texto(interp, control, texto):
    if isinstance(control, (tk.Entry, ttk.Entry, ttk.Combobox)):
        control.delete(0, "end")
        control.insert(0, str(texto))
        return True
    if isinstance(control, tk.Text):
        control.delete("1.0", "end")
        control.insert("1.0", str(texto))
        return True
    if isinstance(control, (tk.Label, ttk.Label)):
        control.config(text=str(texto))
        return True
    raise ErrorEjecucion("No se puede escribir en ese control")


def lista_elementos(interp, control):
    if isinstance(control, tk.Listbox):
        return list(control.get(0, "end"))
    raise ErrorEjecucion("No es una lista valida")


def lista_establecer(interp, control, elementos):
    if isinstance(control, tk.Listbox):
        control.delete(0, "end")
        for elemento in elementos:
            control.insert("end", str(elemento))
        return True
    raise ErrorEjecucion("No es una lista valida")


def lista_seleccion(interp, control):
    if isinstance(control, tk.Listbox):
        seleccion = control.curselection()
        return list(seleccion)
    raise ErrorEjecucion("No es una lista valida")


def barra_valor(interp, control, valor):
    if isinstance(control, ttk.Progressbar):
        control["value"] = valor
        return True
    raise ErrorEjecucion("No es una barra de progreso")


def casilla_estado(interp, control):
    if isinstance(control, ttk.Checkbutton):
        return bool(control.codice_variable.get())
    raise ErrorEjecucion("No es una casilla valida")


# ------------------------------------------------------------------
# Dialogos
# ------------------------------------------------------------------
def mensaje(interp, titulo, texto):
    messagebox.showinfo(str(titulo), str(texto))
    return None


def aviso(interp, titulo, texto):
    messagebox.showwarning(str(titulo), str(texto))
    return None


def error_gui(interp, titulo, texto):
    messagebox.showerror(str(titulo), str(texto))
    return None


def preguntar(interp, titulo, texto):
    return messagebox.askyesno(str(titulo), str(texto))


def pedir_texto(interp, titulo, texto):
    from tkinter.simpledialog import askstring
    return askstring(str(titulo), str(texto)) or ""


def pedir_numero(interp, titulo, texto):
    from tkinter.simpledialog import askfloat
    valor = askfloat(str(titulo), str(texto))
    if valor is None:
        raise ErrorEjecucion("No se introdujo un numero")
    return valor


def pedir_entero(interp, titulo, texto):
    from tkinter.simpledialog import askinteger
    valor = askinteger(str(titulo), str(texto))
    if valor is None:
        raise ErrorEjecucion("No se introdujo un numero entero")
    return valor


def pedir_archivo(interp, titulo="Abrir", tipo=""):
    return filedialog.askopenfilename(title=str(titulo))


def guardar_archivo(interp, titulo="Guardar", nombre="archivo.txt"):
    return filedialog.asksaveasfilename(title=str(titulo),
                                        initialfile=str(nombre),
                                        defaultextension=".txt")


def elegir_color(interp, titulo="Color"):
    from tkinter.colorchooser import askcolor
    valor = askcolor(title=str(titulo))
    return valor[1] if valor and valor[1] else None


# ------------------------------------------------------------------
# Temporizadores
# ------------------------------------------------------------------
def temporizador(interp, ventana, milisegundos, funcion, repetir=False):
    v = _ventana_de(ventana, interp)
    estado = {"activo": True, "id": None}

    def ejecutar():
        if not estado["activo"]:
            return
        try:
            interp._llamar_funcion(funcion, [], None)
        except Exception as e:
            mensaje = e.texto() if hasattr(e, "texto") else str(e)
            messagebox.showerror("Error en el programa", mensaje)
        if estado["activo"] and repetir:
            estado["id"] = v.root.after(int(milisegundos), ejecutar)

    estado["id"] = v.root.after(int(milisegundos), ejecutar)
    clave = str(estado["id"])
    v.temporizadores[clave] = estado
    return clave


def temporizador_cancelar(interp, ventana, clave):
    v = _ventana_de(ventana, interp)
    estado = v.temporizadores.get(str(clave))
    if estado:
        estado["activo"] = False
        try:
            v.root.after_cancel(str(clave))
        except Exception:
            pass
        return True
    return False


# ------------------------------------------------------------------
# Dibujo en el lienzo
# ------------------------------------------------------------------
def _lienzo_de(lienzo):
    if not isinstance(lienzo, tk.Canvas):
        raise ErrorEjecucion("No es un lienzo valido")
    return lienzo


def lienzo_limpiar(interp, lienzo):
    _lienzo_de(lienzo).delete("all")
    return True


def dibujar_linea(interp, lienzo, x1, y1, x2, y2, color="black", ancho=1):
    _lienzo_de(lienzo).create_line(x1, y1, x2, y2, fill=str(color),
                                   width=int(ancho))
    return True


def dibujar_rectangulo(interp, lienzo, x1, y1, x2, y2, relleno=None,
                       borde="black", ancho=1):
    opciones = {"outline": str(borde), "width": int(ancho)}
    if relleno is not None:
        opciones["fill"] = str(relleno)
    _lienzo_de(lienzo).create_rectangle(x1, y1, x2, y2, **opciones)
    return True


def dibujar_ovalo(interp, lienzo, x1, y1, x2, y2, relleno=None, borde="black",
                  ancho=1):
    opciones = {"outline": str(borde), "width": int(ancho)}
    if relleno is not None:
        opciones["fill"] = str(relleno)
    _lienzo_de(lienzo).create_oval(x1, y1, x2, y2, **opciones)
    return True


def dibujar_texto(interp, lienzo, x, y, texto, color="black", tamano=12):
    _lienzo_de(lienzo).create_text(x, y, text=str(texto), fill=str(color),
                                   font=("Consolas", int(tamano)))
    return True


def dibujar_imagen(interp, lienzo, ruta, x=0, y=0):
    if not os.path.isfile(ruta):
        raise ErrorEjecucion("No se encontro la imagen '{}'".format(ruta))
    try:
        from PIL import Image, ImageTk
        imagen = Image.open(ruta)
        foto = ImageTk.PhotoImage(imagen)
        _lienzo_de(lienzo).create_image(x, y, image=foto, anchor="nw")
        _lienzo_de(lienzo).codice_imagen = foto
        return True
    except Exception as e:
        raise ErrorEjecucion("No se pudo dibujar la imagen: {}".format(e))


def dibujar_punto(interp, lienzo, x, y, color="black", radio=3):
    _lienzo_de(lienzo).create_oval(x - radio, y - radio, x + radio, y + radio,
                                   fill=str(color), outline=str(color))
    return True


def dibujar_arco(interp, lienzo, x1, y1, x2, y2, inicio=0, grados=90,
                 relleno=None, borde="black", ancho=1):
    opciones = {"start": float(inicio), "extent": float(grados),
                "outline": str(borde), "width": int(ancho)}
    if relleno is not None:
        opciones["fill"] = str(relleno)
    _lienzo_de(lienzo).create_arc(x1, y1, x2, y2, **opciones)
    return True


# ------------------------------------------------------------------
# Posicionamiento exacto (place) y eventos
# ------------------------------------------------------------------
def lista_evento(interp, lista, funcion):
    def invocar(evento):
        try:
            interp._llamar_funcion(funcion, [], None)
        except Exception as e:
            messagebox.showerror("Error en el programa", str(e))
    try:
        lista.bind("<<ListboxSelect>>", invocar)
    except Exception:
        pass
    return True


def lista_agregar(interp, lista, texto):
    lista.insert("end", str(texto))
    return True


def lista_quitar(interp, lista, indice):
    lista.delete(int(indice))
    return True


def lista_vaciar(interp, lista):
    lista.delete(0, "end")
    return True


def lista_indice(interp, lista):
    seleccion = lista.curselection()
    return int(seleccion[0]) if seleccion else -1


def lista_texto(interp, lista, indice):
    return lista.get(int(indice))


def lista_seleccionar(interp, lista, indice):
    lista.selection_clear(0, "end")
    indice = int(indice)
    if indice >= 0:
        lista.selection_set(indice)
        lista.see(indice)
    return True


def ruta_recurso(interp, relativa):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    candidatos = [os.path.join(base, relativa),
                  os.path.join(os.path.dirname(base), relativa)]
    for candidato in candidatos:
        if os.path.isfile(candidato):
            return candidato
    return candidatos[0]


def boton_icono(interp, ventana, ruta, texto="", accion=None, compuesto="top"):
    v = _ventana_de(ventana, interp)
    imagen = tk.PhotoImage(file=ruta)
    if compuesto == "left":
        try:
            imagen = imagen.subsample(2, 2)
        except Exception:
            pass
    w = ttk.Button(v.root, image=imagen, text=texto, compound=compuesto)
    w.codice_imagen = imagen
    if accion is not None:
        w.config(command=v._invocar(interp, accion))
    return w


def foco(interp, control):
    try:
        control.focus_set()
    except Exception:
        pass
    return True


def separador(interp, ventana, horizontal=True):
    v = _ventana_de(ventana, interp)
    w = ttk.Separator(v.root, orient="horizontal" if horizontal else "vertical")
    w.pack(fill="x" if horizontal else "y", padx=8, pady=3)
    return w


def colocar(interp, control, x=None, y=None, ancho=None, alto=None):
    """Coloca un control con el gestor 'place' (posicion y tamano exactos)."""
    info = {}
    try:
        info = control.place_info()
    except Exception:
        info = {}

    def numero(valor):
        try:
            return float(valor)
        except (TypeError, ValueError):
            return None

    if x is None:
        x = numero(info.get("x"))
    if y is None:
        y = numero(info.get("y"))
    if ancho is None:
        ancho = numero(info.get("width"))
    if alto is None:
        alto = numero(info.get("height"))

    opciones = {}
    if x is not None:
        opciones["x"] = x
    if y is not None:
        opciones["y"] = y
    if ancho is not None:
        opciones["width"] = ancho
    if alto is not None:
        opciones["height"] = alto
    if not opciones:
        raise ErrorEjecucion("colocar() necesita al menos una posicion o tamano")
    try:
        control.pack_forget()
    except Exception:
        pass
    for gestor in ("grid", "place"):
        try:
            getattr(control, gestor + "_forget")()
        except Exception:
            pass
    control.place(**opciones)
    return True


def canvas_evento(interp, lienzo, nombre, funcion):
    enlaces = {
        "clic": "<Button-1>",
        "doble_clic": "<Double-Button-1>",
        "arrastrar": "<B1-Motion>",
        "soltar": "<ButtonRelease-1>",
        "mover": "<Motion>",
        "clic_derecho": "<Button-3>",
        "rueda": "<MouseWheel>",
    }
    secuencia = enlaces.get(nombre)
    if secuencia is None:
        raise ErrorEjecucion("Evento de lienzo desconocido: " + nombre)
    if not isinstance(lienzo, tk.Canvas):
        raise ErrorEjecucion("No es un lienzo valido")

    def invocar(evento):
        try:
            interp._llamar_funcion(
                funcion, [("e", {"x": evento.x, "y": evento.y,
                                 "widget": evento.widget})], None)
        except Exception as e:
            mensaje = e.texto() if hasattr(e, "texto") else str(e)
            messagebox.showerror("Error en el programa", mensaje)

    lienzo.bind(secuencia, invocar, add=True)
    return True


def tecla(interp, ventana, tecla_nombre, funcion):
    v = _ventana_de(ventana, interp)

    def invocar(_evento):
        try:
            interp._llamar_funcion(funcion, [], None)
        except Exception as e:
            mensaje = e.texto() if hasattr(e, "texto") else str(e)
            messagebox.showerror("Error en el programa", mensaje)

    v.root.bind("<{}>".format(tecla_nombre), invocar, add=True)
    return True
