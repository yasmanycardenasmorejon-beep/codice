# -*- coding: utf-8 -*-
"""API publica del lenguaje Codice: ejecutar codigo, ejecutar archivos y REPL."""

import os
import shutil
import sys

from interprete.entorno import Entorno
from interprete.errores import (ErrorCodice, ErrorEjecucion, SenalContinuar, SenalRetorno,
                      SenalRomper, formatear_error)
from interprete.interprete import Interprete, texto, representar
from interprete.parser import parsear

VERSION = "1.2.15"
NOMBRE = "Codice"

# Cada llamada de Codice consume varios frames de Python; con el limite por
# defecto (1000) la recursion util del lenguaje era de ~120 llamadas.
if sys.getrecursionlimit() < 10000:
    sys.setrecursionlimit(10000)


def ejecutar_codigo(codigo, argumentos=None, ruta_script=None, salida=None, entrada=None):
    """Ejecuta codigo fuente y devuelve el valor de la ultima expresion."""
    sentencias = parsear(codigo)
    interprete = Interprete(salida=salida, entrada=entrada, ruta_script=ruta_script)
    if argumentos is not None:
        interprete.argumentos = list(argumentos)
    interprete.entorno_global.definir("argumentos", list(interprete.argumentos))
    ultimo = None
    try:
        for sentencia in sentencias:
            ultimo = interprete.ejecutar(sentencia, interprete.entorno_global)
    except SenalRomper:
        raise ErrorEjecucion("'romper' solo puede usarse dentro de un bucle")
    except SenalContinuar:
        raise ErrorEjecucion("'continuar' solo puede usarse dentro de un bucle")
    except SenalRetorno as senal:
        ultimo = senal.valor
    except RecursionError:
        raise ErrorEjecucion(
            "Demasiada recursion: el programa se llamo a si mismo demasiadas veces")
    return ultimo


def ejecutar_archivo(ruta, argumentos=None, salida=None, entrada=None):
    ruta = os.path.abspath(ruta)
    if not os.path.isfile(ruta):
        raise FileNotFoundError(ruta)
    with open(ruta, "r", encoding="utf-8") as f:
        codigo = f.read()
    return ejecutar_codigo(codigo, argumentos=argumentos, ruta_script=ruta,
                           salida=salida, entrada=entrada)


# ------------------------------------------------------------------
# Colores para la terminal
# ------------------------------------------------------------------

def configurar_consola():
    """Asegura que la terminal de Windows muestre los acentos (UTF-8)."""
    if os.name == "nt":
        try:
            import ctypes
            kernel = ctypes.windll.kernel32
            kernel.SetConsoleOutputCP(65001)
            kernel.SetConsoleCP(65001)
        except Exception:
            pass
    for flujo in (sys.stdout, sys.stdin):
        try:
            flujo.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def habilitar_colores():
    if os.name == "nt":
        try:
            import ctypes
            kernel = ctypes.windll.kernel32
            handle = kernel.GetStdHandle(-11)
            modo = ctypes.c_uint32()
            if kernel.GetConsoleMode(handle, ctypes.byref(modo)):
                kernel.SetConsoleMode(handle, modo.value | 0x0004)
        except Exception:
            pass
    try:
        return sys.stdout.isatty()
    except Exception:
        return False


def colorear(texto_, color, usar_colores=True):
    if not usar_colores:
        return texto_
    codigos = {
        "rojo": "\x1b[31m", "verde": "\x1b[32m", "amarillo": "\x1b[33m",
        "azul": "\x1b[34m", "magenta": "\x1b[35m", "cian": "\x1b[36m",
        "gris": "\x1b[90m", "blanco": "\x1b[97m", "negrita": "\x1b[1m",
    }
    return codigos.get(color, "") + texto_ + "\x1b[0m"


# ------------------------------------------------------------------
# Terminal interactiva (REPL)
# ------------------------------------------------------------------

BANNER = r"""
   ____        _ _        _
  / ___|___   | (_) ___  | |_
 | |   / _ \  | | |/ _ \ | __|
 | |__| (_) | | | |  __/ | |_
  \____\___/  |_|_|\___|  \__|

  Lenguaje de programacion en espanol
  Version {version}  -  escribe 'ayuda' o 'salir'
""".format(version=VERSION)


def _esta_incompleto(buffer):
    """True si el buffer parece un bloque que aun necesita 'fin'.

    Se decide con un conteo de profundidad sobre los tokens (O(n)), sin
    reparsear el buffer completo varias veces por linea tecleada.
    """
    from interprete.lexer import Lexer, ErrorLexico
    try:
        tokens = Lexer(buffer).tokenizar()
    except ErrorCodice:
        # Cadena o interpolacion sin cerrar: pedir mas lineas.
        return True
    _abren = frozenset(("funcion", "si", "mientras", "para", "clase", "intentar"))
    profundidad = 0
    agrupacion = 0
    for t in tokens:
        if t.tipo == "PALABRA_CLAVE":
            if t.valor in _abren:
                profundidad += 1
            elif t.valor == "fin":
                profundidad -= 1
        elif t.tipo == "OPERADOR":
            if t.valor in ("(", "[", "{"):
                agrupacion += 1
            elif t.valor in (")", "]", "}"):
                agrupacion -= 1
    return profundidad > 0 or agrupacion > 0


COMANDOS_TERMINAL = (
    "ruta", "donde", "cambiar", "listar", "buscar", "ver", "copiar", "mover",
    "crear_carpeta", "eliminar", "limpiar", "reiniciar", "ayuda", "help",
)

AYUDA_BASH = """  Comandos de shell en espanol (original Bash):
  La ayuda es multiplataforma; los equivalentes nativos se resuelven con plataforma().

    alias                    (alias           ) - Crea o muestra alias
    fondo                    (bg              ) - Envuelve un trabajo al fondo
    enlazar_tecla            (bind            ) - Configura atajos de teclado
    romper                   (break           ) - Sale de un bucle
    interno                  (builtin         ) - Ejecuta un comando interno
    llamante                 (caller          ) - Muestra el llamador de una funcion
    cambiar                  (cd              ) - Cambia de directorio
    comando                  (command         ) - Ejecuta un comando sin funciones alias
    completar                (compgen         ) - Genera completaciones
    completar_comando        (complete        ) - Configura una completacion
    opciones_completar       (compopt         ) - Cambia opciones de completacion
    seguir                   (continue        ) - Continua un bucle
    coproceso                (coproc          ) - Inicia un coproceso
    declarar                 (declare         ) - Declara o muestra variables
    directorios              (dirs            ) - Muestra la pila de directorios
    desatender               (disown          ) - Desata un trabajo
    escribir                 (echo            ) - Escribe texto
    habilitar                (enable          ) - Habilita comandos internos
    evaluar                  (eval            ) - Evalua una cadena de comando
    ejecutar_en              (exec            ) - Reemplaza el proceso por un comando
    salir                    (exit            ) - Cierra la sesion
    exportar                 (export          ) - Exporta una variable de entorno
    falso                    (false           ) - Devuelve falso
    repetir                  (fc              ) - Repite o edita un comando anterior
    primer_plano             (fg              ) - Trae un trabajo al primer plano
    opciones                 (getopts         ) - Lee opciones de un script
    huella                   (hash            ) - Muestra o limpia la cache de rutas
    historial                (history         ) - Muestra el historial
    tareas                   (jobs            ) - Muestra los trabajos
    matar                    (kill            ) - Envia una senal a un proceso
    calcular                 (let             ) - Evalua una expresion aritmetica
    local                    (local           ) - Declara una variable local
    cerrar_sesion            (logout          ) - Cierra la sesion
    leer_arreglo             (mapfile         ) - Lee lineas en un arreglo
    salir_carpeta            (popd            ) - Sale de la pila de directorios
    imprimir_formateado      (printf          ) - Imprime con formato
    entrar_carpeta           (pushd           ) - Entra y guarda la pila de directorios
    ruta                     (pwd             ) - Muestra el directorio actual
    leer_entrada             (read            ) - Lee una linea de entrada
    leer_lista               (readarray       ) - Lee lineas en un arreglo
    solo_lectura             (readonly        ) - Marca una variable como solo lectura
    retornar                 (return          ) - Retorna de una funcion
    seleccionar              (select          ) - Muestra un menu
    configurar               (set             ) - Configura opciones y variables
    desplazar                (shift           ) - Desplaza los argumentos
    opciones_shell           (shopt           ) - Muestra opciones del shell
    ejecutar_script          (source          ) - Ejecuta un script en el shell actual
    pausar                   (suspend         ) - Pausa el shell
    probar                   (test            ) - Evalua una condicion
    medir                    (time            ) - Mide el tiempo de un comando
    medir_tiempos            (times           ) - Muestra los tiempos del shell
    senal                    (trap            ) - Captura senales
    verdadero                (true            ) - Devuelve verdadero
    tipo_comando             (type            ) - Muestra como se resuelve un comando
    declarar_variable        (typeset         ) - Declara o muestra variables
    limite                   (ulimit          ) - Muestra o cambia limites
    mascara                  (umask           ) - Muestra o cambia la mascara
    quitar_alias             (unalias         ) - Quita un alias
    quitar_variable          (unset           ) - Quita una variable
    esperar_proceso          (wait            ) - Espera a procesos
    ayuda                    (help            ) - Muestra ayuda
    variables                (variables       ) - Muestra variables y su significado
    dormir                   (sleep           ) - Pausa la ejecucion
    tocar                    (touch           ) - Crea o actualiza un archivo vacio
    principio                (head            ) - Muestra las primeras lineas
    final                    (tail            ) - Muestra las ultimas lineas
    contar                   (wc              ) - Cuenta lineas, palabras y caracteres
    ordenar                  (sort            ) - Ordena lineas
    unico                    (uniq            ) - Elimina lineas repetidas
    buscar_texto             (grep            ) - Busca texto en archivos
    buscar_archivo           (find            ) - Busca archivos y carpetas
    ubicar                   (which           ) - Ubicar un ejecutable
    entorno                  (env             ) - Muestra variables de entorno
    nombre_sistema           (uname           ) - Muestra informacion del sistema
    espacio                  (df              ) - Muestra el espacio de discos
    tamanio_carpeta          (du              ) - Muestra el tamano de carpetas
    enviar_ping              (ping            ) - Envia paquetes ICMP
    descargar_url            (curl            ) - Descarga o transfiere datos
    descargar_archivo        (wget            ) - Descarga archivos
    cambiar_permisos         (chmod           ) - Cambia permisos
    enlazar                  (ln              ) - Crea enlaces
    eliminar_carpeta         (rmdir           ) - Elimina una carpeta vacia

  Sintaxis y palabras reservadas (no son comandos ejecutables):
    !, [[ ]], (( )), [ ], case, for, function, if, job_spec, select, until,
    while, { }, ., :

  Temas: help, variables
"""


TERMINAL_AYUDA = """  Comandos de la terminal de Codice:
    ruta                     Muestra el directorio actual
    cambiar <dir>            Cambia de directorio (torre)
    listar [dir]             Lista archivos y carpetas
    buscar <nombre> [dir]    Busca archivos por nombre
    ver <archivo>            Muestra el contenido de un archivo
    copiar <origen> <dest>   Copia un archivo
    mover <origen> <dest>    Mueve un archivo
    crear_carpeta <ruta>     Crea una carpeta
    eliminar <ruta>          Elimina un archivo
    limpiar                  Limpia la pantalla
    reiniciar                Limpia la memoria del REPL
    ayuda                    Esta ayuda
    ayuda bash               82 comandos de shell en espanol (Bash)
    salir                    Cierra la terminal

  Tambien puedes ejecutar codigo directamente:
    imprimir("Hola mundo")
    variable x = 10
    si x > 5 ... fin
""" + "\n\n" + AYUDA_BASH


def _argumentos_terminal(linea):
    """Separa una linea de terminal respetando comillas dobles."""
    argumentos = []
    actual = ""
    entre_comillas = False
    for caracter in linea.strip():
        if caracter == '"':
            entre_comillas = not entre_comillas
            continue
        if caracter.isspace() and not entre_comillas:
            if actual:
                argumentos.append(actual)
                actual = ""
            continue
        actual += caracter
    if actual:
        argumentos.append(actual)
    return argumentos


def ejecutar_comando_terminal(linea, interp, escribir, usar_colores):
    """Ejecuta un comando de terminal del sistema. Devuelve True si se reconocio."""
    partes = _argumentos_terminal(linea)
    if not partes:
        return False
    comando = partes[0].lower()
    if comando not in COMANDOS_TERMINAL:
        return False
    # Si parece codigo (asignacion, llamada, indice...), dejar que el parser
    # lo trate: 'ruta = 5' es una asignacion, no el comando 'ruta'.
    resto = linea.strip()[len(partes[0]):].lstrip()
    if resto[:1] in ("=", "(", "[", ".", "+", "-", "*", "/"):
        return False
    argumentos = partes[1:]

    if comando in ("ayuda", "help"):
        tema = argumentos[0].lower() if argumentos else ""
        if tema == "bash":
            escribir(colorear(AYUDA_BASH, "gris", usar_colores))
        else:
            escribir(colorear(TERMINAL_AYUDA, "gris", usar_colores))
        return True
    if comando == "limpiar":
        try:
            os.system("cls" if os.name == "nt" else "clear")
        except Exception:
            escribir("\n" * 40)
        return True
    if comando == "reiniciar":
        interp.entorno_global = Entorno()
        interp._instalar_builtins()
        interp._entorno_builtins = Entorno()
        interp._entorno_builtins.valores = dict(interp.entorno_global.valores)
        interp.cache_modulos = {}
        escribir(colorear("  Memoria limpiada.\n", "gris", usar_colores))
        return True
    if comando in ("ruta", "donde"):
        escribir(os.getcwd() + "\n")
        return True
    if comando == "cambiar":
        if not argumentos:
            escribir(colorear("Uso: cambiar <directorio>\n", "amarillo", usar_colores))
            return True
        try:
            os.chdir(argumentos[0])
            escribir(os.getcwd() + "\n")
        except OSError as e:
            escribir(colorear("No se pudo cambiar: {}\n".format(e), "rojo", usar_colores))
        return True
    if comando == "listar":
        directorio = argumentos[0] if argumentos else "."
        try:
            elementos = sorted(os.listdir(directorio))
        except OSError as e:
            escribir(colorear("No se pudo listar: {}\n".format(e), "rojo", usar_colores))
            return True
        for elemento in elementos:
            completo = os.path.join(directorio, elemento)
            marca = "/" if os.path.isdir(completo) else ""
            escribir("  {}{}\n".format(elemento, marca))
        return True
    if comando == "buscar":
        if not argumentos:
            escribir(colorear("Uso: buscar <nombre> [directorio]\n", "amarillo", usar_colores))
            return True
        nombre = argumentos[0].lower()
        raiz = argumentos[1] if len(argumentos) > 1 else "."
        encontrados = 0
        try:
            for actual, _carpetas, archivos in os.walk(raiz):
                for archivo in archivos:
                    if nombre in archivo.lower():
                        escribir("  " + os.path.join(actual, archivo) + "\n")
                        encontrados += 1
                        if encontrados >= 100:
                            escribir("  ... (mas de 100 resultados)\n")
                            return True
        except OSError as e:
            escribir(colorear("No se pudo buscar: {}\n".format(e), "rojo", usar_colores))
            return True
        if encontrados == 0:
            escribir(colorear("  Sin resultados.\n", "gris", usar_colores))
        return True
    if comando == "ver":
        if not argumentos:
            escribir(colorear("Uso: ver <archivo>\n", "amarillo", usar_colores))
            return True
        try:
            with open(argumentos[0], "r", encoding="utf-8") as archivo:
                contenido = archivo.read()
        except OSError as e:
            escribir(colorear("No se pudo leer: {}\n".format(e), "rojo", usar_colores))
            return True
        lineas = contenido.splitlines()
        for linea in lineas[:200]:
            escribir("  " + linea + "\n")
        if len(lineas) > 200:
            escribir("  ... ({} lineas en total)\n".format(len(lineas)))
        return True
    if comando in ("copiar", "mover"):
        if len(argumentos) < 2:
            escribir(colorear("Uso: {} <origen> <destino>\n".format(comando),
                             "amarillo", usar_colores))
            return True
        try:
            si = shutil.copy2 if comando == "copiar" else shutil.move
            si(argumentos[0], argumentos[1])
            escribir("  {} ok.\n".format(comando.capitalize()))
        except OSError as e:
            escribir(colorear("No se pudo {}: {}\n".format(comando, e),
                             "rojo", usar_colores))
        return True
    if comando == "crear_carpeta":
        if not argumentos:
            escribir(colorear("Uso: crear_carpeta <ruta>\n", "amarillo", usar_colores))
            return True
        try:
            os.makedirs(argumentos[0], exist_ok=True)
            escribir("  Carpeta creada.\n")
        except OSError as e:
            escribir(colorear("No se pudo crear: {}\n".format(e), "rojo", usar_colores))
        return True
    if comando == "eliminar":
        if not argumentos:
            escribir(colorear("Uso: eliminar <ruta>\n", "amarillo", usar_colores))
            return True
        try:
            os.remove(argumentos[0])
            escribir("  Eliminado.\n")
        except OSError as e:
            escribir(colorear("No se pudo eliminar: {}\n".format(e), "rojo", usar_colores))
        return True
    return False


def ejecutar_repl(salida=None, entrada=None):
    configurar_consola()
    usar_colores = habilitar_colores()
    interp = Interprete(salida=salida, entrada=entrada)
    buffer = ""
    if salida is None:
        sys.stdout.write(colorear(BANNER, "cian", usar_colores) + "\n")

    def escribir(t):
        if salida is not None:
            salida(t)
        else:
            sys.stdout.write(t)
            sys.stdout.flush()

    def mostrar_error(error):
        escribir(colorear(error.texto(), "rojo", usar_colores) + "\n")

    while True:
        try:
            prompt = colorear("... ", "gris", usar_colores) if buffer else \
                colorear("codice> ", "cian", usar_colores)
            if entrada is not None:
                linea = entrada(prompt)
            else:
                if prompt:
                    sys.stdout.write(prompt)
                    sys.stdout.flush()
                linea = sys.stdin.readline()
                if linea == "":
                    escribir("\n")
                    break
                linea = linea.rstrip("\n").rstrip("\r")
        except (KeyboardInterrupt, EOFError):
            escribir("\n")
            break

        if not buffer and linea.strip() in ("salir", "salir()", "exit", "quit"):
            break
        if buffer == "" and ejecutar_comando_terminal(linea, interp, escribir, usar_colores):
            continue

        buffer = (buffer + "\n" + linea) if buffer else linea
        try:
            sentencias = parsear(buffer)
        except ErrorCodice as e:
            if _esta_incompleto(buffer):
                continue
            escribir(colorear(formatear_error(e, buffer.splitlines()),
                              "rojo", usar_colores) + "\n")
            buffer = ""
            continue
        lineas = buffer.splitlines()
        buffer = ""
        try:
            ultimo = None
            for sentencia in sentencias:
                ultimo = interp.ejecutar(sentencia, interp.entorno_global)
            if ultimo is not None:
                escribir(colorear("=> ", "verde", usar_colores) +
                         representar(ultimo) + "\n")
        except ErrorCodice as e:
            escribir(colorear(formatear_error(e, lineas),
                              "rojo", usar_colores) + "\n")
        except SystemExit:
            break
        except KeyboardInterrupt:
            escribir(colorear("\n  Interrumpido.\n", "amarillo", usar_colores))
    escribir(colorear("  Hasta luego.\n", "cian", usar_colores))
