## [1.2.15] - 2026-12-26

### Conversion Codice <-> Python y archivos binarios
- Nueva libreria `librerias/traduccion.codice` con `convertir_archivo`,
  `convertir_texto`, `lenguaje` y `soportados`.
- Nucleo nuevo `interprete/traduccion.py` usando solo la biblioteca estandar
  de Python: traduce un subconjunto de Codice a Python y viceversa, incluyendo
  funciones, clases, condiciones, bucles, `try`/`except`/`finally` y conversion
  de palabras basicas.
- Los archivos binarios (`.iso`, `.zip`, `.pdf`, imagenes, etc.) se copian sin
  alterar sus bytes; si una conversion de texto falla, tambien se copia y se
  avisa en la clave `nota`.
- Se agregan las funciones nativas `traducir_texto`, `traducir_archivo` y
  `traduccion_lenguaje` al interprete, y el comando `codice traducir
  <origen> <destino>`.
- La ayuda de terminal incluye `ayuda bash` con 82 entradas en espanol
  (62 originales de Bash mas 20 comandos utiles) y la libreria `comandos`
  resuelve equivalentes nativos para Windows, Linux y macOS.
- Se actualizaron `README.md`, `manual/MANUAL.md` y las especificaciones de
  compilacion para incluir el nuevo modulo.

## [1.2.14] - 2026-12-26

### Android y editor de texto
- **Biblioteca Android**: se agregó `librerias/android.codice` para generar proyectos Android Studio nativos (Gradle Kotlin), pantallas simples, permisos y compilar/instalar con Gradle/ADB cuando están disponibles. Un proyecto de prueba se generó y validó con `MainActivity.kt`, `AndroidManifest.xml` y Gradle.
- **Editor de texto puro**: el IDE ahora tiene un editor multilínea con números de línea, resaltado de línea actual, sinergia de scroll, archivos de texto (`.txt`, `.md`, `.json`, `.csv`, etc.) y opciones de Nuevo/Abrir/Guardar/Cerrar. No reemplaza el editor de Códice; se accede con el botón “Editor de texto”.
- **Publicación**: se preparó una carpeta de publicación en el escritorio con el proyecto fuente, documentación, binario y guía para subirla a GitHub.

# Bitácora de cambios (Changelog)

## [1.2.13] - 2026-11-19

### Diseñador: editor de tablas, vínculo de listas y catálogo de funciones
- **Editar objeto tabla**: botón "Editar tabla (columnas, tipos, filas)" en
  propiedades. Diálogo con rejilla de columnas (nombre + tipo TEXT/INTEGER/
  REAL, añadir/quitar) y rejilla de filas de ejemplo (añadir/quitar). Al
  guardar, el diseño y el código generado usan esas columnas, y las filas
  de ejemplo se emiten como tabla_agregar en la app (ambos motores).
- **Listas y desplegables vinculados a la BD**: botón Vincular BD también
  para lista/desplegable. Diálogo: elegir tabla, añadir una o varias
  columnas; genera qt.lista_vincular(objeto, ruta, tabla, [columnas]) en
  el código de inicio. Nueva función runtime **qt.lista_vincular** que
  llena QListWidget o QComboBox con valores distintos (varias columnas se
  unen con " - ").
- **Catálogo de funciones de ejemplo**: 20 snippets listos (cerrar ventana,
  abrir otra ventana, mensaje, preguntar, leer/escribir campo, validar,
  cargar tabla BD, INSERT, DELETE, filtrar LIKE, llenar desplegable,
  recorrer tabla, conectar BD, CREATE TABLE, SELECT, JSON, temporizador,
  salir...). Se abre con **clic derecho** en cualquier editor de código
  (pestañas de doble clic, área de evento, área de inicio) o con el botón
  "Funciones de ejemplo"; muestra descripción + código y lo inserta en el
  cursor (nuevo nativo insertar_codigo).
- lista_texto/lista_indice ahora también funcionan con desplegables
  (QComboBox), no solo listas.
- Verificado sin pantalla: catálogo inserta, editor guarda columnas/tipos/
  filas, generador emite las filas, lista_vincular con 1 y 2 columnas
  (valores distintos y unión). 16/16 + 31/31 + 33/33 + 133/133 en verde.
  Release actualizada en D:/Codice_Pruebas y en la carpeta instalada.

## [1.2.12] - 2026-11-19

### Diseñador: propiedades por objeto, vínculo a BD y pestañas de código
- **Propiedades específicas**: al seleccionar una tabla aparecen Columnas
  (títulos separados por coma, se aplican al diseño y al código) y el
  botón **Vincular BD**; listas y desplegables tienen cuadro de Elementos
  (uno por línea). Se muestran/ocultan según el tipo (control_visible).
- **Vincular BD**: diálogo para elegir base y tabla; copia las columnas
  reales al objeto y añade `qt.tabla_vincular(...)` al código de inicio
  de la ventana. Nueva función runtime **qt.tabla_vincular(tabla, ruta,
  tabla_bd)** que carga columnas y filas desde SQLite.
- **Pestañas de código arregladas**: el editor de doble clic ahora se
  coloca y dimensiona dentro de la pestaña (antes quedaba minúsculo y
  "no aparecía nada"), con botones **Guardar** y **Cerrar pestaña**;
  menú Ver y Editar con Cerrar pestaña. El doble clic usa el origen
  centrado correcto (antes fallaba la detección del objeto).
- **Bug quitar_en**: cerrar pestañas llamaba quitar_en como función
  global cuando es un método de lista → ErrorNombre. Convertidas las 10
  llamadas a la forma lista.quitar_en(i).
- **Generadores**: la tabla Qt6 usa los títulos reales del objeto (antes
  siempre "Columna 1/2"); listas y desplegables generan sus elementos.
- Verificado sin pantalla: columnas, elementos, generadores, pestaña con
  contenido y cierre, vínculo completo (diálogo simulado) y carga runtime
  (2 filas). 16/16 + 31/31 + 33/33 + 133/133 pruebas en verde.
- **Manuales PDF nuevos** (manual/ y D:/Codice_Pruebas/manuales): Guía de
  CodiceDesigner con ejemplos verificados (ventanas, BD, filtros,
  formularios), Curso de programación en Códice para principiantes y
  Manual de CodiceIDE. Los 10 ejemplos de código se ejecutaron antes de
  publicarse.

## [1.2.11] - 2026-11-19

### Compilar sin Python: arreglada la deteccion del portatil
- **Bug de rutas Windows**: `carpeta_de` del disenador solo separaba por
  "/", asi que `carpeta_de(ruta_ejecutable())` devolvia vacio con rutas
  "D:\..." y el Python portatil NUNCA se encontraba desde el exe congelado.
  Ahora normaliza "\\" a "/" antes de separar.
- **Copia instalada obsoleta**: el instalador dejaba el disenador en
  %LOCALAPPDATA%/Codice sin python_portatil ni fuentes; el usuario usaba
  esa copia antigua. instalacion.py ahora incluye codice_app.exe,
  codice.py, plantillas, interprete y python_portatil; el spec del
  instalador los embebe (352 MB). La copia instalada se actualizo in situ.
- La consola del disenador ahora informa donde busca el portatil y si lo
  encontro ("Compilador portatil encontrado: sin Python del sistema").
- Verificado de extremo a extremo desde %LOCALAPPDATA%/Codice: app
  compilada con el portatil instalado y ejecutada sin errores.

## [1.2.10] - 2026-11-19

### Ventanas secundarias ya no se incrustan en la principal
- **Causa raiz del desastre visual del area SQL**: `ventana_secundaria`
  hacia `setParent(padre)` sin el flag Window, convirtiendo la ventana
  en un widget hijo: todos sus controles se dibujaban ENCIMA de la
  ventana principal (menus tapados, textos encimados, paneles ilegibles).
  Esto tambien explica por que el panel de base de datos "no abria
  correctamente" desde versiones anteriores.
- Arreglo: `setParent(padre, Qt.WindowType.Window)` mantiene la ventana
  independiente y ademas se centra sobre la padre. El area SQL ahora
  se muestra explicitamente al abrirse (ventana_mostrar).
- Test nuevo: ventana_secundaria_independiente (isWindow + parent).
  16/16 regresion Qt; release reconstruida y actualizada en D:/Codice_Pruebas.

## [1.2.9] - 2026-11-19

### Compilar SIN Python del sistema + Area de trabajo SQL
- **Python portatil incluido** (`python_portatil/`, Python 3.14 embeddable
  + PyInstaller 6.22.3 + PySide6-Essentials + reportlab + tkinter/Tk 9):
  el disenador lo detecta junto al ejecutable y compila con el, sin
  necesitar Python instalado en la maquina. Verificado de extremo a
  extremo: app compilada usando SOLO el contenido de D:/Codice_Pruebas
  (python_portatil + fuentes del interprete) y ejecutada sin errores.
  Nota: PyInstaller no puede ejecutarse congelado ("can not be ran on
  itself"), por eso se incluye un Python portatil real en vez de un exe.
- La release incluye tambien las fuentes (`interprete/`, `codice.py`)
  para que PyInstaller analice los imports; el instalador (302 MB) lo
  embebe todo. Si no hay portatil, sigue el flujo anterior (Python del
  sistema + oferta de pip install pyinstaller).
- **Area de trabajo SQL** (menu Proyecto > Area de trabajo SQL): ventana
  completa con editor de codigo SQL (SELECT/INSERT/UPDATE/DDL con
  parametros), lista de tablas, crear/eliminar tablas, anadir/quitar
  columnas con tipo, y tabla de datos EDITABLE: editar celdas, anadir y
  quitar filas, Guardar cambios (UPDATE/INSERT/DELETE por rowid).
  Los resultados de SELECT se muestran en la misma tabla.
- Nuevas primitivas Qt: tabla_celda, tabla_establecer_celda,
  tabla_contar_filas/columnas, tabla_quitar_fila, tabla_fila_actual,
  tabla_definir_columnas; builtin ruta_ejecutable(); qt.geometria acepta
  ventanas; evento redimensionar (usado por el layout adaptativo).
- SQL del disenador: la tabla nueva queda autoseleccionada; Vincular
  genera codigo del motor activo; id vacio en filas nuevas se guarda
  como NULL (autoincremental) en vez de fallar con datatype mismatch;
  ejecutar SQL mantiene la tabla seleccionada.
- 15/15 + 31/31 + 33/33 + 133/133 pruebas en verde; area SQL probada
  sin pantalla (crear, editar, guardar, anadir, quitar, DROP).

## [1.2.8] - 2026-11-19

### Diseñador: layout adaptativo, títulos centrados, SQL y compilación
- **Sin espacio muerto**: layout adaptativo real. Al redimensionar la
  ventana del diseñador (nuevo evento `redimensionar` en el motor Qt),
  barra, paleta, lienzo, panel derecho y consola se recolocan y redimensionan
  solos. El lienzo ocupa toda el área central y la ventana de diseño se
  dibuja CENTRADA (origen_x/origen_y); el arrastre usa el mismo origen.
- **Títulos centrados y legibles**: el título de la ventana va centrado en
  la barra azul (con margen para los botones); el nombre de cada objeto se
  dibuja centrado sobre el control, en azul oscuro y tamaño 9 (antes iba
  pegado a la esquina y casi no se distinguía).
- **Compilar arreglado en máquinas sin PyInstaller**: la detección prueba
  py / py -3 / python / python3 y las rutas comunes de instalación; si hay
  Python pero falta PyInstaller, OFRECE instalarlo con pip desde el propio
  diseñador (diálogo de confirmación) y reintenta. Las rutas con espacios
  se entrecomillan correctamente.
- **SQL corregido**: al crear una tabla queda seleccionada automáticamente
  (antes "Añadir columna" decía "Selecciona una tabla" siempre); la tabla
  nueva se crea solo con id y las columnas se añaden con los campos del
  panel. "Vincular" ahora genera código del motor activo (qt.tabla_agregar
  con Qt6; antes generaba esc.tabla_agregar y la app Qt no funcionaba).
- `qt.geometria` ahora acepta ventanas (antes fallaba con VentanaQt).
- Verificado sin pantalla: autoselección de tabla, añadir columna, insertar,
  consultar, Ver SQL, Vincular Qt, layout centrado, compilación completa
  (Saludos.exe generado y ejecutado) y diseñador congelado (exit 0).
- 15/15 + 31/31 + 33/33 + 133/133 pruebas en verde. Release actualizada
  en D:/Codice_Pruebas.

## [1.2.7] - 2026-11-19

### Diseñador: diálogo de inicio, plantillas y diseño visual
- **Al iniciar**: diálogo "¿Cómo quieres empezar?" con Proyecto en blanco
  o una plantilla. Las plantillas van dentro del exe (carpeta plantillas).
- **3 plantillas incluidas**, creadas y probadas de extremo a extremo
  (cargar → generar código → ejecutar la app generada, todo OK):
  - `contabilidad`: formulario Fecha/Concepto/Debe/Haber, tabla de
    movimientos, botones Agregar/Totales/Guardar JSON con eventos reales.
  - `clientes_sql`: registro de clientes con SQLite real (crear tabla,
    insertar con parámetros, refrescar tabla). El código generado ahora
    importa `base_de_datos` automáticamente cuando los eventos usan `bd.`
    (antes el código Qt6 salía sin ese import y la app no arrancaba).
  - `calculadora`: operaciones +, -, *, / con protección de división cero.
- **Diseño del lienzo rehecho**: barra de título azul con texto legible y
  glifos minimizar/maximizar/cerrar; botones redondeados con texto centrado;
  campos y desplegables como los widgets reales (chevron incluido); tablas
  con encabezado azul, títulos de columna reales y filas alternadas.
  Nuevo `lienzo_rectangulo_redondo` en el motor Qt y la librería qt6.
- **Sin espacio muerto**: el lienzo se ajusta al tamaño de la ventana
  activa (ajustar_lienzo) al crear, aplicar o redimensionar; rejilla suave
  dibujada solo sobre el área útil.
- **Eliminar ventana arreglado**: 35 llamadas del diseñador usaban los
  diálogos Qt con 2 argumentos cuando la librería pide 3 (ventana, título,
  texto): eliminar ventana, preguntar, avisos y los diálogos de archivo
  del panel SQL fallaban siempre. Corregidas. Además "Eliminar control"
  sin selección ahora ofrece eliminar la ventana activa, y el botón se
  renombró para no confundirlo con "Eliminar ventana".
- **Panel SQL probado**: abrir panel, crear BD, crear tabla, añadir
  columna, insertar, consultar y Ver SQL funcionan (driver sin pantalla).
- Hooks del diseñador (captura/pestanas/bd/prueba) verificados sin errores.
- 15/15 regresión Qt (2 tests nuevos: rectángulo redondo y plantillas),
  31/31 regresión, 33/33 pruebas, 133/133 auditoría. Release reconstruida
  y actualizada en D:/Codice_Pruebas (incluida la carpeta plantillas).

## [1.2.6] - 2026-11-19

### Compilador del Codice Designer: reescrito y verificado de extremo a extremo
Flujo probado sin pantalla: crear app "Saludos" (etiqueta + campo + botón con
evento) → generar código Qt6 y Tkinter → ejecutar la app generada (OK) →
compilar con el botón Compilar → **ejecutar el exe compilado (OK)**.

Fallos corregidos del compilador original:
- Dependía de `codice_app.exe` embebido (ya no existe en el diseñador) y
  usaba un lanzador que lo invocaba: modelo de exe anidado eliminado. El
  exe compilado ES el intérprete con `app.codice` dentro.
- `contiene()` no existe como builtin: la detección de Python moría con
  ErrorNombre. Ahora prueba py/python/python3 y comprueba el código de
  salida (PyInstaller --version solo imprime el número).
- `--collect-all PySide6` (550+ MB) sustituido por hooks estándar +
  excludes del Qt no usado + hidden-imports de los módulos perezosos.
- Faltaba `--paths` con la raíz del repo: el exe salía sin el intérprete
  (ModuleNotFoundError). Añadido, normalizando barras de Windows.
- `ruta_recurso` no resolvía carpetas (solo isfile): librerias/assets
  fallaban al compilar desde fuente. Ahora acepta archivos y carpetas.
- Anunciaba éxito aunque PyInstaller fallara: ahora comprueba código de
  salida + existencia del exe y muestra el error real en la consola.
- El lanzador guarda cualquier fallo en `error_app.log` junto al exe.
- Separador de --add-data según plataforma (; en Windows, : en POSIX).

Resultado: app Qt6 compilada de **50 MB** (antes 550+ MB), funcional.
`Saludos_ejemplo.exe` (app de demostración creada y compilada con el
diseñador) añadido a D:/Codice_Pruebas.

### Verificación
- 13/13 regresión Qt + 31/31 regresión + 33/33 pruebas + 133/133 auditoría.
- Release reconstruida y actualizada en D:/Codice_Pruebas.
- Drivers de prueba reutilizables en el scratch de Hermes
  (`dis_app/driver_crear_app.py`, `dis_app/driver_compilar.py`).

## [1.2.5] - 2026-11-19

### Codice Designer: visibilidad, árbol y tema claro
- **Colores en español**: `QColor("blanco")` era inválido y Qt lo pintaba
  negro: por eso el área de diseño se veía oscura y los objetos no se
  percibían. Nuevo mapa de colores en `qt.py` (blanco, negro, azul, gris,
  gris_claro, etc., los mismos de la librería escritorio) aplicado a
  línea/rectángulo/óvalo/arco/punto/texto del lienzo y a fondos.
- **Árbol de objetos completo**: `arbol_agregar_id` recibía el padre como
  id numérico y lo pasaba directo a QTreeWidgetItem (TypeError): el
  explorador se quedaba a medias. Ahora el id se resuelve al item real.
- **Ventanas y controles sincronizados**: crear ventana ya no copiaba los
  controles de la ventana anterior a la nueva; añadir un control guarda
  la ventana activa (el control aparece en lienzo y árbol al instante).
- **Tema claro** en todo el diseñador (lienzo, rejilla, barra, paneles,
  consola) y nombres de control en azul oscuro legible sobre blanco.
- **Qt6 es el motor predeterminado** del diseñador (desplegable Motor:
  Qt6 primero); manual actualizado. Tkinter sigue disponible.
- Verificado de extremo a extremo sin pantalla (hook `prueba`): añade
  controles, selecciona, genera código Tk y Qt6 con dos ventanas.
- 13/13 regresión Qt (2 tests nuevos: colores y jerarquía del árbol),
  31/31 regresión, 33/33 pruebas, 133/133 auditoría.
- `CodiceDesigner.exe` reconstruido y actualizado en D:/Codice_Pruebas.

## [1.2.4] - 2026-11-19

### Motor Qt6 y diseñador (verificado con PySide6 real, 11 tests nuevos)
- **Coordenadas del ratón**: los eventos del lienzo (clic, doble clic,
  arrastrar, soltar) entregan la posición real; antes el diseñador siempre
  recibía x=0, y=0 y el arrastre/redimensión no podían funcionar.
- El doble clic en controles pasa el evento con coordenadas a los
  manejadores que aceptan parámetros (compatible con los que no).
- `temporizador` devuelve un identificador y `temporizador_cancelar`
  funciona; el diseñador ya no acumula un timer de 600 ms por cada
  "Ejecutar" (cancela el anterior y reinicia el contador de líneas).
- `arbol_limpiar` purga el registro global de ids (antes fugaba referencias
  a items muertos en cada rebuild del explorador).
- Consola del diseñador: anexa con `consola_append` (O(1) por línea, antes
  leía y reescribía todo el texto, O(n²)); `consola_error` ya no deja el
  formato rojo/negrita permanente.
- Menús Qt cacheados por ventana (antes escaneo lineal por cada opción).
- `tabla_agregar` sin import por celda.
- Imágenes: `qt.imagen` existe (wrapper + `imagen_control` registrado);
  el código generado usa la ruta del control si existe; en `escritorio`
  las funciones de lienzo `texto`/`imagen` se renombran a `texto_tela`/
  `imagen_tela` para no sombrear al control de imagen (manual actualizado).
- `ejecutar_app` congelado busca codice.exe/codice_app.exe junto al
  ejecutable y ya no interpola rutas en un `python -c` (inyección S3).

### Empaquetado (release reconstruida y verificada)
- Nuevo `generar_specs.py`: specs con rutas relativas a SPECPATH, sin
  `collect_all('PySide6')` (hooks estándar + excludes de Qt no usado),
  sin `collect_all('reportlab')`, sin exes anidados, upx desactivado,
  optimize=1, hiddenimports para los imports perezosos del intérprete.
- **CodiceIDE.exe ahora es el IDE real** (editor_codice.py, Tkinter, sin
  PySide6); antes era una copia del diseñador.
- `construir_todo.py` regenera specs, construye desde la raíz con
  --distpath/--workpath, copia codice_app.exe a la entrega y crea
  entrega/manual.
- Tamaños medidos: codice.exe 275.8→50.2 MB, codice_app.exe 275.8→50.2 MB,
  CodiceIDE.exe 549.8→22.7 MB, CodiceDesigner.exe 549.8→50.2 MB,
  InstaladorCodice.exe 1400.2→153.3 MB. Total release ~3.06 GB→~339 MB
  (**9×**). El CLI construido ejecuta ejemplos, librerías y Qt correctamente.
- Nota: el arranque onefile sigue pagando extracción (~1.9 s); onedir con
  runtime compartido queda como siguiente paso.

### Verificación
- 31/31 regresión + 11/11 regresión Qt (nueva, offscreen) + 33/33 pruebas
  + 133/133 auditoría. El diseñador parsea completo (344 sentencias).
- Los exe de GUI (IDE/diseñador/instalador) requieren prueba visual manual;
  su código y empaquetado están verificados estáticamente y por construcción.

## [1.2.3] - 2026-11-19

### Rendimiento
- Lexer: identificadores y números con regex compilada, operadores
  despachados por primer carácter, escapes y longitud cacheados.
  **1.49×** sobre código real (89.6 KB, 20.486 tokens idénticos antes y
  después, verificado token a token).
- Parser: token actual cacheado (sin indexar la lista en cada comprobación)
  y conjuntos de palabras clave como frozensets constantes. **1.42×**.
- REPL: la continuación de bloques se decide contando profundidad de
  tokens (O(n)) en vez de reparsear el buffer hasta 6 veces por línea
  (era cuadrático: 60 líneas → 178 parseos).
- Arranque ligero: tkinter, PySide6, reportlab y urllib.request solo se
  importan en la primera llamada real (`_FuncionPerezosa`). Init del
  intérprete 2.9 → 0.9 ms; CLI `--version` ~248 → ~192 ms (incluye el
  arranque del propio Python). Un "hola mundo" ya no carga GUI ni PDF.

### Verificación
- 31/31 regresión (2 tests nuevos: heurística del REPL y arranque ligero),
  33/33 pruebas, 133/133 auditoría; ejemplos 01/02/10 y REPL interactivo
  (función multilínea + asignación `ruta = 5` ya no se confunde con el
  comando de terminal).
- El runtime de los benchmarks de la ronda 1.2.2 se mantiene (la variación
  observada era ruido de la máquina, confirmado con repeticiones).

### Pendiente
- Fases 4-6 del análisis: GUI/IDE/diseñador (bugs Qt de coordenadas y
  timers, redraw incremental), empaquetado (specs sin collect_all, IDE
  real, onedir), algoritmos de librerías, señales como centinela (R2).

## [1.2.2] - 2026-11-19

### Rendimiento (medido con benchmarks, mismas pruebas pasando)
- Dispatch del AST por diccionario de tipos y eliminación de un import
  inútil por nodo (`interprete/interprete.py`): bucles 4.65×, `para en rango`
  7.34×, fib(22) 6.67×, media geométrica 4.27× en 8 benchmarks.
- Reuso de un único Entorno por bucle cuando el cuerpo no crea closures;
  búsqueda de variables iterativa y `__slots__` en Entorno.
- Caché de firmas de funciones nativas (antes `inspect.signature` por
  llamada con argumentos nombrados).
- Camino rápido para operadores con enteros; `en` sobre listas usa la
  búsqueda nativa de Python.

### Corregido (29 tests de regresión nuevos en `pruebas/regresion_codice.py`)
- `numero("1,5")` ya devuelve 1.5 (coma decimal española); `"1,234"` sigue
  siendo 1234 (miles).
- `romper`/`continuar` dentro de una función ya no afectan al bucle del
  llamador: dan error claro.
- Herencia: los atributos de la subclase tienen prioridad sobre la base.
- Los atributos de clase mutables (listas/diccionarios) se copian por
  instancia.
- Módulos: vista viva del estado (las funciones y los atributos comparten
  entorno), aislamiento de las variables del importador, asignaciones de
  nivel superior definen en el módulo, imports circulares sin crash.
- Transacciones SQL: `comenzar`/`confirmar`/`deshacer` funcionan (no se
  commitea cada sentencia dentro de una transacción); `columnas` admite
  nombres de tabla con espacios (identificador citado).
- `para i en rango(5, 0)` cuenta hacia atrás, igual que `rango(5, 0)`.
- Interpolaciones vacías o inválidas (`"{}"`, `"{x +}"`) ya no matan el
  intérprete (faltaba importar ErrorCodice en el parser).
- Números inválidos (`5e`, superíndices) dan error del lenguaje; la
  continuación de línea `\` con CRLF ya no desfasa la numeración.
- Comparaciones encadenadas (`3 < 2 < 1`) dan error de sintaxis explicativo.
- El REPL ya no confunde `ruta = 5` con el comando `ruta`; `fin` sobrante
  en la misma línea se rechaza; recursión profunda útil (~300+ llamadas)
  con mensaje amable al superarla.
- Rebanadas con índices decimales dan error claro en vez de traceback.
- CLI: 29 saltos de línea literales `\n` corregidos; `registro.json`
  corrupto ya no revienta `codice paquetes`.
- Librerías: `archivos.cambiar_carpeta`/`ir_a` y `sistema.variables_entorno`
  ya no entran en recursión infinita; `fechas.ultimo_dia_del_mes` funciona
  en diciembre; `reportes_pdf.reporte_tabla` genera el PDF;
  `calculos.covarianza` con n=1 devuelve 0.

### Seguridad
- Eliminada la desactivación silenciosa de TLS en `red_obtener` e
  `ia_preguntar` (ya no se reintenta sin verificar certificados).

### Notas
- Suites: 33/33 pruebas, 133/133 auditoría, 29/29 regresión.
- Copia de seguridad de los archivos originales en el scratch de Hermes
  (`backup_codice/`). Pendiente: fases 3-6 del análisis (frontend Pratt,
  GUI/IDE, empaquetado, algoritmos de librerías).

## [1.2.1] - 2026-11-18

### Añadido
- CodiceIDE: numeración de líneas en el editor (`area_texto` con `_linea_numero`)
  y consola editable (`zona_txt`) con errores de ejecución (`consola_error`,
  color rojo `#f85149`, negrita).
- `CodiceIDE.exe`, `CodiceDesigner.exe`, `InstaladorCodice.exe` recompilados y
  reinstalados (`INSTALDO: True`).

### Corregido
- `codice_app.exe` empaquetado por `CodiceIDE.spec` y `InstaladorCodice.spec`
  (falta en `construir_todo.py` anterior).
- Enlace de consola en `ide/disenador_codice.py` persiste con
  `ruta_consola_global` (no se perde al ejecutar el proyecto).
- **Instalador**: el GUI llamaba `instalacion.version_instalacion()` y la función
  se llamaba `version_instalada()`; por eso saltaba “Unhandled exception in
  script” al abrir el instalador. Renombrada y con alias de compatibilidad.
- `construir_todo.py` también construye `DesinstaladorCodice.spec` (lo necesitaba
  `InstaladorCodice.spec`) y lo copia a la entrega.

## [1.2.0] - 2026-11-17

### Añadido
- Librería `ia`: agente de IA local (`analizar`, `informe`) y en la nube
  (`preguntar`, `resumir`, `revisar`) con `CODICE_IA_API_KEY`.
- Auditoría del lenguaje: `pruebas/auditoria_codice.py` (133 pruebas).

### Corregido
- Expresiones que empiezan por `verdadero`, `falso`, `nulo`, `no` o `todo`.
- `rango(5, 0)` cuenta hacia atrás.
- `romper`/`continuar`/`retornar` fuera de contexto muestran un mensaje claro.
- `importar` indica "No se encontro el modulo".

## [1.1.0] - 2026-11-16

### Añadido
- Operadores lógicos en español: `tambien`, `tampoco`, `entonces` y `todo`.
- Compilación multiplataforma: `codice compilar archivo --plataforma
  windows|linux|macos`.
- Librerías `red` (HTTP) y `compresion` (ZIP).
- `comandos`: `nombre_plataforma`, `ejecutar_orden` y `equivalencias`
  (Windows/Linux/macOS).
- CLI: `publicar`, `paquetes`, `compilar`, `docs`, `ejemplos`.
- `COMANDOS.md`, `GUIA_PUBLICAR.pdf` y `COMANDOS_COMPILAR.pdf`.
- Página web con secciones de videos y descargas.

## [1.0.0] - 2026-11-16

### Añadido
- Lenguaje Códice 1.0: bloques, funciones, listas, diccionarios, módulos,
  manejo de errores en español.
- Terminal `codice` con REPL y **comandos del sistema** (`ruta`, `cambiar`,
  `listar`, `buscar`, `ver`, `copiar`, `mover`, `crear_carpeta`, `eliminar`,
  `limpiar`, `reiniciar`, `ayuda`, `salir`).
- CLI: `--ejecutar`, `--analizar`, `--version`, `--ayuda`, `instalar`,
  `nueva-libreria`, `ejemplos`, `docs`, `publicar`, `paquetes`.
- 15 bibliotecas: matematicas, textos, listas, fechas, archivos, finanzas,
  datos_json, sistema, comandos, escritorio, qt6, base_de_datos, reportes_pdf,
  calculos, graficas.
- IDE (CodiceIDE.exe) con resaltado y terminal.
- Codice Designer: tema oscuro, cuadro de herramientas, explorador, pestañas de
  documento por objeto, menú contextual, ventanas movibles, editor de tabla,
  módulo de base de datos SQLite, motor Qt6 y compilación a `.exe`.
- Instalador y desinstalador para Windows.
- Manual en PDF y 12 ejemplos prácticos.
- Suite de pruebas (33 casos).

### Corregido
- Correcciones de análisis, errores de nombre en sentencias y de interfaz.

### Notas
- Licencia MIT incluida.
