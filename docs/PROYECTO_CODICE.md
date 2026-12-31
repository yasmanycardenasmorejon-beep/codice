# Proyecto Códice — Informe detallado

**Fecha de la copia:** 16 de noviembre de 2026
**Versión:** 1.0.0
**Idioma:** 100 % español (lenguaje, errores, documentación e interfaz)
**Plataforma principal:** Windows 10 (con soporte multiplataforma al ser Python)

---

## 1. Qué es Códice

Códice es un **lenguaje de programación en español**, con su propia terminal
(`codice`), un IDE, un diseñador visual de aplicaciones de escritorio
(estilo Qt Designer / Visual Studio), bibliotecas, ejemplos, manual en PDF y un
instalador para Windows.

El lenguaje se ejecuta sobre un intérprete Python (3.13) y se distribuye como
ejecutables autocontenidos (`.exe`) generados con PyInstaller 6.22.3.

---

## 2. Estructura del proyecto

```
C:\Users\YazLyz\codice_lenguaje\
├── codice.py                  Terminal (CLI + REPL con comandos del sistema)
├── interprete/
│   ├── lexer.py               Analizador léxico
│   ├── parser.py              Analizador sintáctico
│   ├── interprete.py          Intérprete y builtins
│   ├── entorno.py             Ámbitos y variables
│   ├── valores.py             Valores y conversiones
│   ├── nucleo.py              API pública + REPL
│   ├── errores.py             Manejo de errores en español
│   ├── sql.py                 Conexión SQLite (ConexionSQL)
│   ├── pdf.py                 Informes PDF (reportlab)
│   ├── gui.py                 Motor de interfaz Tkinter
│   └── qt.py                  Motor de interfaz Qt6 (PySide6)
├── ide/
│   ├── editor_codice.py       Editor/IDE con resaltado y terminal
│   ├── disenador_codice.py    Codice Designer (diseño visual)
│   └── disenador_lanzador.py  Lanzador para PyInstaller
├── librerias/                 15 bibliotecas .codice
│   ├── matematicas, textos, listas, fechas, archivos, finanzas
│   ├── datos_json, sistema, comandos
│   ├── escritorio, qt6
│   └── base_de_datos, reportes_pdf, calculos, graficas
├── ejemplos/                  12 ejemplos prácticos (cookbook)
├── pruebas/
│   └── pruebas_codice.py      Suite de pruebas (33 casos)
├── assets/                    Iconos (26) y generador de iconos
├── manual/
│   ├── MANUAL.md              Manual fuente
│   ├── MANUAL.pdf             Manual en PDF
│   └── generar_pdf.py         Generador del PDF
├── instalador/
│   ├── instalacion.py         Lógica de instalación
│   ├── instalador_gui.py      Instalador gráfico
│   └── desinstalador_gui.py   Desinstalador
└── build/
    ├── dist/                  Ejecutables generados
    └── entrega/               Carpeta de entrega (todo lo necesario)
```

---

## 3. Componentes

### 3.1 Lenguaje e intérprete
- Léxico con agrupación (los saltos de línea solo separan fuera de `()[]{}`).
- Parser con bloques `si/sino/sino si`, `mientras`, `para cada`, `funcion`,
  `intentar/atrapar/finalmente`, `importar ... como ...`, diccionarios, listas,
  interpolación de texto `{expr}`, comentarios `#`.
- Tipos: entero, decimal, texto, lógico, nulo, lista, diccionario.
- Funciones, ámbito, cierre (`retornar`), recursión.
- Errores en español con línea y columna.

### 3.2 Bibliotecas (15)
| Librería | Contenido |
| --- | --- |
| `matematicas` | operaciones y utilidades numéricas |
| `textos` | manipulación de cadenas |
| `listas` | operaciones con listas |
| `fechas` | fechas y formatos |
| `archivos` | lectura/escritura de archivos |
| `finanzas` | cálculos financieros |
| `datos_json` | JSON |
| `sistema` | información y comandos del sistema |
| `comandos` | comandos de terminal + equivalencias Windows/Linux/macOS |
| `red` | peticiones HTTP (`obtener`, `descargar`, `json`) |
| `compresion` | ZIP (`comprimir_zip`, `descomprimir_zip`, `contenido_zip`) |
| `ia` | agente de IA: `analizar`, `informe`, `preguntar`, `resumir`, `revisar` |
| `escritorio` | interfaz de escritorio Tkinter |
| `qt6` | interfaz Qt6 (PySide6) |
| `base_de_datos` | SQLite |
| `reportes_pdf` | informes PDF (reportlab) |
| `calculos` | cálculos variados |
| `graficas` | gráficas (reportlab) |

### 3.3 Terminal `codice`
- REPL interactivo con **comandos del sistema**:
  `ruta`, `donde`, `cambiar`, `listar`, `buscar`, `ver`, `copiar`, `mover`,
  `crear_carpeta`, `eliminar`, `limpiar`, `reiniciar`, `ayuda`, `salir`.
- CLI: `codice archivo.codice`, `--ejecutar`, `--analizar`, `--version`,
  `--ayuda`, `instalar`, `publicar`, `paquetes`, `nueva-libreria`,
  `ejemplos`, `docs`, `compilar`.
- **Compilación multiplataforma**: `codice compilar archivo --plataforma
  windows|linux|macos` genera un ejecutable autocontenido.
- Operadores lógicos en español: `y`, `tambien`, `o`, `no`, `entonces`,
  `tampoco`, `todo`.

### 3.4 IDE (CodiceIDE.exe)
Editor con resaltado de sintaxis y terminal integrada.

### 3.5 Codice Designer (CodiceDesigner.exe)
Diseñador visual de aplicaciones de escritorio:
- **Tema oscuro** estilo Visual Studio.
- Cuadro de herramientas por categorías (General/Contenedores/Datos, 18 controles).
- Explorador de soluciones.
- Lienzo con arrastre, manijas de tamaño, ventanas movibles/redimensionables.
- **Pestañas de documento**: diseño + una pestaña por objeto al hacer doble clic
  (con el esqueleto `funcion <objeto>_clic() ... fin`).
- Menú contextual (clic derecho): Eliminar, Editar, Ver codigo, Ver codigo completo.
- Editor de tabla (columnas y encabezados) y **módulo de base de datos SQLite**
  (crear/abrir `.db`, crear tablas, columnas, ver SQL, código raíz, vincular a
  un control generando el código de conexión).
- **Motor** Tkinter o Qt6.
- **Compilar .exe** autocontenido.
- Consola integrada que muestra la salida de la aplicación ejecutada.

### 3.5 Registro de fallos y depuracion
- Reporte extenso en consola: tipo, linea/columna, codigo con cursor, mensaje y
  sugerencia.
- `codice --depurar` guarda todos los fallos en `errores.log`.
- Funciones internas: `formatear_error`, `registrar_fallo`, `sugerencia_para`.

### 3.6 Instalador
Instala en `%LOCALAPPDATA%\Codice`, agrega la carpeta al `PATH` y crea accesos
directos. Copia las 17 librerías, los ejemplos, los recursos y el manual.

---

## 4. Ejecutables generados (build/dist)

| Archivo | Descripción |
| --- | --- |
| `codice.exe` | Terminal (consola) |
| `CodiceIDE.exe` | IDE |
| `CodiceDesigner.exe` | Diseñador visual |
| `codice_app.exe` | Intérprete para las apps generadas por el diseñador |
| `InstaladorCodice.exe` | Instalador |
| `DesinstaladorCodice.exe` | Desinstalador |

Todos incluyen las librerías y los recursos (PySide6 y reportlab empaquetados).

---

## 5. Verificación

- Suite de pruebas: `python3 pruebas/pruebas_codice.py`
  → **33 pruebas, 33 pasaron, 0 fallaron**.
- Comprobaciones realizadas: terminal con comandos del sistema, librería
  `comandos`, base de datos SQLite real, ejemplos, IDE y diseñador.

---

## 6. Cómo usarlo

```
codice                          # terminal interactiva
codice hola_mundo.codice        # ejecutar un programa
codice --ejecutar "imprimir(1)" # ejecutar código
codice --analizar archivo       # revisar sintaxis
codice instalar libreria.codice
codice nueva-libreria nombre
codice ejemplos
codice docs
```

---

## 7. Estado y siguiente paso (lo esencial para publicar)

- [ ] Licencia y versionado.
- [ ] Página web con descarga.
- [ ] Instalador firmado + paquetes Linux/macOS.
- [ ] Registro de paquetes y `codice publicar`.
- [ ] Sitio con tutoriales y ejemplos ejecutables.

---

*Copia de seguridad generada automáticamente. No incluye `build/work` ni
`__pycache__`.*
