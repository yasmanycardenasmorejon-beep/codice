# -*- coding: utf-8 -*-
"""Desinstalador grafico de Codice para Windows."""

import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import instalacion as inst  # noqa: E402

AZUL = "#0d2a54"
BLANCO = "#f0f4fa"
DORADO = "#f0c458"


def main():
    raiz = tk.Tk()
    raiz.title("Desinstalador de Códice")
    raiz.geometry("560x360")
    raiz.resizable(False, False)
    raiz.configure(bg=AZUL)
    try:
        raiz.iconbitmap(os.path.join(inst.carpeta_recursos(), "assets", "icono.ico"))
    except Exception:
        pass

    tk.Label(raiz, text="Desinstalar Códice", bg=AZUL, fg=BLANCO,
             font=("Segoe UI", 18, "bold")).pack(pady=(28, 6))
    tk.Label(raiz, text="Ruta: {}".format(inst.ruta_instalacion()),
             bg=AZUL, fg="#a9c1e4", font=("Segoe UI", 9)).pack()

    estado = tk.Label(raiz, text="", bg=AZUL, fg=DORADO,
                      font=("Segoe UI", 9))
    estado.pack(pady=12)
    progreso = ttk.Progressbar(raiz, mode="determinate", maximum=3)
    progreso.pack(fill="x", padx=40)

    def quitar():
        if not inst.instalado():
            messagebox.showinfo("Códice", "No hay ninguna instalación.")
            return
        if not messagebox.askyesno("Desinstalar",
                                   "¿Seguro que deseas desinstalar Códice?"):
            return

        def paso(n, total, texto):
            progreso.config(maximum=total, value=n)
            estado.config(text=texto)
            raiz.update()

        try:
            inst.desinstalar(paso)
            estado.config(text="Códice se desinstaló correctamente.")
            messagebox.showinfo("Listo", "Códice se quitó del sistema.")
            raiz.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(raiz, text="Desinstalar", command=quitar, bg="#8a2f2f",
              fg=BLANCO, activebackground="#a83c3c", relief="flat",
              font=("Segoe UI", 11, "bold"), padx=24, pady=8).pack(pady=10)
    raiz.mainloop()


if __name__ == "__main__":
    main()
