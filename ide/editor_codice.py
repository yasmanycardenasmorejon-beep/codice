# -*- coding: utf-8 -*-
"""Códice IDE: editor con resaltado de sintaxis, pestanas, explorador
y terminal integrada, con un layout similar a Visual Studio Code.

Estructura de la ventana:
    - Barra de herramientas arriba.
    - Panel vertical dividible:
        * Contenido (horizontal): Explorador a la izquierda + pestanas/editor.
        * Terminal abajo (se puede redimensionar arrastrando la divisora).
    - Barra de estado abajo.
"""

import os
import queue
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, simpledialog

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from interprete.errores import ErrorCodice  # noqa: E402
from interprete.interprete import Interprete  # noqa: E402
from interprete.nucleo import VERSION, NOMBRE, _esta_incompleto  # noqa: E402
from interprete.parser import parsear  # noqa: E402

PALABRAS_CLAVE = [
    "variable", "funcion", "fin", "si", "sino", "mientras", "para", "cada",
    "en", "retornar", "clase", "hereda", "importar", "como", "intentar",
    "atrapar", "finalmente", "lanzar", "romper", "continuar", "verdadero",
    "falso", "nulo", "y", "o", "no", "esto", "div", "mod", "crear",
]

INTEGRADAS = [
    "imprimir", "escribir", "leer", "tipo", "texto", "numero", "entero",
    "decimal", "logico", "longitud", "rango", "lista", "diccionario",
    "absoluto", "redondear", "maximo", "minimo", "suma", "producto", "raiz",
    "potencia", "exponencial", "logaritmo", "seno", "coseno", "tangente",
    "aleatorio", "entero_aleatorio", "ahora", "hoy", "reloj", "tiempo",
    "esperar", "salir", "error", "plataforma", "argumentos_programa",
    "variables_entorno", "obtener_variable_entorno", "ejecutar", "pi", "e",
    "leer_archivo", "escribir_archivo", "anexar_archivo", "existe_archivo",
    "es_carpeta", "crear_carpeta", "eliminar_archivo", "copiar_archivo",
    "mover_archivo", "listar_carpeta", "ruta_actual", "cambiar_carpeta",
    "ruta_base", "combinar_ruta", "nombre_archivo", "extension_archivo",
    "carpeta_padre", "ruta_completa", "tamano_archivo", "crear_fecha",
    "crear_fecha_hora", "sumar_dias", "restar_dias", "diferencia_dias",
    "dia_semana", "dia_anio", "semana_anio", "limpiar_pantalla",
    "json_codificar", "json_decodificar", "coincide", "extraer",
    "reemplazar", "argumentos",
]

# Colores tipo VS Code (tema oscuro)
FONDO = "#1e1e1e"
PANEL = "#252526"
BARRA = "#2d2d30"
DIVISOR = "#3c3c3c"
TEXTO = "#d4d4d4"
AZUL = "#007acc"
TEXTO_APAGADO = "#858585"
VERDE = "#4ec9b0"
AMARILLO = "#dcdcaa"
ROJO = "#f48771"

RUTA_ICONO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "assets", "logo.png")


def carpeta_recursos():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return base


def _carpeta_proyecto():
    """Carpeta raiz del proyecto, multiplataforma (Windows/macOS/Linux)."""
    if os.name == "nt" and os.path.isdir("D:/codice_lenguaje"):
        return "D:/codice_lenguaje"
    candidatos = [
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),  # padre de ide/ = raiz
        os.getcwd(),
        os.path.expanduser("~"),
    ]
    for c in candidatos:
        if os.path.isdir(os.path.join(c, "interprete")) or os.path.isfile(os.path.join(c, "codice.py")):
            return c
    return os.getcwd()


class EditorCodice(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre, bg=FONDO)
        # pestanas: [{"ruta": str|None, "contenido": str, "sucio": bool}, ...]
        self.pestanas = []
        self.indice_actual = None
        self._tab_refs = []
        self.cola = queue.Queue()
        self.interp = None
        self.ejecutando = False
        self.evento_entrada = threading.Event()
        self.valor_entrada = None
        self.buffer_consola = ""
        _proj = _carpeta_proyecto()
        if not os.path.isdir(_proj):
            _proj = os.path.join(carpeta_recursos(), "ejemplos")
        self.raiz_explorador = _proj
        self._construir()

    # ------------------------------------------------------------------
    def _construir(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.rowconfigure(2, weight=0)

        barra = self._barra_superior()
        barra.grid(row=0, column=0, sticky="ew")

        # dividor vertical: contenido arriba, panel inferior (abajo)
        self.vertical = tk.PanedWindow(self, orient="vertical", bg=DIVISOR,
                                      sashwidth=6, sashrelief="flat")
        self.vertical.grid(row=1, column=0, sticky="nsew")

        contenido = tk.Frame(self.vertical, bg=FONDO)
        horizontal = tk.PanedWindow(contenido, orient="horizontal", bg=DIVISOR,
                                   sashwidth=6, sashrelief="flat")
        horizontal.pack(fill="both", expand=True)

        actividad = self._panel_actividad(horizontal)
        horizontal.add(actividad, minsize=44, width=46)

        explorador = self._panel_explorador(horizontal)
        horizontal.add(explorador, minsize=180, width=240)

        editor = self._panel_editor(horizontal)
        horizontal.add(editor, minsize=500, width=820)

        abajo = self._panel_abajo(self.vertical)
        self.vertical.add(abajo, minsize=140, height=240)

        self._barra_estado()
        if not self.pestanas:
            self._mostrar_inicio()
        else:
            self._ocultar_inicio()
        self._actualizar_posicion()

        self.bind_all("<F5>", lambda e: self.ejecutar_archivo())
        self.bind_all("<Control-s>", lambda e: self.guardar())
        self.bind_all("<Control-o>", lambda e: self.abrir())
        self.bind_all("<Control-n>", lambda e: self.nuevo())
        self.bind_all("<Control-Shift-S>", lambda e: self.guardar_como())
        self.bind_all("<Control-l>", lambda e: self.limpiar_consola())
        self.bind_all("<Control-Return>", lambda e: self.ejecutar_archivo())
        self.bind_all("<Control-w>", lambda e: self._cerrar_actual())
        self.bind_all("<Control-Shift-P>", lambda e: self._comandos_rapidos())
        self.bind_all("<Control-z>", lambda e: self.editor.edit_undo())
        self.bind_all("<Control-y>", lambda e: self.editor.edit_redo())
        self.bind_all("<Control-Shift-Z>", lambda e: self.editor.edit_redo())
        self.bind_all("<F1>", lambda e: self._comandos_rapidos())
        self.bind_all("<Control-Shift-F>", lambda e: self._abrir_buscar())
        self._after_id = None
        self.after(80, self._procesar_cola)
        self.winfo_toplevel().protocol("WM_DELETE_WINDOW", self._al_cerrar)

    # ------------------------------------------------------------------
    # Barra de herramientas
    # ------------------------------------------------------------------
    def _barra_superior(self):
        barra = tk.Frame(self, bg=BARRA, height=32)
        barra.pack_propagate(False)
        try:
            from PIL import Image, ImageTk
            imagen = Image.open(RUTA_ICONO).resize((20, 20))
            self._logo = ImageTk.PhotoImage(imagen)
            tk.Label(barra, image=self._logo, bg=BARRA).pack(
                side="left", padx=(8, 4))
        except Exception:
            tk.Label(barra, text="C", bg=AZUL, fg="white",
                     font=("Ubuntu Sans", 10, "bold"), width=2).pack(
                side="left", padx=(8, 4))

        def menu(texto, comandos):
            mb = tk.Menubutton(barra, text=texto, bg=BARRA, fg="#dddddd",
                              relief="flat", font=("Ubuntu Sans", 9))
            mb.pack(side="left", pady=2)
            m = tk.Menu(mb, tearoff=0, bg=BARRA, fg="white",
                        activebackground=AZUL, activeforeground="white")
            for item in comandos:
                if item == "-":
                    m.add_separator()
                elif isinstance(item, tuple):
                    m.add_command(label=item[0], command=item[1])
                else:
                    m.add_command(label=item, state="disabled")
            mb.config(menu=m)
            mb.bind("<Enter>", lambda e, b=mb: b.config(bg="#3c3c3c"))
            mb.bind("<Leave>", lambda e, b=mb: b.config(bg=BARRA))
            return mb

        menu("Archivo", [
            ("Nuevo", self.nuevo), ("Abrir...", self.abrir),
            ("Abrir como texto...", self._abrir_texto_dialogo),
            ("Guardar", self.guardar), "-",
            ("Ejecutar (F5)", self.ejecutar_archivo),
            ("Detener", self.detener), "-",
            ("Salir", self.salir)])
        menu("Editar", [("Deshacer (Ctrl+Z)", lambda: self.editor.edit_undo()),
                       ("Rehacer (Ctrl+Y)", lambda: self.editor.edit_redo()),
                       "-", ("Refrescar explorador",
                        self._refrescar_explorador)])
        menu("Ver", [("Explorador", lambda: None), ("Editor de texto",
                        self._abrir_editor_texto), ("Terminal",
                        lambda: self._panel_abajo_y(1)), "-",
                       ("Limpiar terminal", self.limpiar_consola)])
        menu("Ejecutar", [("Ejecutar (F5)", self.ejecutar_archivo),
                          ("Detener", self.detener)])
        menu("Terminal", [("Nuevo archivo", self.nuevo),
                          ("Limpiar terminal", self.limpiar_consola)])
        menu("Ayuda", [("Ejemplos", self._submenu_ejemplos_menu),
                       ("Manual rapido", self.manual_rapido),
                       ("Acerca de", self.acerca_de)])

        acciones = tk.Frame(barra, bg=BARRA)
        acciones.pack(side="right", padx=6)

        def accion(texto, comando, fondo=AZUL):
            b = tk.Button(acciones, text=texto, command=comando, bg=fondo,
                         fg="white", activebackground="#1f8ad6",
                         activeforeground="white", relief="flat", bd=0,
                         font=("Ubuntu Sans", 9), padx=9, pady=3,
                         cursor="hand2")
            b.pack(side="left", padx=2)
            b.bind("<Enter>", lambda e, x=b: x.config(bg="#1f8ad6"))
            b.bind("<Leave>", lambda e, x=b, f=fondo: x.config(bg=f))
            return b

        accion("＋ Nuevo", self.nuevo, "#0e639e")
        accion("📂 Abrir", self.abrir, "#3a3d41")
        accion("💾 Guardar", self.guardar, "#3a3d41")
        accion("🗒 Texto", self._abrir_editor_texto, "#3a3d41")
        accion("▶ Ejecutar", self.ejecutar_archivo, "#0e639e")
        accion("⏹ Detener", self.detener, "#a12b2b")
        return barra

    def _submenu_ejemplos_menu(self):
        ventana = tk.Toplevel(self)
        ventana.title("Ejemplos")
        ventana.geometry("320x400")
        ventana.configure(bg=PANEL)
        lista = tk.Listbox(ventana, bg=PANEL, fg=TEXTO, selectbackground=AZUL,
                          relief="flat", font=("Ubuntu Mono", 10), bd=0)
        lista.pack(fill="both", expand=True, padx=6, pady=6)
        carpeta = os.path.join(carpeta_recursos(), "ejemplos")
        nombres = sorted(n for n in os.listdir(carpeta)
                         if n.endswith(".codice")) if os.path.isdir(carpeta) else []
        for n in nombres:
            lista.insert("end", n)
        if nombres:
            lista.selection_set(0)

            def abrir_sel(e=None):
                sel = lista.curselection()
                if sel:
                    self.abrir_pestaña(
                        os.path.join(carpeta, nombres[sel[0]]))
                    ventana.destroy()
            lista.bind("<Double-Button-1>", abrir_sel)
            lista.bind("<Return>", abrir_sel)
        return None

    def _panel_actividad(self, paned):
        marco = tk.Frame(paned, bg=BARRA)
        marco.columnconfigure(0, weight=1)
        marco.rowconfigure(0, weight=1)
        botones = [
            ("📁", "Explorador", lambda: self._refrescar_explorador()),
            ("🔍", "Buscar en el proyecto", self._abrir_buscar),
            ("▶", "Ejecutar (F5)", self.ejecutar_archivo),
            ("⏹", "Detener", self.detener),
            ("⚙", "Ajustes", self._abrir_ajustes),
        ]
        self.botones_actividad = []
        for i, (icono, tip, cmd) in enumerate(botones):
            b = tk.Button(marco, text=icono, command=cmd, bg=BARRA, fg="#c9c9c9",
                          relief="flat", bd=0, font=("Ubuntu Sans", 12),
                          activebackground="#3c3c3c", activeforeground="white",
                          width=2)
            b.grid(row=i, column=0, pady=6)
            b.bind("<Enter>", lambda e, x=b, t=tip: (x.config(bg="#3c3c3c"),
                                                    self._estado_tip(t)))
            b.bind("<Leave>", lambda e, x=b: (x.config(bg=BARRA),
                                             self._estado_tip("Listo")))
            self.botones_actividad.append(b)
        return marco

    def _estado_tip(self, texto):
        try:
            self.barra_estado.config(text=texto)
        except Exception:
            pass

    def _abrir_buscar(self):
        ventana = tk.Toplevel(self)
        ventana.title("Buscar en el proyecto")
        ventana.geometry("640x420")
        ventana.configure(bg=PANEL)
        marco = tk.Frame(ventana, bg=PANEL)
        marco.pack(fill="both", expand=True, padx=8, pady=8)
        entrada = tk.Entry(marco, bg=FONDO, fg=TEXTO, insertbackground="white",
                          relief="flat", font=("Ubuntu Mono", 11))
        entrada.pack(fill="x", pady=(0, 6))
        entrada.focus_set()

        caja = tk.Frame(marco, bg=PANEL)
        caja.pack(fill="both", expand=True)
        resultados = tk.Text(caja, bg="#1e1e1e", fg=TEXTO, wrap="none",
                             font=("Ubuntu Mono", 9), relief="flat", bd=0,
                             state="disabled")
        resultados.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(caja, orient="vertical", command=resultados.yview)
        scroll.pack(side="right", fill="y")
        resultados.config(yscrollcommand=scroll.set)

        def buscar(evento=None):
            texto = entrada.get().strip().lower()
            resultados.config(state="normal")
            resultados.delete("1.0", "end")
            if not texto:
                resultados.insert("end", "Escribe un termino para buscar.\n")
                resultados.config(state="disabled")
                return
            encontrados = 0
            ignorar = {".git", "node_modules", "__pycache__", "build", "dist",
                       ".venv", ".venv_linux"}
            for raiz, dirs, archivos in os.walk(self.raiz_explorador):
                dirs[:] = [d for d in dirs if d not in ignorar]
                for nombre in archivos:
                    if not nombre.endswith(".codice"):
                        continue
                    ruta = os.path.join(raiz, nombre)
                    try:
                        with open(ruta, "r", encoding="utf-8") as f:
                            lineas = f.read().splitlines()
                    except OSError:
                        continue
                    for numero, linea in enumerate(lineas, start=1):
                        if texto in linea.lower():
                            encontrados += 1
                            resultados.insert("end", "{}:{}: {}\n".format(
                                os.path.relpath(ruta, self.raiz_explorador),
                                numero, linea))
            if encontrados == 0:
                resultados.insert("end", "No se encontraron coincidencias.\n")
            resultados.config(state="disabled")

        def abrir_seleccion(evento=None):
            texto = resultados.get("sel.first", "sel.last")
            if not texto:
                return
            primer = texto.splitlines()[0] if texto.splitlines() else ""
            if ":" in primer:
                ruta = primer.split(":", 1)[0]
                if os.path.isfile(os.path.join(self.raiz_explorador, ruta)):
                    self.abrir_pestaña(os.path.join(self.raiz_explorador, ruta))
                    ventana.destroy()

        entrada.bind("<Return>", buscar)
        entrada.bind("<KeyRelease>", buscar)
        resultados.bind("<Double-Button-1>", abrir_seleccion)
        tk.Button(marco, text="Buscar", command=buscar, bg=AZUL, fg="white",
                  relief="flat", font=("Ubuntu Sans", 9), padx=10, pady=3,
                  activebackground="#1f8ad6", activeforeground="white").pack(
            side="right", pady=(0, 6))

    def _abrir_ajustes(self):
        ventana = tk.Toplevel(self)
        ventana.title("Ajustes")
        ventana.geometry("420x260")
        ventana.configure(bg=PANEL)
        marco = tk.Frame(ventana, bg=PANEL)
        marco.pack(fill="both", expand=True, padx=12, pady=12)

        tk.Label(marco, text="Tamaño de fuente del editor", bg=PANEL, fg=TEXTO,
                 font=("Ubuntu Sans", 10)).pack(anchor="w")
        tamano = tk.IntVar(value=11)
        escala = tk.Scale(marco, from_=8, to=20, orient="horizontal", variable=tamano,
                          bg=PANEL, fg=TEXTO, troughcolor="#3c3c3c",
                          highlightthickness=0, bd=0)
        escala.pack(fill="x")

        var_wrap = tk.BooleanVar(value=False)
        var_lineas = tk.BooleanVar(value=True)
        tk.Checkbutton(marco, text="Cortar lineas largas", variable=var_wrap,
                      bg=PANEL, fg=TEXTO, selectcolor=PANEL,
                      activebackground=PANEL, activeforeground=TEXTO,
                      font=("Ubuntu Sans", 10)).pack(anchor="w")
        tk.Checkbutton(marco, text="Mostrar numeros de linea", variable=var_lineas,
                      bg=PANEL, fg=TEXTO, selectcolor=PANEL,
                      activebackground=PANEL, activeforeground=TEXTO,
                      font=("Ubuntu Sans", 10)).pack(anchor="w")

        def aplicar():
            self.editor.config(font=("Ubuntu Mono", tamano.get()),
                              wrap="word" if var_wrap.get() else "none")
            self.lineas.config(font=("Ubuntu Mono", max(8, tamano.get() - 2)))
            if var_lineas.get():
                self.lineas.grid()
            else:
                self.lineas.grid_remove()
            self._estado_tip("Ajustes aplicados")

        tk.Button(marco, text="Aplicar", command=aplicar, bg=AZUL, fg="white",
                  relief="flat", font=("Ubuntu Sans", 9), padx=12, pady=4,
                  activebackground="#1f8ad6", activeforeground="white").pack(
            side="right", pady=(12, 0))

    def _comandos_rapidos(self):
        comandos = [
            ("Nuevo archivo", self.nuevo),
            ("Abrir...", self.abrir),
            ("Guardar", self.guardar),
            ("Ejecutar (F5)", self.ejecutar_archivo),
            ("Detener", self.detener),
            ("Abrir explorador", self._refrescar_explorador),
            ("Buscar en el proyecto", self._abrir_buscar),
            ("Ajustes", self._abrir_ajustes),
            ("Limpiar terminal", self.limpiar_consola),
            ("Manual rapido", self.manual_rapido),
            ("Acerca de", self.acerca_de),
        ]
        ventana = tk.Toplevel(self)
        ventana.title("Paleta de comandos")
        ventana.geometry("520x360")
        ventana.configure(bg=PANEL)
        marco = tk.Frame(ventana, bg=PANEL)
        marco.pack(fill="both", expand=True, padx=8, pady=8)
        entrada = tk.Entry(marco, bg=FONDO, fg=TEXTO, insertbackground="white",
                          relief="flat", font=("Ubuntu Mono", 12))
        entrada.pack(fill="x", pady=(0, 6))
        entrada.focus_set()
        lista = tk.Listbox(marco, bg=FONDO, fg=TEXTO, selectbackground=AZUL,
                          selectforeground="white", relief="flat", bd=0,
                          font=("Ubuntu Sans", 10), activestyle="none")
        lista.pack(fill="both", expand=True)

        def filtrar(evento=None):
            texto = entrada.get().lower()
            lista.delete(0, "end")
            for etiqueta, comando in comandos:
                if texto in etiqueta.lower():
                    lista.insert("end", etiqueta)

        def ejecutar(evento=None):
            seleccion = lista.curselection()
            if not seleccion:
                return
            _, comando = comandos[int(seleccion[0])]
            ventana.destroy()
            comando()

        entrada.bind("<KeyRelease>", filtrar)
        lista.bind("<Double-Button-1>", ejecutar)
        lista.bind("<Return>", ejecutar)
        entrada.bind("<Return>", ejecutar)
        ventana.bind("<Escape>", lambda e: ventana.destroy())
        filtrar()

    def _panel_abajo_y(self, indice):
        # actividad pestana del panel inferior
        for i, b in enumerate(getattr(self, "panel_tabs", []) or []):
            b.config(bg=BARRA if i == indice else PANEL,
                     fg="white" if i == indice else "#aaaaaa")
        if hasattr(self, "panel_contenido"):
            self._mostrar_pestaña_panel(indice)

    def _submenu_ejemplos(self, menu):
        sub = tk.Menu(menu, tearoff=0, bg=BARRA, fg="white",
                      activebackground=AZUL)
        carpeta = os.path.join(carpeta_recursos(), "ejemplos")
        if os.path.isdir(carpeta):
            for nombre in sorted(os.listdir(carpeta)):
                if nombre.endswith(".codice"):
                    ruta = os.path.join(carpeta, nombre)
                    sub.add_command(label=nombre,
                                    command=lambda r=ruta: self.abrir_pestaña(r))
        else:
            sub.add_command(label="(no hay ejemplos)", state="disabled")
        return sub

    def _boton(self, padre, texto, comando, resaltado=False):
        b = tk.Button(padre, text=texto, command=comando, cursor="hand2",
                      bg=AZUL if resaltado else "#3c3c3c",
                      fg="white", activebackground="#1f8ad6",
                      activeforeground="white", relief="flat",
                      font=("Ubuntu Sans", 9), padx=10, pady=4)
        b.bind("<Enter>", lambda e: b.config(bg="#1f8ad6"))
        b.bind("<Leave>", lambda e: b.config(
            bg=AZUL if resaltado else "#3c3c3c"))
        return b

    def _mini_boton(self, padre, texto, comando):
        b = tk.Button(padre, text=texto, command=comando, cursor="hand2",
                      bg=PANEL, fg="#bbbbbb", relief="flat",
                      activebackground="#3c3c3c", activeforeground="white",
                      font=("Ubuntu Sans", 10), padx=6, pady=0, bd=0)
        b.bind("<Enter>", lambda e: b.config(bg="#3c3c3c"))
        b.bind("<Leave>", lambda e: b.config(bg=PANEL))
        return b

    # ------------------------------------------------------------------
    # Explorador (panel izquierdo)
    # ------------------------------------------------------------------
    def _panel_explorador(self, paned):
        marco = tk.Frame(paned, bg=PANEL)
        marco.columnconfigure(0, weight=1)
        marco.rowconfigure(4, weight=1)

        barra = tk.Frame(marco, bg=PANEL, height=30)
        barra.pack_propagate(False)
        barra.grid(row=0, column=0, columnspan=2, sticky="ew")
        tk.Label(barra, text="EXPLORADOR", bg=PANEL, fg="#bbbbbb",
                 font=("Ubuntu Sans", 9, "bold"), anchor="w", padx=8).pack(
            side="left", fill="y")
        self._mini_boton(barra, "↻", self._refrescar_explorador).pack(
            side="right", padx=2)
        self._mini_boton(barra, "📁", self.abrir_carpeta).pack(
            side="right", padx=2)

        self.lbl_ruta = tk.Label(marco, text="", bg=PANEL, fg="#888888",
                                font=("Ubuntu Sans", 8), anchor="w", padx=8,
                                pady=2, wraplength=240, justify="left")
        self.lbl_ruta.grid(row=1, column=0, columnspan=2, sticky="ew")

        tk.Label(marco, text="ABIERTOS", bg=PANEL, fg="#bbbbbb",
                 font=("Ubuntu Sans", 8, "bold"), anchor="w", padx=8).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(4, 0))
        self.lst_abiertos = tk.Listbox(marco, bg=PANEL, fg=TEXTO,
                                      selectbackground=AZUL,
                                      selectforeground="white", relief="flat",
                                      bd=0, font=("Ubuntu Mono", 9), height=5,
                                      activestyle="none", exportselection=False)
        self.lst_abiertos.grid(row=3, column=0, columnspan=2, sticky="ew",
                              padx=4, pady=(0, 4))
        self.lst_abiertos.bind("<Double-Button-1>", self._al_abiertos_doble)

        try:
            estilo = ttk.Style()
            estilo.configure("Explorer.Treeview", background=PANEL,
                             fieldbackground=PANEL, foreground=TEXTO,
                             rowheight=20)
            estilo.map("Explorer.Treeview",
                       background=[("selected", AZUL)],
                       foreground=[("selected", "white")])
            estilo_nombre = "Explorer.Treeview"
        except Exception:
            estilo_nombre = "Treeview"
        self.arbol = ttk.Treeview(marco, selectmode="browse", show="tree",
                                 style=estilo_nombre)
        self.arbol.grid(row=4, column=0, columnspan=2, sticky="nsew")
        scroll = ttk.Scrollbar(marco, orient="vertical",
                               command=self.arbol.yview)
        scroll.grid(row=4, column=1, sticky="ns")
        self.arbol.config(yscrollcommand=scroll.set)
        self.arbol.bind("<<TreeviewSelect>>", self._al_seleccionar_explorador)
        self.arbol.bind("<Button-3>", self._menu_explorador)
        self.arbol.bind("<Double-Button-1>", self._al_doble_explorador)
        self._poblar_explorador(self.raiz_explorador)
        self._actualizar_abiertos()
        return marco

    def _al_abiertos_doble(self, evento=None):
        sel = self.lst_abiertos.curselection()
        if sel:
            i = sel[0]
            if i < len(self.pestanas):
                self._cambiar_pestaña(i)

    def _actualizar_abiertos(self):
        if not hasattr(self, "lst_abiertos"):
            return
        i = self.indice_actual
        if i is not None and i < len(self.pestanas):
            p = self.pestanas[i]
            self.lbl_ruta.config(text=p["ruta"] or "Sin titulo (sin guardar)")
        else:
            self.lbl_ruta.config(text="")
        self.lst_abiertos.delete(0, "end")
        for j, p in enumerate(self.pestanas):
            etiqueta = os.path.basename(p["ruta"]) if p["ruta"] else "Sin titulo"
            if p["sucio"]:
                etiqueta = etiqueta + " *"
            marca = ">" if j == i else " "
            self.lst_abiertos.insert("end", marca + " " + etiqueta)
            if j == i:
                self.lst_abiertos.selection_set(j)
                self.lst_abiertos.see(j)

    def _poblar_explorador(self, ruta):
        self.arbol.delete(*self.arbol.get_children())
        if not os.path.isdir(ruta):
            return
        self.raiz_explorador = ruta
        nombre = os.path.basename(ruta) or ruta
        iid = ruta
        self.arbol.insert("", "end", iid=iid, text=nombre, open=True)
        self._llenar_arbol(iid, ruta)

    def _llenar_arbol(self, padre, ruta):
        try:
            entradas = sorted(os.listdir(ruta))
        except OSError:
            return
        dirs, archivos = [], []
        for nombre in entradas:
            r = os.path.join(ruta, nombre)
            if os.path.isdir(r):
                if nombre in (".git", "node_modules", "__pycache__",
                              "build", "dist", ".venv"):
                    continue
                dirs.append(nombre)
            elif nombre.endswith(".codice"):
                archivos.append(nombre)
        for d in sorted(dirs):
            r = os.path.join(ruta, d)
            iid = self.arbol.insert(padre, "end", iid=r, text=d, open=False)
            self._llenar_arbol(iid, r)
        for f in sorted(archivos):
            r = os.path.join(ruta, f)
            self.arbol.insert(padre, "end", iid=r, text=f, open=False)

    def _al_seleccionar_explorador(self, evento=None):
        seleccion = self.arbol.selection()
        if not seleccion:
            return
        ruta = seleccion[0]
        if os.path.isdir(ruta):
            return
        if ruta.endswith(".codice"):
            self.abrir_pestaña(ruta)
            self._ocultar_inicio()

    def _menu_explorador(self, evento):
        iid = self.arbol.identify_row(evento.y)
        if not iid:
            return
        ruta = iid
        try:
            self.arbol.selection_set(ruta)
        except Exception:
            pass
        menu = tk.Menu(self, tearoff=0, bg=PANEL, fg=TEXTO,
                       activebackground=AZUL, activeforeground="white",
                       bd=0)
        if os.path.isdir(ruta):
            menu.add_command(label="Nuevo archivo", command=lambda: self.nuevo_archivo_en(ruta))
            menu.add_command(label="Nueva carpeta", command=lambda: self.nueva_carpeta_en(ruta))
            menu.add_separator()
            menu.add_command(label="Refrescar", command=self._refrescar_explorador)
        else:
            if ruta.endswith(".codice"):
                menu.add_command(label="Abrir", command=lambda: self.abrir_pestaña(ruta))
            else:
                menu.add_command(label="Abrir como texto",
                                command=lambda: self._abrir_texto(ruta))
            menu.add_command(label="Nuevo archivo aquí",
                            command=lambda: self.nuevo_archivo_en(os.path.dirname(ruta)))
            menu.add_command(label="Nueva carpeta aquí",
                            command=lambda: self.nueva_carpeta_en(os.path.dirname(ruta)))
            menu.add_separator()
            menu.add_command(label="Eliminar", command=lambda: self._eliminar_ruta(ruta))
        try:
            menu.tk_popup(evento.x_root, evento.y_root)
        finally:
            menu.grab_release()

    def nuevo_archivo_en(self, carpeta):
        carpeta = carpeta or self.raiz_explorador
        nombre = simpledialog.askstring(
            "Nuevo archivo", "Nombre del archivo (.codice):",
            initialvalue="programa.codice", parent=self)
        if not nombre:
            return
        if not nombre.endswith(".codice"):
            nombre += ".codice"
        ruta = os.path.join(carpeta, nombre)
        if os.path.exists(ruta):
            messagebox.showerror("Archivo existente",
                                 "Ya existe ese archivo: " + ruta, parent=self)
            return
        try:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write("")
        except OSError as e:
            messagebox.showerror("No se pudo crear", str(e), parent=self)
            return
        self._poblar_explorador(self.raiz_explorador)
        self.abrir_pestaña(ruta)
        self._ocultar_inicio()

    def nueva_carpeta_en(self, carpeta):
        carpeta = carpeta or self.raiz_explorador
        nombre = simpledialog.askstring(
            "Nueva carpeta", "Nombre de la carpeta:", parent=self)
        if not nombre:
            return
        ruta = os.path.join(carpeta, nombre)
        if os.path.exists(ruta):
            messagebox.showerror("Carpeta existente",
                                 "Ya existe esa carpeta: " + ruta, parent=self)
            return
        try:
            os.makedirs(ruta)
        except OSError as e:
            messagebox.showerror("No se pudo crear", str(e), parent=self)
            return
        self._poblar_explorador(self.raiz_explorador)

    def _eliminar_ruta(self, ruta):
        if not messagebox.askyesno("Eliminar", "¿Eliminar " + ruta + "?", parent=self):
            return
        try:
            if os.path.isdir(ruta):
                import shutil
                shutil.rmtree(ruta)
            else:
                os.remove(ruta)
        except OSError as e:
            messagebox.showerror("No se pudo eliminar", str(e), parent=self)
            return
        self._poblar_explorador(self.raiz_explorador)

    def abrir_carpeta(self):
        ruta = filedialog.askdirectory(
            title="Abrir carpeta",
            initialdir=self.raiz_explorador if os.path.isdir(self.raiz_explorador)
            else None)
        if ruta:
            self._poblar_explorador(ruta)

    def _refrescar_explorador(self):
        self._poblar_explorador(self.raiz_explorador)

    def _nuevo_desde_inicio(self):
        self._ocultar_inicio()
        self.nuevo()

    def _abrir_desde_inicio(self):
        self._ocultar_inicio()
        self.abrir()

    def _abrir_carpeta_desde_inicio(self):
        self._ocultar_inicio()
        self.abrir_carpeta()

    def _crear_archivo_desde_inicio(self):
        self._ocultar_inicio()
        self.nuevo_archivo_en(self.raiz_explorador)

    # ------------------------------------------------------------------
    # Editor (pestanas + codigo + numeros de linea)
    # ------------------------------------------------------------------
    def _panel_editor(self, paned):
        marco = tk.Frame(paned, bg=FONDO)
        marco.columnconfigure(0, weight=1)
        marco.rowconfigure(2, weight=1)

        self.barra_tabs = tk.Frame(marco, bg=BARRA, height=34)
        self.barra_tabs.pack_propagate(False)
        self.barra_tabs.grid(row=0, column=0, columnspan=2, sticky="ew")
        self._recrear_tabs()

        self.barra_migas = tk.Frame(marco, bg=FONDO, height=24)
        self.barra_migas.pack_propagate(False)
        self.barra_migas.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.migas = tk.Label(self.barra_migas, text="", bg=FONDO, fg="#6a6a6a",
                             font=("Ubuntu Sans", 9), anchor="w", padx=10)
        self.migas.pack(fill="x", pady=2)

        area = tk.Frame(marco, bg=FONDO)
        area.grid(row=2, column=0, columnspan=2, sticky="nsew")
        area.columnconfigure(1, weight=1)
        area.rowconfigure(0, weight=1)
        area.rowconfigure(1, weight=0)

        self.lineas = tk.Text(area, width=5, bg=FONDO, fg="#858585", bd=0,
                              highlightthickness=0, padx=4, pady=8,
                              font=("Ubuntu Mono", 11), state="disabled",
                              takefocus=0, wrap="none")
        self.lineas.grid(row=0, column=0, sticky="nsew")

        self.editor = tk.Text(area, wrap="none", undo=True, bg=FONDO,
                              fg=TEXTO, insertbackground="white",
                              font=("Ubuntu Mono", 11), padx=10, pady=8,
                              relief="flat", highlightthickness=0,
                              borderwidth=0, width=80)
        self.editor.grid(row=0, column=1, sticky="nsew")

        self.vbar = ttk.Scrollbar(area, orient="vertical")
        self.vbar.grid(row=0, column=2, sticky="ns")
        self.hbar = ttk.Scrollbar(area, orient="horizontal")
        self.hbar.grid(row=1, column=1, sticky="ew")
        self.editor.config(yscrollcommand=self._on_yscroll,
                           xscrollcommand=self._on_xscroll)
        self.vbar.config(command=self._vbar_cmd)
        self.hbar.config(command=self._hbar_cmd)

        self.editor.tag_configure("palabra", foreground="#569cd6")
        self.editor.tag_configure("cadena", foreground="#ce9178")
        self.editor.tag_configure("comentario", foreground="#6a9955")
        self.editor.tag_configure("numero", foreground="#b5cea8")
        self.editor.tag_configure("integrada", foreground="#c586c0")
        self.editor.tag_configure("linea_actual", background="#2a2d2e")
        self.lineas.tag_configure("num_actual", foreground="#ffffff")

        self.pantalla_inicio = tk.Frame(area, bg=FONDO)
        self.pantalla_inicio.grid(row=0, column=0, columnspan=2, sticky="nsew")
        cont = tk.Frame(self.pantalla_inicio, bg=FONDO)
        cont.pack(expand=True)
        tk.Label(cont, text="Bienvenido a Códice IDE", bg=FONDO, fg=TEXTO,
                 font=("Ubuntu Sans", 22, "bold")).pack(pady=(28, 4))
        tk.Label(cont,
                 text="Crea un programa, abre un archivo .codice o crea un archivo nuevo.",
                 bg=FONDO, fg=TEXTO_APAGADO, font=("Ubuntu Sans", 11)).pack(pady=(0, 14))
        botones = tk.Frame(cont, bg=FONDO)
        botones.pack()

        def boton_inicio(texto, comando, fondo=AZUL):
            b = tk.Button(botones, text=texto, command=comando, bg=fondo,
                         fg="white", activebackground="#1f8ad6",
                         activeforeground="white", relief="flat", bd=0,
                         font=("Ubuntu Sans", 11), padx=16, pady=8,
                         cursor="hand2")
            b.pack(side="left", padx=5, pady=4)
            b.bind("<Enter>", lambda e, x=b, f=fondo: x.config(bg="#1f8ad6"))
            b.bind("<Leave>", lambda e, x=b, f=fondo: x.config(bg=f))
            return b

        boton_inicio("Nuevo programa", self._nuevo_desde_inicio, "#0e639e")
        boton_inicio("Abrir archivo", self._abrir_desde_inicio, "#3a3d41")
        boton_inicio("Abrir carpeta", self._abrir_carpeta_desde_inicio, "#3a3d41")
        boton_inicio("Crear archivo aquí", self._crear_archivo_desde_inicio, "#3a3d41")
        tk.Label(cont,
                 text="Atajos: Ctrl+N nuevo  |  Ctrl+O abrir  |  Ctrl+S guardar  |  F5 ejecutar",
                 bg=FONDO, fg=TEXTO_APAGADO, font=("Ubuntu Sans", 9)).pack(pady=(18, 0))
        tk.Label(cont,
                 text="Escribe código en el editor y pulsa Ejecutar para probarlo.",
                 bg=FONDO, fg=TEXTO_APAGADO, font=("Ubuntu Sans", 9)).pack(pady=(2, 18))

        self._resaltado_pendiente = None
        self.editor.bind("<KeyRelease>", self._al_escribir)
        self.editor.bind("<ButtonRelease>", self._al_click)
        self.editor.bind("<KeyRelease>", self._actualizar_posicion, add="+")
        self.editor.bind("<MouseWheel>", lambda e: self.after_idle(
            self._actualizar_posicion))
        self.editor.bind("<Button-4>", lambda e: self.after_idle(
            self._actualizar_posicion))
        self.editor.bind("<Button-5>", lambda e: self.after_idle(
            self._actualizar_posicion))
        return marco

    def _on_yscroll(self, first, last):
        self.lineas.yview_moveto(first)
        self.vbar.set(first, last)

    def _on_xscroll(self, first, last):
        self.hbar.set(first, last)

    def _vbar_cmd(self, *args):
        self.editor.yview(*args)

    def _hbar_cmd(self, *args):
        self.editor.xview(*args)

    # ------------------------------------------------------------------
    # Pestanas
    # ------------------------------------------------------------------
    def _recrear_tabs(self):
        for w in self.barra_tabs.winfo_children():
            w.destroy()
        self._tab_refs = []
        plus = tk.Button(self.barra_tabs, text="+", command=self.nuevo,
                         bg=BARRA, fg="#cccccc", relief="flat", bd=0,
                         activebackground="#3c3c3c", activeforeground="white",
                         font=("Ubuntu Sans", 12), padx=8, pady=0)
        plus.pack(side="left", fill="y")
        for i, pestana in enumerate(self.pestanas):
            activa = (i == self.indice_actual)
            fondo = FONDO if activa else BARRA
            marco = tk.Frame(self.barra_tabs, bg=fondo)
            marco.pack(side="left", fill="y", expand=False)
            etiqueta = os.path.basename(pestana["ruta"]) if pestana["ruta"] \
                else "Sin titulo"
            if pestana["sucio"]:
                etiqueta = etiqueta + " *"
            lbl = tk.Label(marco, text=etiqueta, bg=fondo,
                           fg="#ffffff" if activa else "#cccccc",
                           font=("Ubuntu Sans", 9), padx=6, pady=4)
            lbl.pack(side="left", fill="y")
            lbl.bind("<Button-1>", lambda e, idx=i: self._cambiar_pestaña(idx))
            cerrar = tk.Label(marco, text="✕", bg=fondo,
                              fg="#aaaaaa" if activa else "#777777",
                              font=("Ubuntu Sans", 9), padx=6, pady=4, cursor="hand2")
            cerrar.pack(side="right", fill="y")
            cerrar.bind("<Button-1>", lambda e, idx=i: self._cerrar_pestaña(idx))
            marco.bind("<Button-1>", lambda e, idx=i: self._cambiar_pestaña(idx))
            self._tab_refs.append({"marco": marco, "lbl": lbl, "cerrar": cerrar})
        self._pintar_tabs()

    def _pintar_tabs(self):
        for i, ref in enumerate(self._tab_refs):
            activa = (i == self.indice_actual)
            fondo = FONDO if activa else BARRA
            pestana = self.pestanas[i]
            etiqueta = os.path.basename(pestana["ruta"]) if pestana["ruta"] \
                else "Sin titulo"
            if pestana["sucio"]:
                etiqueta = etiqueta + " *"
            ref["marco"].config(bg=fondo)
            ref["lbl"].config(text=etiqueta, bg=fondo,
                              fg="#ffffff" if activa else "#cccccc")
            ref["cerrar"].config(bg=fondo,
                                fg="#aaaaaa" if activa else "#777777")
        self._actualizar_abiertos()

    def _marcar_sucio(self):
        i = self.indice_actual
        if i is None:
            return
        self.pestanas[i]["contenido"] = self.editor.get("1.0", "end-1c")
        self.pestanas[i]["sucio"] = True
        self._pintar_tabs()
        self._actualizar_posicion()

    def _ocultar_inicio(self):
        if hasattr(self, "pantalla_inicio"):
            self.pantalla_inicio.grid_remove()

    def _mostrar_inicio(self):
        if hasattr(self, "pantalla_inicio"):
            self.pantalla_inicio.grid()

    def _cargar_editor_indice(self, i):
        self.indice_actual = i
        contenido = self.pestanas[i]["contenido"]
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", contenido)
        self.editor.edit_reset()
        self._ocultar_inicio()
        self._actualizar_lineas()
        self.resaltar()
        self._actualizar_posicion()
        self.after(150, self._actualizar_problemas)
        self._pintar_tabs()

    def _cambiar_pestaña(self, i):
        if i == self.indice_actual:
            return
        if not self._confirmar_guardar_actual():
            return
        self._cargar_editor_indice(i)

    def _cerrar_pestaña(self, i):
        if not self._confirmar_guardar_indice(i):
            return
        del self.pestanas[i]
        if not self.pestanas:
            self.pestanas.append({"ruta": None, "contenido": "", "sucio": False})
            self._cargar_editor_indice(0)
        else:
            nuevo = min(i, len(self.pestanas) - 1)
            self._cargar_editor_indice(nuevo)
        self._recrear_tabs()

    def _cerrar_actual(self):
        if self.indice_actual is not None:
            self._cerrar_pestaña(self.indice_actual)

    def _confirmar_guardar_actual(self):
        return self._confirmar_guardar_indice(self.indice_actual)

    def _confirmar_guardar_indice(self, i):
        if i is None or i >= len(self.pestanas):
            return True
        if not self.pestanas[i]["sucio"]:
            return True
        respuesta = messagebox.askyesnocancel(
            "Guardar cambios",
            "¿Guardar los cambios antes de continuar?",
            parent=self)
        if respuesta is None:
            return False
        if respuesta:
            return self.guardar(i)
        return True

    def _actualizar_lineas(self):
        total = int(self.editor.index("end-1c").split(".")[0])
        self.lineas.config(state="normal")
        self.lineas.delete("1.0", "end")
        if total > 0:
            self.lineas.insert("1.0", "\n".join(str(n) for n in range(1, total + 1)))
        self.lineas.config(state="disabled")

    # ------------------------------------------------------------------
    # Resaltado de sintaxis
    # ------------------------------------------------------------------
    def _al_escribir(self, evento=None):
        self._marcar_sucio()
        if self._resaltado_pendiente:
            self.after_cancel(self._resaltado_pendiente)
        self._resaltado_pendiente = self.after(250, self.resaltar)
        self.after(120, self._actualizar_lineas)
        self._actualizar_posicion()
        self.after(500, self._actualizar_problemas)

    def _al_click(self, evento=None):
        self._actualizar_posicion()

    def resaltar(self):
        texto = self.editor.get("1.0", "end-1c")
        for tag in ("palabra", "cadena", "comentario", "numero", "integrada"):
            self.editor.tag_remove(tag, "1.0", "end")
        lineas = texto.split("\n")
        import re
        for numero, linea in enumerate(lineas, start=1):
            for m in re.finditer(r"#[^\n]*", linea):
                self.editor.tag_add("comentario", "{}.{}".format(numero, m.start()),
                                    "{}.{}".format(numero, m.end()))
            for m in re.finditer(r'"[^"\n]*"|\'[^\'\n]*\'', linea):
                self.editor.tag_add("cadena", "{}.{}".format(numero, m.start()),
                                    "{}.{}".format(numero, m.end()))
            for m in re.finditer(r"\b\d+(?:\.\d+)?\b", linea):
                self.editor.tag_add("numero", "{}.{}".format(numero, m.start()),
                                    "{}.{}".format(numero, m.end()))
            for nombre in PALABRAS_CLAVE:
                for m in re.finditer(r"\b" + nombre + r"\b", linea):
                    self.editor.tag_add("palabra", "{}.{}".format(numero, m.start()),
                                        "{}.{}".format(numero, m.end()))
            for nombre in INTEGRADAS:
                for m in re.finditer(r"\b" + nombre + r"\b", linea):
                    self.editor.tag_add("integrada", "{}.{}".format(numero, m.start()),
                                        "{}.{}".format(numero, m.end()))

    def _marcar_linea_actual(self, evento=None):
        try:
            fila = int(self.editor.index("insert").split(".")[0])
        except Exception:
            return
        self.editor.tag_remove("linea_actual", "1.0", "end")
        self.editor.tag_add("linea_actual", "{}.0".format(fila),
                            "{}.end+1c".format(fila))
        try:
            total = int(self.lineas.index("end-1c").split(".")[0])
        except Exception:
            total = 0
        if total > 0:
            fila = min(fila, total)
            self.lineas.tag_remove("num_actual", "1.0", "end")
            self.lineas.tag_add("num_actual", "{}.0".format(fila),
                               "{}.end".format(fila))

    def _actualizar_posicion(self, evento=None):
        i = self.indice_actual
        nombre = "Sin titulo"
        modificado = ""
        if i is not None and i < len(self.pestanas):
            pestana = self.pestanas[i]
            ruta = pestana.get("ruta")
            nombre = os.path.basename(ruta) if ruta else "Sin titulo"
            modificado = "   |   Modificado" if pestana["sucio"] else ""
            if ruta:
                try:
                    ruta_mostrar = os.path.relpath(ruta, self.raiz_explorador)
                except Exception:
                    ruta_mostrar = nombre
            else:
                ruta_mostrar = nombre
            if hasattr(self, "migas"):
                self.migas.config(text=ruta_mostrar)
        try:
            fila, columna = self.editor.index("insert").split(".")
            self.barra_estado.config(text="  {}  {}".format(nombre, modificado))
            self.pos_label.config(text="Ln {}, Col {}".format(fila, int(columna) + 1))
        except Exception:
            pass
        self._marcar_linea_actual()


    # ------------------------------------------------------------------
    # Intérprete y ejecución
    # ------------------------------------------------------------------
    def _panel_abajo(self, paned):
        marco = tk.Frame(paned, bg="#141414")
        marco.columnconfigure(0, weight=1)
        marco.rowconfigure(1, weight=1)

        barra = tk.Frame(marco, bg=PANEL, height=30)
        barra.pack_propagate(False)
        barra.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.panel_tabs = []
        for i, nombre in enumerate(["Problemas", "Terminal", "Salida"]):
            b = tk.Button(barra, text=nombre,
                         command=lambda idx=i: self._panel_abajo_y(idx),
                         bg=BARRA if i == 1 else PANEL,
                         fg="white" if i == 1 else "#aaaaaa",
                         relief="flat", bd=0, font=("Ubuntu Sans", 9), padx=12, pady=4)
            b.pack(side="left")
            self.panel_tabs.append(b)
        self._mini_boton(barra, "⬆", lambda: None).pack(side="right", padx=2)
        self._mini_boton(barra, "✕", self.limpiar_consola).pack(side="right", padx=2)

        self.panel_contenido = tk.Frame(marco, bg="#141414")
        self.panel_contenido.grid(row=1, column=0, columnspan=2, sticky="nsew")

        self.tab_problemas = tk.Frame(self.panel_contenido, bg="#141414")
        self.lbl_problemas = tk.Label(self.tab_problemas,
                                     text="No hay problemas. La sintaxis es válida.",
                                     bg="#141414", fg="#cccccc", font=("Ubuntu Sans", 10))
        self.lbl_problemas.pack(padx=12, pady=12)

        self.tab_terminal = tk.Frame(self.panel_contenido, bg="#141414")
        self.tab_terminal.columnconfigure(0, weight=1)
        self.tab_terminal.rowconfigure(1, weight=1)
        self.consola = tk.Text(self.tab_terminal, wrap="word", bg="#141414",
                              fg="#e6e6e6", font=("Ubuntu Mono", 10), padx=8, pady=6,
                              relief="flat", highlightthickness=0, borderwidth=0,
                              state="disabled")
        self.consola.grid(row=1, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(self.tab_terminal, orient="vertical",
                               command=self.consola.yview)
        scroll.grid(row=1, column=1, sticky="ns")
        self.consola.config(yscrollcommand=scroll.set)
        self.consola.tag_configure("error", foreground="#f48771")
        self.consola.tag_configure("resultado", foreground="#6a9955")
        self.consola.tag_configure("prompt", foreground="#4ec9b0")
        self.consola.tag_configure("sistema", foreground="#808080")
        self.consola.tag_configure("entrada", foreground="#dcdcaa")
        entrada = tk.Frame(self.tab_terminal, bg=PANEL)
        entrada.grid(row=2, column=0, columnspan=2, sticky="ew")
        _proj = _carpeta_proyecto()
        if not os.path.isdir(_proj):
            _proj = os.path.join(carpeta_recursos(), "ejemplos")
        try: os.chdir(_proj)
        except OSError: pass
        _cwd = os.getcwd()
        self.prompt_label = tk.Label(entrada, text="PS " + _cwd + ">",
                                    bg=PANEL, fg="#4ec9b0",
                                    font=("Ubuntu Mono", 10, "bold"))
        self.prompt_label.pack(side="left", padx=(8, 2))
        self.campo = tk.Entry(entrada, bg=FONDO, fg="white",
                              insertbackground="white", relief="flat",
                              font=("Ubuntu Mono", 10))
        self.campo.pack(side="left", fill="x", expand=True, padx=4, pady=5)
        self.campo.bind("<Return>", lambda e: self.enviar_consola())
        tk.Button(entrada, text="Enviar", command=self.enviar_consola, bg=AZUL,
                  fg="white", relief="flat", font=("Ubuntu Sans", 9), padx=10,
                  pady=2, activebackground="#1f8ad6",
                  activeforeground="white").pack(side="right", padx=6)

        self.tab_salida = tk.Frame(self.panel_contenido, bg="#141414")
        self.tab_salida.columnconfigure(0, weight=1)
        self.tab_salida.rowconfigure(0, weight=1)
        self.consola_salida = tk.Text(self.tab_salida, wrap="word", bg="#141414",
                                     fg="#e6e6e6", font=("Ubuntu Mono", 10), padx=8,
                                     pady=6, relief="flat", highlightthickness=0,
                                     borderwidth=0, state="disabled")
        self.consola_salida.grid(row=0, column=0, sticky="nsew")

        self._panel_pestaña_actual = 1
        self._mostrar_pestaña_panel(1)
        return marco

    def _mostrar_pestaña_panel(self, i):
        for frame, vis in ((self.tab_problemas, i == 0),
                          (self.tab_terminal, i == 1),
                          (self.tab_salida, i == 2)):
            if vis:
                frame.grid(row=0, column=0, sticky="nsew")
            else:
                frame.grid_forget()
        self._panel_pestaña_actual = i
        if hasattr(self, "panel_tabs"):
            for j, b in enumerate(self.panel_tabs):
                b.config(bg=BARRA if j == i else PANEL,
                         fg="white" if j == i else "#aaaaaa")
        if i == 2:
            self._sincronizar_salida()

    def _sincronizar_salida(self):
        contenido = self.consola.get("1.0", "end-1c")
        self.consola_salida.config(state="normal")
        self.consola_salida.delete("1.0", "end")
        self.consola_salida.insert("1.0", contenido)
        self.consola_salida.config(state="disabled")


    def _actualizar_problemas(self):
        """Actualiza el panel Problemas con errores de sintaxis actuales."""
        codigo = self.editor.get("1.0", "end-1c")
        if _esta_incompleto(codigo):
            self.lbl_problemas.config(
                text="Esperando el fin del codigo... (sintaxis incompleta)",
                fg=AMARILLO)
            return
        try:
            parsear(codigo)
            self.lbl_problemas.config(
                text="No hay problemas. La sintaxis es válida.", fg="#4ec9b0")
        except ErrorCodice as e:
            self.lbl_problemas.config(text="Error: {}".format(e), fg=ROJO)
        except Exception as e:
            self.lbl_problemas.config(text="Error: {}".format(e), fg=ROJO)

    def _panel_abajo_y(self, indice):
        self._mostrar_pestaña_panel(indice)

    def _barra_estado(self):
        barra = tk.Frame(self, bg="#1e1e1e", height=24)
        barra.pack_propagate(False)
        barra.grid(row=2, column=0, sticky="ew")
        self.barra_estado = tk.Label(barra, text="Listo", anchor="w", bg="#1e1e1e",
                                    fg="#cccccc", font=("Ubuntu Sans", 9), padx=8)
        self.barra_estado.pack(side="left", fill="y")
        self.pos_label = tk.Label(barra, text="Ln 1, Col 1", anchor="e", bg="#1e1e1e",
                                 fg="#cccccc", font=("Ubuntu Sans", 9), padx=8)
        self.pos_label.pack(side="right")
        for txt in ("CRLF", "UTF-8", "Códice"):
            tk.Label(barra, text=txt, anchor="e", bg="#1e1e1e", fg="#cccccc",
                     font=("Ubuntu Sans", 9), padx=8).pack(side="right")

    def _panel_terminal(self, paned):
        marco = tk.Frame(paned, bg="#141414")
        marco.columnconfigure(0, weight=1)
        marco.rowconfigure(1, weight=1)

        barra = tk.Frame(marco, bg=PANEL, height=28)
        barra.pack_propagate(False)
        barra.grid(row=0, column=0, columnspan=2, sticky="ew")
        tk.Label(barra, text="Terminal", bg=PANEL, fg="#cccccc",
                 font=("Ubuntu Sans", 9), anchor="w", padx=8).pack(
            side="left", fill="y")
        tk.Button(barra, text="Limpiar", command=self.limpiar_consola,
                  bg="#3c3c3c", fg="white", relief="flat",
                  font=("Ubuntu Sans", 8), padx=8, pady=2,
                  activebackground="#1f8ad6", activeforeground="white"
                  ).pack(side="right", padx=4)

        self.consola = tk.Text(marco, wrap="word", bg="#141414", fg="#e6e6e6",
                              font=("Ubuntu Mono", 10), padx=8, pady=6,
                              relief="flat", highlightthickness=0, borderwidth=0,
                              state="disabled")
        self.consola.grid(row=1, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(marco, orient="vertical",
                               command=self.consola.yview)
        scroll.grid(row=1, column=1, sticky="ns")
        self.consola.config(yscrollcommand=scroll.set)

        self.consola.tag_configure("error", foreground="#f48771")
        self.consola.tag_configure("resultado", foreground="#6a9955")
        self.consola.tag_configure("prompt", foreground="#4ec9b0")
        self.consola.tag_configure("sistema", foreground="#808080")
        self.consola.tag_configure("entrada", foreground="#dcdcaa")

        entrada = tk.Frame(marco, bg=PANEL)
        entrada.grid(row=2, column=0, columnspan=2, sticky="ew")
        tk.Label(entrada, text=">", bg=PANEL, fg="#4ec9b0",
                 font=("Ubuntu Mono", 10, "bold")).pack(side="left", padx=(8, 2))
        self.campo = tk.Entry(entrada, bg=FONDO, fg="white",
                              insertbackground="white", relief="flat",
                              font=("Ubuntu Mono", 10))
        self.campo.pack(side="left", fill="x", expand=True, padx=4, pady=5)
        self.campo.bind("<Return>", lambda e: self.enviar_consola())
        tk.Button(entrada, text="Enviar", command=self.enviar_consola,
                  bg=AZUL, fg="white", relief="flat",
                  font=("Ubuntu Sans", 9), padx=10, pady=2,
                  activebackground="#1f8ad6", activeforeground="white"
                  ).pack(side="right", padx=6)
        return marco

    def _asegurar_interp(self):
        if self.interp is None:
            self.interp = Interprete(salida=self._salida_hilo,
                                     entrada=self._entrada_hilo)
            self.interp.entorno_global.definir("argumentos", [])

    def _salida_hilo(self, texto):
        self.cola.put(("salida", texto))

    def _entrada_hilo(self, mensaje):
        self.cola.put(("entrada", mensaje))
        self.evento_entrada.clear()
        self.evento_entrada.wait()
        return self.valor_entrada

    def ejecutar_archivo(self):
        if self.ejecutando:
            self._escribir_consola("Ya hay una ejecucion en curso.\n", "sistema")
            return
        i = self.indice_actual
        if i is None or i >= len(self.pestanas):
            return
        codigo = self.pestanas[i]["contenido"]
        if not codigo.strip():
            return
        self._asegurar_interp()
        if '"escritorio"' in codigo:
            self._escribir_consola(
                "Nota: las apps de escritorio se ejecutan mejor con: "
                "codice archivo.codice\n", "sistema")
        self.interp.cancelacion = False
        self.ejecutando = True
        self.barra_estado.config(text="Ejecutando...")
        self._escribir_consola(
            "\nPS {}> ejecutar {}".format(os.getcwd(),
                    os.path.basename(self.pestanas[i]["ruta"]) if self.pestanas[i]["ruta"] else "<sin titulo>")
            + "\n", "prompt")

        def hilo():
            try:
                sentencias = parsear(codigo)
                for sentencia in sentencias:
                    self.interp.ejecutar(sentencia, self.interp.entorno_global)
                self.cola.put(("fin", None))
            except ErrorCodice as e:
                self.cola.put(("error", e.texto()))
            except SystemExit:
                self.cola.put(("fin", None))
            except Exception as e:
                self.cola.put(("error", "{}: {}".format(type(e).__name__, e)))

        threading.Thread(target=hilo, daemon=True).start()

    def enviar_consola(self):
        texto = self.campo.get()
        self.campo.delete(0, "end")
        self._escribir_consola(texto + "\n", "entrada")
        self._asegurar_interp()
        self.buffer_consola = (self.buffer_consola + "\n" + texto) \
            if self.buffer_consola else texto
        try:
            sentencias = parsear(self.buffer_consola)
        except ErrorCodice as e:
            if _esta_incompleto(self.buffer_consola):
                self._escribir_consola("... ", "prompt")
                return
            self._escribir_consola(e.texto() + "\n", "error")
            self.buffer_consola = ""
            return
        self.buffer_consola = ""
        if self.ejecutando:
            self._escribir_consola("Espere a que termine la ejecucion actual.\n",
                                   "sistema")
            return
        self.interp.cancelacion = False
        self.ejecutando = True

        def hilo():
            try:
                ultimo = None
                for sentencia in sentencias:
                    ultimo = self.interp.ejecutar(sentencia,
                                                  self.interp.entorno_global)
                if ultimo is not None:
                    from interprete.interprete import representar
                    self.cola.put(("resultado", representar(ultimo) + "\n"))
                self.cola.put(("fin", None))
            except ErrorCodice as e:
                self.cola.put(("error", e.texto()))
            except SystemExit:
                self.cola.put(("fin", None))
            except Exception as e:
                self.cola.put(("error", "{}: {}".format(type(e).__name__, e)))

        threading.Thread(target=hilo, daemon=True).start()

    def detener(self):
        if self.interp is not None:
            self.interp.cancelacion = True
        self.barra_estado.config(text="Deteniendo...")

    def _procesar_cola(self):
        try:
            while True:
                tipo, texto = self.cola.get_nowait()
                if tipo == "salida":
                    self._escribir_consola(texto, None)
                elif tipo == "error":
                    self._escribir_consola(texto + "\n", "error")
                elif tipo == "resultado":
                    self._escribir_consola("=> " + texto, "resultado")
                elif tipo == "entrada":
                    self.barra_estado.config(text="El programa pide datos...")
                    self.campo.focus_set()
                elif tipo == "fin":
                    self.ejecutando = False
                    self.barra_estado.config(text="Listo")
        except queue.Empty:
            pass
        self._after_id = self.after(80, self._procesar_cola)

    def _escribir_consola(self, texto, tag):
        self.consola.config(state="normal")
        if tag:
            self.consola.insert("end", texto, tag)
        else:
            self.consola.insert("end", texto)
        self.consola.see("end")
        self.consola.config(state="disabled")

    def limpiar_consola(self):
        self.consola.config(state="normal")
        self.consola.delete("1.0", "end")
        self.consola.config(state="disabled")

    # ------------------------------------------------------------------
    # Archivos y pestanas
    # ------------------------------------------------------------------
    def nuevo(self):
        if not self._confirmar_guardar_actual():
            return
        self.pestanas.append({"ruta": None, "contenido": "",
                              "guardado": "", "sucio": False})
        self._cargar_editor_indice(len(self.pestanas) - 1)
        self._recrear_tabs()
        self._ocultar_inicio()

    def abrir(self):
        ruta = filedialog.askopenfilename(
            title="Abrir programa de Codice",
            filetypes=[("Programas de Codice", "*.codice"), ("Todos", "*.*")],
            initialdir=self.raiz_explorador
            if os.path.isdir(self.raiz_explorador) else None)
        if ruta:
            self.abrir_pestaña(ruta)

    def abrir_pestaña(self, ruta):
        for i, pestana in enumerate(self.pestanas):
            if pestana["ruta"] == ruta:
                self._cargar_editor_indice(i)
                self._recrear_tabs()
                return
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                contenido = f.read()
        except OSError as e:
            messagebox.showerror("No se pudo abrir", str(e))
            return
        self.pestanas.append({"ruta": ruta, "contenido": contenido,
                              "guardado": contenido, "sucio": False})
        self._cargar_editor_indice(len(self.pestanas) - 1)
        self._recrear_tabs()
        self._ocultar_inicio()
        # el explorador sigue la carpeta del archivo abierto (si tiene .codice)
        carpeta = os.path.dirname(ruta)
        try:
            tiene = any(n.endswith(".codice") for n in os.listdir(carpeta))
        except OSError:
            tiene = False
        if tiene and os.path.abspath(carpeta) != os.path.abspath(self.raiz_explorador):
            self._poblar_explorador(carpeta)

    def guardar(self, indice=None):
        if indice is None:
            indice = self.indice_actual
        if indice is None or indice >= len(self.pestanas):
            return False
        pestana = self.pestanas[indice]
        if indice == self.indice_actual:
            pestana["contenido"] = self.editor.get("1.0", "end-1c")
        ruta = pestana["ruta"]
        if ruta is None:
            ruta = filedialog.asksaveasfilename(
                title="Guardar programa",
                defaultextension=".codice",
                filetypes=[("Programas de Codice", "*.codice")],
                initialdir=os.path.dirname(pestana["ruta"]) if pestana["ruta"]
                else os.path.join(carpeta_recursos(), "ejemplos"))
            if not ruta:
                return False
            pestana["ruta"] = ruta
        try:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(pestana["contenido"])
            pestana["guardado"] = pestana["contenido"]
            pestana["sucio"] = False
        except OSError as e:
            messagebox.showerror("No se pudo guardar", str(e))
            return False
        self._pintar_tabs()
        if indice == self.indice_actual:
            self._actualizar_posicion()
        return True

    def guardar_como(self):
        i = self.indice_actual
        if i is None or i >= len(self.pestanas):
            return False
        pestana = self.pestanas[i]
        ruta = filedialog.asksaveasfilename(
            title="Guardar programa como",
            defaultextension=".codice",
            filetypes=[("Programas de Codice", "*.codice")],
            initialfile=os.path.basename(pestana["ruta"]) if pestana["ruta"] else "programa.codice",
            initialdir=os.path.dirname(pestana["ruta"]) if pestana["ruta"]
            else self.raiz_explorador)
        if not ruta:
            return False
        pestana["ruta"] = ruta
        return self.guardar(i)

    def _descartar_indice(self, i):
        self.pestanas[i]["contenido"] = self.pestanas[i]["guardado"]
        self.pestanas[i]["sucio"] = False
        if i == self.indice_actual:
            self.editor.delete("1.0", "end")
            self.editor.insert("1.0", self.pestanas[i]["guardado"])
            self._actualizar_lineas()
            self.resaltar()
            self._actualizar_posicion()
        self._pintar_tabs()

    def _confirmar_guardar_indice(self, i):
        if i is None or i >= len(self.pestanas):
            return True
        if not self.pestanas[i]["sucio"]:
            return True
        respuesta = messagebox.askyesnocancel(
            "Guardar cambios",
            "¿Guardar los cambios antes de continuar?",
            parent=self)
        if respuesta is None:
            return False
        if respuesta:
            return self.guardar(i)
        self._descartar_indice(i)
        return True

    def _cerrar_pestaña(self, i):
        if not self._confirmar_guardar_indice(i):
            return
        del self.pestanas[i]
        if not self.pestanas:
            self.pestanas.append({"ruta": None, "contenido": "",
                                  "guardado": "", "sucio": False})
            self._cargar_editor_indice(0)
        else:
            self._cargar_editor_indice(min(i, len(self.pestanas) - 1))
        self._recrear_tabs()

    def _cerrar_actual(self):
        if self.indice_actual is not None:
            self._cerrar_pestaña(self.indice_actual)

    # ------------------------------------------------------------------
    # Ayudas
    # ------------------------------------------------------------------
    def manual_rapido(self):
        ventana = tk.Toplevel(self)
        ventana.title("Manual rapido de Codice")
        ventana.geometry("760x560")
        ventana.configure(bg=FONDO)
        texto = tk.Text(ventana, wrap="word", bg=FONDO, fg=TEXTO,
                        font=("Ubuntu Mono", 10), padx=12, pady=10,
                        relief="flat", state="normal")
        texto.pack(fill="both", expand=True, padx=6, pady=6)
        texto.insert("1.0", MANUAL_RAPIDO)
        texto.config(state="disabled")

    def acerca_de(self):
        messagebox.showinfo(
            "Acerca de Códice",
            "Códice version {}\n\n".format(VERSION) +
            "Un lenguaje de programacion completamente en español.\n" +
            "Incluye editor con pestanas, explorador y terminal,\n" +
            "y bibliotecas para matematicas, textos, listas, fechas,\n" +
            "archivos, JSON, finanzas y sistema.\n\n" +
            "Hecho con Python.")

    def salir(self):
        self._al_cerrar()

    def _abrir_editor_texto(self):
        if hasattr(self, "_texto") and self._texto.winfo_exists():
            self._texto.lift()
            self._texto.focus_set()
            return
        self._texto = EditorTexto(self)

    def _abrir_texto(self, ruta):
        self._abrir_editor_texto()
        self._texto.abrir(ruta)

    def _abrir_texto_dialogo(self):
        ruta = filedialog.askopenfilename(
            title="Abrir archivo de texto",
            filetypes=[("Todos los archivos", "*.*"),
                       ("Texto", "*.txt *.md *.json *.csv *.log"),
                       ("Codice", "*.codice")])
        if ruta:
            self._abrir_texto(ruta)

    def _al_doble_explorador(self, evento):
        iid = self.arbol.identify_row(evento.y)
        if not iid:
            return
        if iid.endswith(".codice"):
            self.abrir_pestaña(iid)
        else:
            self._abrir_texto(iid)

    def _al_cerrar(self):
        try:
            if self._after_id:
                self.after_cancel(self._after_id)
        except Exception:
            pass
        self.winfo_toplevel().destroy()


class EditorTexto(tk.Toplevel):
    """Editor de texto simple, linea por linea, para cualquier archivo."""

    def __init__(self, maestro):
        super().__init__(maestro)
        self.title("Editor de texto")
        self.geometry("920x620")
        self.minsize(620, 420)
        self.configure(bg=FONDO)
        self.ruta = None
        self.original = ""
        self.sucio = False

        barra = tk.Frame(self, bg=BARRA, height=34)
        barra.pack_propagate(False)
        barra.pack(fill="x")

        def boton(texto, comando, fondo=AZUL):
            b = tk.Button(barra, text=texto, command=comando, bg=fondo,
                         fg="white", activebackground="#1f8ad6",
                         activeforeground="white", relief="flat", bd=0,
                         font=("Ubuntu Sans", 9), padx=10, pady=4,
                         cursor="hand2")
            b.pack(side="left", padx=3, pady=4)
            b.bind("<Enter>", lambda e, x=b: x.config(bg="#1f8ad6"))
            b.bind("<Leave>", lambda e, x=b, f=fondo: x.config(bg=f))
            return b

        boton("Nuevo", self.nuevo, "#0e639e")
        boton("Abrir...", self.abrir_dialogo, "#3a3d41")
        boton("Guardar", self.guardar, "#3a3d41")
        boton("Cerrar", self._al_cerrar, "#a12b2b")

        area = tk.Frame(self, bg=FONDO)
        area.pack(fill="both", expand=True)
        area.columnconfigure(1, weight=1)
        area.rowconfigure(0, weight=1)

        self.lineas = tk.Text(area, width=5, bg=FONDO, fg="#858585", bd=0,
                             highlightthickness=0, padx=4, pady=8,
                             font=("Ubuntu Mono", 11), state="disabled",
                             takefocus=0, wrap="none")
        self.lineas.grid(row=0, column=0, sticky="nsew")

        self.editor = tk.Text(area, wrap="none", undo=True, bg=FONDO,
                             fg=TEXTO, insertbackground="white",
                             font=("Ubuntu Mono", 11), padx=10, pady=8,
                             relief="flat", highlightthickness=0,
                             borderwidth=0, width=80)
        self.editor.grid(row=0, column=1, sticky="nsew")

        self.vbar = ttk.Scrollbar(area, orient="vertical")
        self.vbar.grid(row=0, column=2, sticky="ns")
        self.hbar = ttk.Scrollbar(area, orient="horizontal")
        self.hbar.grid(row=1, column=1, sticky="ew")
        self.editor.config(yscrollcommand=self._on_yscroll,
                          xscrollcommand=self._on_xscroll)
        self.vbar.config(command=self.editor.yview)
        self.hbar.config(command=self.editor.xview)

        self.editor.tag_configure("linea_actual", background="#2a2d2e")
        self.lineas.tag_configure("num_actual", foreground="#ffffff")

        self.estado = tk.Label(self, text="Listo", bg=PANEL, fg=TEXTO_APAGADO,
                              font=("Ubuntu Sans", 9), anchor="w", padx=10)
        self.estado.pack(fill="x", side="bottom")

        self.editor.bind("<KeyRelease>", self._al_escribir)
        self.editor.bind("<ButtonRelease>", lambda e: self._marcar_linea_actual())
        self.editor.bind("<Control-s>", lambda e: self.guardar())
        self.editor.bind("<Control-o>", lambda e: self.abrir_dialogo())
        self.editor.bind("<Control-n>", lambda e: self.nuevo())
        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)
        self._actualizar_lineas()
        self._marcar_linea_actual()
        self.editor.focus_set()

    def _on_yscroll(self, first, last):
        self.lineas.yview_moveto(first)
        self.vbar.set(first, last)

    def _on_xscroll(self, first, last):
        self.hbar.set(first, last)

    def _actualizar_lineas(self):
        total = int(self.editor.index("end-1c").split(".")[0])
        self.lineas.config(state="normal")
        self.lineas.delete("1.0", "end")
        if total > 0:
            self.lineas.insert("1.0", "\n".join(str(n) for n in range(1, total + 1)))
        self.lineas.config(state="disabled")
        self._marcar_linea_actual()

    def _marcar_linea_actual(self, evento=None):
        try:
            fila = int(self.editor.index("insert").split(".")[0])
        except Exception:
            return
        self.editor.tag_remove("linea_actual", "1.0", "end")
        self.editor.tag_add("linea_actual", "{}.0".format(fila),
                            "{}.end+1c".format(fila))
        try:
            total = int(self.lineas.index("end-1c").split(".")[0])
        except Exception:
            total = 0
        if total > 0:
            fila = min(fila, total)
            self.lineas.tag_remove("num_actual", "1.0", "end")
            self.lineas.tag_add("num_actual", "{}.0".format(fila),
                               "{}.end".format(fila))

    def _al_escribir(self, evento=None):
        self.sucio = True
        self.estado.config(text="Modificado")
        self._actualizar_lineas()
        self._marcar_linea_actual()

    def abrir_dialogo(self):
        ruta = filedialog.askopenfilename(
            title="Abrir archivo de texto",
            filetypes=[("Todos los archivos", "*.*"),
                       ("Texto", "*.txt *.md *.json *.csv *.log"),
                       ("Codice", "*.codice")])
        if ruta:
            self.abrir(ruta)

    def abrir(self, ruta):
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                contenido = f.read()
        except UnicodeDecodeError:
            try:
                with open(ruta, "r", encoding="latin-1") as f:
                    contenido = f.read()
            except OSError as e:
                messagebox.showerror("No se pudo abrir", str(e), parent=self)
                return
        except OSError as e:
            messagebox.showerror("No se pudo abrir", str(e), parent=self)
            return
        self.ruta = ruta
        self.original = contenido
        self.sucio = False
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", contenido)
        self.editor.edit_reset()
        self._actualizar_lineas()
        self._marcar_linea_actual()
        self.estado.config(text="Listo")
        self.title("Editor de texto - " + os.path.basename(ruta))

    def nuevo(self):
        self.ruta = None
        self.original = ""
        self.sucio = False
        self.editor.delete("1.0", "end")
        self.editor.edit_reset()
        self._actualizar_lineas()
        self._marcar_linea_actual()
        self.estado.config(text="Nuevo texto (sin guardar)")
        self.title("Editor de texto")

    def guardar(self):
        if self.ruta is None:
            ruta = filedialog.asksaveasfilename(
                title="Guardar texto",
                defaultextension=".txt",
                filetypes=[("Archivo de texto", "*.txt"),
                           ("Todos los archivos", "*.*")])
            if not ruta:
                return False
            self.ruta = ruta
        try:
            contenido = self.editor.get("1.0", "end-1c")
            with open(self.ruta, "w", encoding="utf-8") as f:
                f.write(contenido)
            self.original = contenido
            self.sucio = False
            self.estado.config(text="Guardado")
            self.title("Editor de texto - " + os.path.basename(self.ruta))
            return True
        except OSError as e:
            messagebox.showerror("No se pudo guardar", str(e), parent=self)
            return False

    def _al_cerrar(self):
        if self.sucio:
            respuesta = messagebox.askyesnocancel(
                "Guardar cambios",
                "¿Guardar los cambios antes de cerrar?",
                parent=self)
            if respuesta is None:
                return
            if respuesta and not self.guardar():
                return
        self.destroy()


MANUAL_RAPIDO = """CÓDICE - LENGUAJE DE PROGRAMACIÓN EN ESPAÑOL

COMENTARIOS
    # esto es un comentario

VARIABLES
    variable nombre = valor
    nombre = nuevo_valor

TIPOS
    numero     10, 3.14
    texto      "hola", 'hola'
    logico     verdadero, falso
    lista      [1, 2, 3]
    diccionario  {"clave": valor}
    nulo       nulo

OPERADORES
    +  -  *  /  div  mod  ^
    ==  !=  <  <=  >  >=
    y   o   no
    en          (pertenencia: 2 en [1,2,3])

CONDICIONAL
    si condicion
        ...
    sino si otra
        ...
    sino
        ...
    fin

CICLOS
    mientras condicion
        ...
    fin

    para i en rango(1, 11)
        ...
    fin

    para cada elemento en lista
        ...
    fin

    romper        (sale del ciclo)
    continuar     (pasa a la siguiente vuelta)

FUNCIONES
    funcion nombre(parametro, otro = 10)
        retornar valor
    fin

    # funcion anonima
    variable doble = funcion(x)
        retornar x * 2
    fin

CLASES
    clase Persona
        variable contador = 0
        funcion inicializar(nombre)
            esto.nombre = nombre
        fin
        funcion saludar()
            retornar "Hola " + esto.nombre
        fin
    fin

    variable p = crear Persona("Ana")
    imprimir(p.saludar())

EXCEPCIONES
    intentar
        ...
    atrapar error
        imprimir(error)
    finalmente
        ...
    fin

    lanzar("mensaje de error")

MODULOS (BIBLIOTECAS)
    importar "matematicas" como mates
    importar "textos" como textos
    importar "listas" como listas
    importar "fechas" como fechas
    importar "archivos" como archivos
    importar "finanzas" como finanzas
    importar "datos_json" como datos_json
    importar "sistema" como sistema
    importar "escritorio" como esc
    importar "base_de_datos" como bd
    importar "reportes_pdf" como rep
    importar "calculos" como cal
    importar "graficas" como graf

    imprimir(mates.factorial(5))

FUNCIONES INTEGRADAS (ALGUNAS)
    imprimir(...)        escribir(...)       leer(...)
    texto(x)  numero(x)  entero(x)  logico(x)  tipo(x)
    longitud(x)  rango(a, b, paso)  lista(...)  diccionario()
    absoluto(x)  redondear(x, n)  maximo(...)  minimo(...)
    raiz(x)  potencia(a, b)  logaritmo(x, base)
    leer_archivo(ruta)   escribir_archivo(ruta, texto)
    json_codificar(x)    json_decodificar(texto)
    ahora()  hoy()  crear_fecha(anio, mes, dia)
    sumar_dias(fecha, n)  diferencia_dias(fecha1, fecha2)

METODOS DE LISTAS
    lista.agregar(x)   lista.quitar()   lista.longitud()
    lista.ordenar()    lista.invertir() lista.indice(x)
    lista.contiene(x)  lista.rebanar(a, b)
    lista.mapear(f)    lista.filtrar(f) lista.reducir(f)
    lista.unir(", ")   lista.sin_repetidos()

METODOS DE TEXTOS
    texto.mayusculas()  texto.minusculas()  texto.separar(", ")
    texto.reemplazar(a, b)  texto.contiene(x)  texto.longitud()
    texto.quitar_espacios() texto.repetir(n)  texto.invertir()

BIBLIOTECAS PARA APLICACIONES COMPLETAS
    escritorio : ventanas, botones, campos, listas, dialogos y dibujo
    base_de_datos : SQLite (tablas, consultas, actualizar, eliminar)
    reportes_pdf : PDF con titulos, parrafos, tablas e imagenes
    graficas : barras, lineas y pastel (en PDF o en una ventana)
    calculos : estadistica, regresion, matrices, integrales y unidades

    importar "escritorio" como esc
    variable app = esc.aplicacion("Mi app", 520, 400)
    esc.etiqueta(app, "Nombre:")
    esc.boton(app, "Aceptar", funcion() esc.mensaje("Hola", "Saludo") fin)
    esc.ejecutar(app)

    importar "base_de_datos" como bd
    variable conn = bd.conectar("datos.db")
    bd.crear_tabla(conn, "productos", {"id": "INTEGER PRIMARY KEY", "nombre": "TEXT"})
    bd.insertar(conn, "productos", {"nombre": "Pluma"})
    imprimir(bd.seleccionar(conn, "productos"))

    importar "reportes_pdf" como rep
    importar "graficas" como graf
    variable pdf = rep.nuevo("reporte.pdf", "Ventas")
    pdf.titulo("Ventas")
    graf.barras(pdf, ["Ene", "Feb"], [10, 20], "Ventas")
    pdf.guardar()

CONSOLA
    Escribe codigo en el campo inferior y pulsa Enviar.
    F5 ejecuta el programa de la pestaña activa.
    Ctrl+W cierra la pestaña actual.
"""


def main():
    raiz = tk.Tk()
    raiz.title("Códice - Editor y Terminal")
    raiz.geometry("1180x720")
    raiz.minsize(820, 520)
    raiz.configure(bg=FONDO)
    try:
        raiz.iconbitmap(os.path.join(carpeta_recursos(), "assets", "icono.ico"))
    except Exception:
        pass
    app = EditorCodice(raiz)
    app.pack(fill="both", expand=True)
    ejemplo = os.path.join(_carpeta_proyecto(), "app_generada.codice")
    if not os.path.isfile(ejemplo):
        ejemplo = os.path.join(carpeta_recursos(), "ejemplos", "01_hola_mundo.codice")
    if os.path.isfile(ejemplo):
        app.abrir_pestaña(ejemplo)
    else:
        app.pestanas.append({"ruta": None,
                             "contenido": "# Bienvenido a Códice IDE\n"
                                          "# Escribe tu codigo aqui y pulsa Ejecutar (F5)\n",
                             "guardado": "", "sucio": False})
        app._cargar_editor_indice(0)
        app._recrear_tabs()
    raiz.mainloop()


if __name__ == "__main__":
    main()
