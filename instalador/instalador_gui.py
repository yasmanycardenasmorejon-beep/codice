# -*- coding: utf-8 -*-
"""Instalador grafico de Codice para Windows.

Uso:
    InstaladorCodice.exe                    # instalar / reinstalar / desinstalar
    InstaladorCodice.exe --actualizar       # actualiza el lenguaje desde la carpeta del ejecutable
    InstaladorCodice.exe --actualizar --origen D:\\ruta\\al\\lenguaje
"""

import os
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import instalacion as inst  # noqa: E402

AZUL = "#0d2a54"
AZUL_CLARO = "#1f5aa8"
DORADO = "#f0c458"
BLANCO = "#f0f4fa"


class Instalador(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre, bg=AZUL)
        self.ruta_logo = os.path.join(inst.carpeta_recursos(), "assets", "logo.png")
        self._construir()

    def _construir(self):
        self.columnconfigure(0, weight=1)

        # Encabezado
        encabezado = tk.Frame(self, bg=AZUL)
        encabezado.grid(row=0, column=0, sticky="ew", padx=28, pady=(24, 6))
        try:
            from PIL import Image, ImageTk
            imagen = Image.open(self.ruta_logo).resize((84, 84))
            self._logo = ImageTk.PhotoImage(imagen)
            tk.Label(encabezado, image=self._logo, bg=AZUL).pack(side="left")
        except Exception:
            pass
        textos = tk.Frame(encabezado, bg=AZUL)
        textos.pack(side="left", padx=18)
        tk.Label(textos, text="Códice", bg=AZUL, fg=BLANCO,
                 font=("Segoe UI", 24, "bold")).pack(anchor="w")
        tk.Label(textos, text="Lenguaje de programación en español",
                 bg=AZUL, fg=DORADO,
                 font=("Segoe UI", 11)).pack(anchor="w")
        tk.Label(textos, text="Versión del paquete {}".format(inst.version_paquete()),
                 bg=AZUL, fg="#a9c1e4",
                 font=("Segoe UI", 9)).pack(anchor="w")

        # Cuerpo
        cuerpo = tk.Frame(self, bg=AZUL)
        cuerpo.grid(row=1, column=0, sticky="nsew", padx=28, pady=12)
        self.rowconfigure(1, weight=1)

        self.etiqueta_estado = tk.Label(
            cuerpo, text="Listo para instalar en:\n{}".format(inst.ruta_instalacion()),
            bg=AZUL, fg=BLANCO, font=("Segoe UI", 10), justify="left",
            wraplength=580)
        self.etiqueta_estado.pack(anchor="w", pady=(0, 10))

        self.progreso = ttk.Progressbar(cuerpo, mode="determinate", maximum=6)
        self.progreso.pack(fill="x", pady=(0, 6))

        self.etiqueta_paso = tk.Label(cuerpo, text="", bg=AZUL, fg="#a9c1e4",
                                      font=("Segoe UI", 9))
        self.etiqueta_paso.pack(anchor="w", pady=(0, 16))

        botones = tk.Frame(cuerpo, bg=AZUL)
        botones.pack(anchor="w")

        self.boton_instalar = tk.Button(
            botones, text="Instalar", command=self.instalar, bg=AZUL_CLARO,
            fg=BLANCO, activebackground="#2f78d6", relief="flat",
            font=("Segoe UI", 11, "bold"), padx=20, pady=9, cursor="hand2")
        self.boton_instalar.pack(side="left", padx=(0, 8))

        self.boton_actualizar = tk.Button(
            botones, text="Actualizar", command=self.actualizar, bg="#2f6f4e",
            fg=BLANCO, activebackground="#3c8a63", relief="flat",
            font=("Segoe UI", 10, "bold"), padx=14, pady=9, cursor="hand2")
        self.boton_actualizar.pack(side="left", padx=4)

        self.boton_desinstalar = tk.Button(
            botones, text="Desinstalar", command=self.desinstalar, bg="#3a4a63",
            fg=BLANCO, activebackground="#4a5c78", relief="flat",
            font=("Segoe UI", 10), padx=14, pady=9, cursor="hand2")
        self.boton_desinstalar.pack(side="left", padx=4)

        self.boton_probar = tk.Button(
            botones, text="Probar terminal", command=self.probar_terminal,
            bg="#3a4a63", fg=BLANCO, activebackground="#4a5c78", relief="flat",
            font=("Segoe UI", 10), padx=12, pady=9, cursor="hand2")
        self.boton_probar.pack(side="left", padx=4)

        nota = tk.Label(
            cuerpo,
            text="Instalar copia el lenguaje y las bibliotecas. Actualizar sustituye "
                 "solo los ejecutables (codice.exe, IDE, diseñador, compilador) "
                 "sin tocar tus datos. Las copias reintentan pocas veces si un "
                 "archivo esta abierto y luego avisan con el detalle.",
            bg=AZUL, fg="#a9c1e4", font=("Segoe UI", 9), justify="left",
            wraplength=600)
        nota.pack(anchor="w", pady=(18, 0))

        if inst.instalado():
            self.etiqueta_estado.config(
                text="Ya hay una versión instalada ({}).\nPaquete: {}\nRuta: {}".format(
                    inst.version_instalacion() or "desconocida",
                    inst.version_paquete(),
                    inst.ruta_instalacion()))
            self.boton_instalar.config(text="Reinstalar")

    # ------------------------------------------------------------------
    def _progreso(self, paso, total, texto):
        self.progreso.config(maximum=total, value=paso)
        self.etiqueta_paso.config(text=texto)
        self.update_idletasks()
        self.update()

    def _bloquear(self, estado):
        for boton in (self.boton_instalar, self.boton_actualizar,
                      self.boton_desinstalar, self.boton_probar):
            boton.config(state="disabled" if estado else "normal")
        self.boton_instalar.config(
            text="Reinstalar" if inst.instalado() else "Instalar")

    def _etiqueta_estado(self):
        self.etiqueta_estado.config(
            text="Instalado: {}\nPaquete: {}\nRuta: {}".format(
                inst.version_instalacion() or "no instalado",
                inst.version_paquete(),
                inst.ruta_instalacion()))

    def instalar(self):
        self._bloquear(True)
        try:
            inst.instalar(self._progreso)
            messagebox.showinfo(
                "Instalación completa",
                "Códice quedó instalado en:\n{}\n\n"
                "Ya puedes abrir una terminal y escribir 'codice'.".format(
                    inst.ruta_instalacion()))
            self._etiqueta_estado()
        except Exception as e:
            messagebox.showerror("Error de instalación", str(e))
        finally:
            self._bloquear(False)

    def actualizar(self, origen=None):
        if not inst.instalado():
            messagebox.showinfo(
                "Códice",
                "No hay una instalación en {}\nEscribe Instalar primero.".format(
                    inst.ruta_instalacion()))
            return
        if origen is None:
            origen = inst.carpeta_paquete() or inst.carpeta_recursos()
        self._bloquear(True)
        try:
            inst.actualizar(origen, self._progreso)
            messagebox.showinfo(
                "Actualización completa",
                "Códice quedó actualizado a {}.\n\n{}".format(
                    inst.version_instalacion(), inst.ruta_instalacion()))
            self._etiqueta_estado()
        except Exception as e:
            messagebox.showerror("Error al actualizar", str(e))
        finally:
            self._bloquear(False)

    def desinstalar(self):
        if not inst.instalado():
            messagebox.showinfo("Códice", "No hay ninguna instalación.")
            return
        if not messagebox.askyesno(
                "Desinstalar", "¿Seguro que deseas desinstalar Códice?"):
            return
        self._bloquear(True)
        try:
            inst.desinstalar(self._progreso)
            messagebox.showinfo("Desinstalado", "Códice se quitó del sistema.")
            self._etiqueta_estado()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            self._bloquear(False)

    def probar_terminal(self):
        ruta = inst.ruta_instalacion()
        if not inst.instalado():
            messagebox.showinfo("Códice", "Primero debes instalar Códice.")
            return
        try:
            subprocess.Popen(["cmd", "/k",
                              "cd /d \"{}\" && echo Terminal de Codice && codice".format(ruta)])
        except Exception as e:
            messagebox.showerror("No se pudo abrir", str(e))


def _argumentos():
    origen = None
    actualizar = False
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--actualizar":
            actualizar = True
        elif args[i] == "--origen" and i + 1 < len(args):
            origen = args[i + 1]
            i += 1
        i += 1
    return actualizar, origen


def main():
    raiz = tk.Tk()
    raiz.title("Instalador de Códice")
    raiz.geometry("780x580")
    raiz.resizable(False, False)
    raiz.configure(bg=AZUL)
    try:
        raiz.iconbitmap(os.path.join(inst.carpeta_recursos(), "assets", "icono.ico"))
    except Exception:
        pass
    estilo = ttk.Style()
    try:
        estilo.theme_use("clam")
    except Exception:
        pass
    estilo.configure("TProgressbar", background=DORADO, troughcolor="#24406b",
                    bordercolor="#24406b", lightcolor=DORADO, darkcolor=DORADO)
    app = Instalador(raiz)
    app.pack(fill="both", expand=True)
    actualizar, origen = _argumentos()
    if actualizar:
        raiz.after(300, lambda: app.actualizar(origen))
    raiz.mainloop()


if __name__ == "__main__":
    main()
