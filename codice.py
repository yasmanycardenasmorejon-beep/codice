# -*- coding: utf-8 -*-
"""Terminal de Codice: punto de entrada de linea de comandos.

Uso:
    codice                          Abre la terminal interactiva (REPL)
    codice programa.codice          Ejecuta un programa
    codice programa.codice a b c    Ejecuta pasando argumentos
    codice --ejecutar "codigo"      Ejecuta codigo directamente
    codice --version                Muestra la version
    codice --ayuda                  Muestra esta ayuda
"""

import json
import os
import shutil
import subprocess
import sys
import webbrowser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from interprete.nucleo import (  # noqa: E402
    BANNER, NOMBRE, VERSION, colorear, configurar_consola, ejecutar_archivo,
    ejecutar_codigo, ejecutar_repl, habilitar_colores,
)
from interprete.errores import (  # noqa: E402
    ErrorCodice, formatear_error, guardar_registro as guardar_fallos,
    registrar_fallo,
)
from interprete.parser import parsear  # noqa: E402

AYUDA = """Terminal de Codice - Lenguaje de programacion en espanol

USO:
    codice [opciones] [archivo] [argumentos...]

OPCIONES:
    (sin opciones)              Abre la terminal interactiva
    archivo.codice              Ejecuta el programa indicado
    --ejecutar "codigo"         Ejecuta el codigo dado entre comillas
    --analizar archivo.codice   Revisa la sintaxis sin ejecutar
    traducir origen destino     Convierte Codice/Python o copia un binario
    --depurar                  Muestra un registro extenso de fallos y lo guarda en errores.log
    --version, -v               Muestra la version
    --ayuda, -h                 Muestra esta ayuda
    --sin-colores               Desactiva los colores de la terminal

GESTION DE LIBRERIAS:
    instalar <paquete|archivo> Instala una libreria (del registro o un archivo)
    publicar <archivo> <nombre> Publica una libreria en el registro de la PC
    paquetes                    Lista las librerias publicadas
    nueva-libreria nombre       Crea el esqueleto de una libreria nueva
    ejemplos                    Lista los ejemplos practicos (cookbook)
    docs                        Abre el manual en PDF

COMANDOS DE LA TERMINAL INTERACTIVA:
    ruta, cambiar, listar, buscar, ver, copiar, mover,
    crear_carpeta, eliminar, limpiar, reiniciar, ayuda, salir

EJEMPLOS:
    codice hola_mundo.codice
    codice hola_mundo.codice Juan 30
    codice --ejecutar "imprimir(\\"Hola mundo\\")"
    codice instalar mimodulo.codice
    codice publicar mimodulo.codice mimodulo
    codice instalar mimodulo
    codice nueva-libreria matematica

Dentro del codigo, los argumentos del programa estan en 'argumentos'.
"""


def ruta_paquetes():
    """Carpeta de paquetes publicados en esta PC."""
    if getattr(sys, "frozen", False):
        base = os.path.dirname(os.path.abspath(sys.executable))
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    ruta = os.path.join(base, "paquetes")
    if not os.path.isdir(ruta):
        try:
            os.makedirs(ruta, exist_ok=True)
        except OSError:
            pass
    return ruta


def ruta_registro():
    return os.path.join(ruta_paquetes(), "registro.json")


def cargar_registro():
    ruta = ruta_registro()
    if not os.path.isfile(ruta):
        return {"paquetes": {}}
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            datos = json.load(f)
        if not isinstance(datos, dict):
            return {"paquetes": {}}
        if "paquetes" not in datos:
            datos["paquetes"] = {}
        return datos
    except (OSError, ValueError):
        return {"paquetes": {}}


def guardar_registro(datos):
    with open(ruta_registro(), "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    return True


def comando_publicar(archivo, nombre):
    if not os.path.isfile(archivo):
        sys.stdout.write("No se encontro '{}'\n".format(archivo))
        return 1
    nombre = "".join(c for c in str(nombre) if c.isalnum() or c == "_").lower()
    if not nombre:
        sys.stdout.write("Nombre invalido.\n")
        return 1
    destino = os.path.join(ruta_paquetes(), nombre + ".codice")
    try:
        shutil.copy2(archivo, destino)
    except OSError as e:
        sys.stdout.write("No se pudo publicar: {}\n".format(e))
        return 1
    registro = cargar_registro()
    registro["paquetes"][nombre] = {
        "archivo": destino,
        "version": "1.0",
        "descripcion": "",
    }
    guardar_registro(registro)
    sys.stdout.write("Paquete publicado: {}\n".format(nombre))
    return 0


def comando_paquetes():
    registro = cargar_registro()
    nombres = sorted(registro["paquetes"].keys())
    if not nombres:
        sys.stdout.write("No hay paquetes publicados. Usa 'codice publicar'.\n")
        return 0
    sys.stdout.write("Paquetes publicados:\n")
    for nombre in nombres:
        info = registro["paquetes"][nombre]
        sys.stdout.write("  {} (v{})\n".format(nombre, info.get("version", "?")))
    return 0


def ruta_librerias():
    """Carpeta donde se instalan las librerias de Codice en esta PC."""
    if getattr(sys, "frozen", False):
        base = os.path.dirname(os.path.abspath(sys.executable))
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    ruta = os.path.join(base, "librerias")
    if not os.path.isdir(ruta):
        alterno = os.path.join(os.environ.get("LOCALAPPDATA", base),
                               "Codice", "librerias")
        if os.path.isdir(alterno):
            ruta = alterno
    return ruta


def ruta_recursos(nombre):
    if getattr(sys, "frozen", False):
        base = os.path.dirname(os.path.abspath(sys.executable))
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    ruta = os.path.join(base, nombre)
    if os.path.isdir(ruta):
        return ruta
    return os.path.join(os.environ.get("LOCALAPPDATA", base), "Codice", nombre)


PLANTILLA_LIBRERIA = '''# {nombre} - libreria de Codice
# Se usa con:  importar "{nombre}" como {alias}
#
# Escribe aqui tus funciones. Evita los nombres de los comandos basicos
# (imprimir, leer, longitud, ruta_actual, ...).

funcion saludar()
    retornar "Hola desde {nombre}"
fin
'''


def comando_instalar(entrada):
    if os.path.isfile(entrada):
        try:
            destino = os.path.join(ruta_librerias(), os.path.basename(entrada))
            shutil.copy2(entrada, destino)
        except OSError as e:
            sys.stdout.write(colorear(
                "No se pudo instalar: {}\n".format(e), "rojo", False))
            return 1
        sys.stdout.write("Libreria instalada en {}\n".format(destino))
        return 0
    registro = cargar_registro()
    nombre = str(entrada).lower()
    if nombre not in registro["paquetes"]:
        sys.stdout.write("No se encontro el paquete '{}'. Usa 'codice paquetes'.\n".format(entrada))
        return 1
    origen = registro["paquetes"][nombre].get("archivo", "")
    if not os.path.isfile(origen):
        origen = os.path.join(ruta_paquetes(), nombre + ".codice")
    if not os.path.isfile(origen):
        sys.stdout.write("El paquete '{}' no tiene archivo disponible.\n".format(nombre))
        return 1
    try:
        destino = os.path.join(ruta_librerias(), nombre + ".codice")
        shutil.copy2(origen, destino)
    except OSError as e:
        sys.stdout.write("No se pudo instalar: {}\n".format(e))
        return 1
    sys.stdout.write("Paquete instalado: {}\n".format(destino))
    return 0


def comando_nueva_libreria(nombre):
    nombre = "".join(c for c in str(nombre) if c.isalnum() or c == "_")
    if not nombre:
        sys.stdout.write("Nombre invalido.\n")
        return 1
    ruta = os.path.join(ruta_librerias(), nombre + ".codice")
    if os.path.exists(ruta):
        sys.stdout.write("Ya existe '{}'\n".format(ruta))
        return 1
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(PLANTILLA_LIBRERIA.format(nombre=nombre, alias=nombre[:3]))
    sys.stdout.write("Libreria creada: {}\n".format(ruta))
    return 0


def comando_ejemplos():
    carpeta = ruta_recursos("ejemplos")
    if not os.path.isdir(carpeta):
        sys.stdout.write("No se encontro la carpeta de ejemplos.\n")
        return 1
    for nombre in sorted(os.listdir(carpeta)):
        if nombre.endswith(".codice"):
            sys.stdout.write("  {}\n".format(nombre))
    return 0


def comando_docs():
    ruta = os.path.join(ruta_recursos("manual"), "MANUAL.pdf")
    if not os.path.isfile(ruta):
        sys.stdout.write("No se encontro el manual.\n")
        return 1
    if os.name == "nt":
        os.startfile(ruta)
    else:
        webbrowser.open(ruta)
    return 0


def comando_analizar(archivo):
    if not os.path.isfile(archivo):
        sys.stdout.write("No se encontro '{}'\n".format(archivo))
        return 1
    try:
        with open(archivo, "r", encoding="utf-8") as f:
            contenido = f.read()
    except OSError as e:
        sys.stdout.write("No se pudo leer: {}\n".format(e))
        return 1
    try:
        parsear(contenido)
    except ErrorCodice as e:
        sys.stdout.write("Errores de sintaxis:\n{}\n".format(e.texto()))
        return 1
    sys.stdout.write("Sin errores de sintaxis.\n")
    return 0


def sistema_actual():
    if os.name == "nt":
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"


def comando_compilar(archivo, plataforma):
    if not os.path.isfile(archivo):
        sys.stdout.write("No se encontro '{}'\n".format(archivo))
        return 1
    if plataforma not in ("windows", "linux", "macos", "android"):
        sys.stdout.write("Plataforma no valida: {}\n".format(plataforma))
        return 1
    if plataforma == "android":
        sys.stdout.write("Android requiere un entorno movil (Buildozer en Linux o Termux).\n")
        sys.stdout.write("No se puede generar un .apk desde Windows.\n")
        return 1
    actual = sistema_actual()
    if plataforma != actual:
        sys.stdout.write("Aviso: estas en {} y pides {}. Se generara para {}.\n".format(
            actual, plataforma, actual))
    raiz = os.path.dirname(os.path.abspath(__file__))
    nombre = os.path.splitext(os.path.basename(archivo))[0]
    dist = os.path.join(os.getcwd(), "dist")
    work = os.path.join(os.getcwd(), "build_comp")
    if not os.path.isdir(dist):
        os.makedirs(dist, exist_ok=True)
    if not os.path.isdir(work):
        os.makedirs(work, exist_ok=True)
    nombre_archivo = os.path.basename(archivo)
    lanzador = os.path.join(work, "lanzador.py")
    with open(lanzador, "w", encoding="utf-8") as f:
        f.write(
            "# Lanzador generado por Codice\n"
            "import os, sys, subprocess\n"
            "base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))\n"
            "sys.path.insert(0, base)\n"
            "ruta_codice = os.path.join(base, {})\n".format(repr(nombre_archivo)) +
            "exe_codice = os.path.join(os.path.dirname(os.path.abspath(sys.executable)), 'codice.exe')\n"
            "if os.path.isfile(exe_codice):\n"
            "    subprocess.Popen([exe_codice, ruta_codice])\n"
            "else:\n"
            "    from interprete.nucleo import ejecutar_archivo\n"
            "    ejecutar_archivo(ruta_codice)\n"
        )
    comando = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile",
               "--name", nombre, "--distpath", dist, "--workpath", work,
               "--specpath", work]
    ruta_interprete = os.path.join(raiz, "interprete")
    if os.path.isdir(ruta_interprete):
        comando += ["--add-data", "{};interprete".format(ruta_interprete)]
    ruta_librerias = os.path.join(raiz, "librerias")
    if os.path.isdir(ruta_librerias):
        comando += ["--add-data", "{};librerias".format(ruta_librerias)]
    comando += ["--add-data", "{};.".format(os.path.abspath(archivo)), lanzador]
    try:
        subprocess.run(comando, check=True)
    except Exception as e:
        sys.stdout.write("No se pudo compilar: {}\n".format(e))
        return 1
    extension = ".exe" if actual == "windows" else ""
    sys.stdout.write("Compilado: {}\n".format(os.path.join(dist, nombre + extension)))
    return 0


def principal(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    configurar_consola()
    usar_colores = "--sin-colores" not in argv
    depurar = "--depurar" in argv
    argv = [a for a in argv if a not in ("--sin-colores", "--depurar")]

    if not argv:
        try:
            ejecutar_repl()
        except KeyboardInterrupt:
            pass
        return 0

    primero = argv[0]
    if primero in ("--version", "-v"):
        sys.stdout.write("{} version {}\n".format(NOMBRE, VERSION))
        return 0
    if primero in ("--ayuda", "-h", "--help"):
        sys.stdout.write(AYUDA)
        return 0
    if primero == "--ejecutar":
        if len(argv) < 2:
            sys.stdout.write("Falta el codigo a ejecutar.\n")
            return 1
        codigo = argv[1]
        lineas = codigo.splitlines() or [codigo]
        try:
            ejecutar_codigo(codigo, argumentos=argv[2:])
        except ErrorCodice as e:
            registrar_fallo(e, lineas)
            sys.stdout.write(colorear(formatear_error(e, lineas), "rojo", usar_colores) + "\n")
            return 1
        return 0

    if primero == "compilar":
        if len(argv) < 2:
            sys.stdout.write("Uso: codice compilar <archivo.codice> [--plataforma windows|linux|macos]\n")
            return 1
        archivo = argv[1]
        plataforma = "windows"
        if "--plataforma" in argv:
            indice = argv.index("--plataforma")
            if indice + 1 < len(argv):
                plataforma = argv[indice + 1].lower()
        return comando_compilar(archivo, plataforma)
    if primero == "traducir":
        if len(argv) < 3:
            sys.stdout.write("Uso: codice traducir <origen> <destino>\n")
            return 1
        from interprete.traduccion import convertir_archivo
        try:
            resultado = convertir_archivo(argv[1], argv[2])
        except Exception as error:
            sys.stdout.write("No se pudo convertir: {}\n".format(error))
            return 1
        sys.stdout.write("Convertido: {}\n".format(resultado["convertido"]))
        sys.stdout.write("Tipo: {}\n".format(resultado["tipo"]))
        sys.stdout.write("Nota: {}\n".format(resultado["nota"]))
        return 0
    if primero == "--analizar":
        if len(argv) < 2:
            sys.stdout.write("Uso: codice --analizar <archivo.codice>\n")
            return 1
        return comando_analizar(argv[1])
    if primero == "instalar":
        if len(argv) < 2:
            sys.stdout.write("Uso: codice instalar <archivo.codice>\n")
            return 1
        return comando_instalar(argv[1])
    if primero == "nueva-libreria":
        if len(argv) < 2:
            sys.stdout.write("Uso: codice nueva-libreria <nombre>\n")
            return 1
        return comando_nueva_libreria(argv[1])
    if primero == "ejemplos":
        return comando_ejemplos()
    if primero == "docs":
        return comando_docs()
    if primero == "publicar":
        if len(argv) < 3:
            sys.stdout.write("Uso: codice publicar <archivo.codice> <nombre>\n")
            return 1
        return comando_publicar(argv[1], argv[2])
    if primero == "paquetes":
        return comando_paquetes()

    archivo = primero
    if not os.path.isfile(archivo):
        sys.stdout.write(colorear(
            "No se encontro el archivo '{}'\n".format(archivo), "rojo", usar_colores))
        return 1
    try:
        with open(archivo, "r", encoding="utf-8") as f:
            lineas = f.read().splitlines()
    except OSError as e:
        sys.stdout.write(colorear(
            "No se pudo leer '{}': {}\n".format(archivo, e), "rojo", usar_colores))
        return 1
    try:
        ejecutar_archivo(archivo, argumentos=argv[1:])
    except ErrorCodice as e:
        registrar_fallo(e, lineas)
        sys.stdout.write(colorear(formatear_error(e, lineas), "rojo", usar_colores) + "\n")
        if depurar:
            ruta_log = guardar_fallos(os.path.join(os.getcwd(), "errores.log"))
            sys.stdout.write("\nRegistro de fallos guardado en {}\n".format(ruta_log))
        return 1
    except FileNotFoundError:
        sys.stdout.write(colorear(
            "No se encontro el archivo '{}'\n".format(archivo), "rojo", usar_colores))
        return 1
    except KeyboardInterrupt:
        sys.stdout.write(colorear("\nEjecucion interrumpida.\n", "amarillo", usar_colores))
        return 130
    return 0


def main():
    try:
        codigo = principal()
    except SystemExit as e:
        codigo = int(e.code) if e.code is not None else 0
    except BrokenPipeError:
        codigo = 0
    sys.exit(codigo)


if __name__ == "__main__":
    main()
