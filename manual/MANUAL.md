# Manual de Códice

**Códice** es un lenguaje de programación escrito completamente en español:
las palabras clave, los operadores, las funciones integradas, los mensajes
de error y la documentación están en español.

Su extensión de archivo es `.codice` y su terminal se llama `codice`.

---

## 1. Instalación

Ejecuta `InstaladorCodice.exe` y sigue los pasos. La instalación:

- Copia `codice.exe`, `CodiceIDE.exe` y el desinstalador.
- Copia las bibliotecas (`librerias`), los ejemplos y el manual.
- Agrega Códice al `PATH` de tu usuario.
- Crea un acceso directo **Codice** en el escritorio (el editor) y un
  `Terminal de Codice.bat`.

Para usar la terminal en cualquier ventana de comandos, escribe:

```
codice
```

Para ejecutar un programa:

```
codice mi_programa.codice
```

Para abrir el editor con terminal integrada, usa el acceso directo **Codice**.

---

## 2. Primer programa

Crea un archivo `hola.codice`:

```
# Mi primer programa en Códice
variable nombre = "Mundo"
imprimir("Hola, " + nombre)
imprimir("2 + 2 =", 2 + 2)
```

Ejecútalo:

```
codice hola.codice
```

Salida:

```
Hola, Mundo
2 + 2 = 4
```

---

## 3. Variables y tipos

```
variable entero = 10          # numero entero
variable decimal = 3.14       # numero decimal
variable texto = "hola"       # texto
variable logico = verdadero   # verdadero o falso
variable lista = [1, 2, 3]    # lista
variable datos = {"a": 1}     # diccionario
variable vacio = nulo         # valor nulo
```

Los tipos se pueden consultar con `tipo(valor)`, que devuelve `numero`,
`texto`, `logico`, `lista`, `diccionario`, `nulo`, `funcion`, `clase`
o `instancia`.

Conversiones:

```
texto(123)      # "123"
numero("42")    # 42
entero(3.9)     # 3
decimal(5)      # 5.0
logico(0)       # falso
```

---

## 4. Operadores

Aritméticos:

| Operador | Significado          | Ejemplo     |
|----------|----------------------|-------------|
| `+`      | suma / concatenar    | `2 + 3`     |
| `-`      | resta                | `10 - 4`    |
| `*`      | multiplicación      | `3 * 5`     |
| `/`      | división decimal     | `7 / 2`     |
| `div`    | división entera      | `7 div 2`   |
| `mod`    | residuo              | `7 mod 2`   |
| `^`      | potencia             | `2 ^ 10`    |

Lógicos y de comparación:

| Operador        | Significado              |
|-----------------|--------------------------|
| `y`             | conjunción               |
| `o`             | disyunción               |
| `no`            | negación                 |
| `==` `!=`       | igual / diferente        |
| `<` `<=` `>` `>=` | comparaciones          |
| `en`            | pertenencia o subcadena  |

Ejemplos:

```
si edad >= 18 y tiene_ine
    imprimir("Puede votar")
fin

si "ana" en ["ana", "luis"]
    imprimir("Está en la lista")
fin
```

---

## 5. Condicionales

```
si condicion
    # bloque
sino si otra_condicion
    # bloque
sino
    # bloque
fin
```

## 6. Ciclos

```
mientras condicion
    # bloque
fin

para i en rango(1, 11)       # del 1 al 10
    imprimir(i)
fin

para i en rango(0, 10, 2)    # de dos en dos
    imprimir(i)
fin

para cada elemento en lista
    imprimir(elemento)
fin
```

Dentro de un ciclo: `romper` termina el ciclo y `continuar` pasa a la
siguiente vuelta.

---

## 7. Funciones

```
funcion nombre(parametro, otro = 10)
    retornar parametro + otro
fin

imprimir(nombre(5))          # 15
imprimir(nombre(5, otro = 1)) # 6
```

Las funciones pueden ser anónimas:

```
variable doble = funcion(x)
    retornar x * 2
fin
```

---

## 8. Clases

```
clase Persona
    variable contador = 0

    funcion inicializar(nombre, edad)
        esto.nombre = nombre
        esto.edad = edad
    fin

    funcion presentarse()
        retornar "Soy " + esto.nombre
    fin
fin

variable p = crear Persona("Ana", 30)
imprimir(p.presentarse())
```

Herencia:

```
clase Empleado hereda Persona
    funcion inicializar(nombre, edad, puesto)
        esto.nombre = nombre
        esto.edad = edad
        esto.puesto = puesto
    fin
fin
```

---

## 9. Manejo de errores

```
intentar
    variable resultado = 10 / 0
atrapar error
    imprimir("Ocurrio un problema:", error["mensaje"])
finalmente
    imprimir("Esto siempre se ejecuta")
fin
```

También puedes lanzar tus propios errores:

```
lanzar("Datos incompletos")
```

---

## 10. Cadenas e interpolación

```
variable total = 1500
imprimir("El total es {total} pesos")
imprimir("Con IVA: {total * 1.16}")
```

Métodos de texto:

```
"Hola".mayusculas()        # HOLA
"Hola".minusculas()        # hola
"  hola  ".quitar_espacios()
"a,b,c".separar(",")       # ["a", "b", "c"]
"hola".reemplazar("o", "0")
"hola".longitud()
```

---

## 11. Listas y diccionarios

```
variable numeros = [3, 1, 2]
numeros.agregar(4)
numeros.ordenar()
imprimir(numeros)          # [1, 2, 3, 4]
imprimir(numeros.longitud())
imprimir(numeros[0])
imprimir(numeros.rebanar(1, 3))

funcion doble(x)
    retornar x * 2
fin
imprimir(numeros.mapear(doble))
imprimir(numeros.filtrar(funcion(x) retornar x mod 2 == 0 fin))
imprimir(numeros.reducir(funcion(a, b) retornar a + b fin))
```

Diccionarios:

```
variable persona = {"nombre": "Ana", "edad": 30}
imprimir(persona["nombre"])
imprimir(persona.claves())
imprimir(persona.valores())
persona["ciudad"] = "CDMX"
```

---

## 12. Funciones integradas

Entrada y salida:

```
imprimir(...)          # escribe con salto de línea
escribir(...)          # escribe sin salto
leer("Mensaje: ")      # pide datos
```

Números y texto:

```
absoluto(x)  redondear(x, decimales)  maximo(...)  minimo(...)
raiz(x)  potencia(a, b)  exponencial(x)  logaritmo(x, base)
texto(x)  numero(x)  entero(x)  decimal(x)  logico(x)  tipo(x)
```

Colecciones:

```
lista(...)  diccionario()  longitud(x)  rango(a, b, paso)
```

Tiempo:

```
ahora()  hoy()  reloj()  tiempo()
crear_fecha(2026, 11, 16)
sumar_dias(fecha, 10)  diferencia_dias(fecha1, fecha2)
```

Archivos:

```
leer_archivo(ruta)  escribir_archivo(ruta, contenido)
anexar_archivo(ruta, contenido)  existe_archivo(ruta)
es_carpeta(ruta)  crear_carpeta(ruta)  eliminar_archivo(ruta)
copiar_archivo(a, b)  mover_archivo(a, b)  listar_carpeta(ruta)
ruta_actual()  ruta_completa(ruta)
```

JSON:

```
json_codificar(valor)  json_decodificar(texto)
```

Sistema:

```
plataforma()  argumentos  variables_entorno()
obtener_variable_entorno("PATH")  ejecutar("comando")
```

---

## 13. Bibliotecas (módulos)

Las bibliotecas viven en la carpeta `librerias` y se importan así:

```
importar "matematicas" como mates
imprimir(mates.factorial(5))
```

| Biblioteca    | Archivo           | Contenido |
|---------------|-------------------|-----------|
| `matematicas` | `matematicas.codice` | factorial, primos, mcd, mcm, fibonacci, promedio, varianza, combinatorio, trigonometría |
| `textos`      | `textos.codice`   | titulos, alineacion, palindromos, quitar acentos, formatear numeros, validar correo |
| `listas`      | `listas.codice`   | mapear, filtrar, reducir, grupos, particiones, combinaciones, permutaciones, frecuencias |
| `fechas`      | `fechas.codice`   | dias, meses, bisiestos, edad, dias habiles, formato de fechas |
| `archivos`    | `archivos.codice` | leer y escribir lineas, buscar en archivos, JSON en disco |
| `finanzas`    | `finanzas.codice` | IVA, interes simple y compuesto, VAN, TIR, amortizacion, margen, punto de equilibrio |
| `datos_json`  | `datos_json.codice` | codificar, decodificar, guardar y cargar JSON |
| `sistema`     | `sistema.codice`  | plataforma, argumentos, variables de entorno, ejecutar comandos |
| `escritorio`  | `escritorio.codice` | ventanas, botones, campos, listas, dialogos y dibujo (Tkinter) |
| `base_de_datos` | `base_de_datos.codice` | SQLite: crear tablas, insertar, consultar, actualizar, eliminar, transacciones |
| `reportes_pdf` | `reportes_pdf.codice` | crear reportes PDF con tablas, imagenes y graficas |
| `calculos`    | `calculos.codice` | estadistica, regresion, analisis numerico, matrices y unidades |
| `graficas`    | `graficas.codice` | graficas de barras, lineas y pastel en PDF o en una ventana |
| `android`     | `android.codice`  | generar un proyecto Android Studio, pantalla, permisos, compilar e instalar |
| `traduccion`  | `traduccion.codice` | convertir Codice <-> Python, copiar archivos binarios (.iso, .zip, imagenes) |

### Conversion de archivos y codigo (`traduccion`)

`traduccion` usa el nucleo `interprete/traduccion.py`, solo con la biblioteca
estandar de Python. No necesita paquetes externos.

- `t.convertir_texto(texto, origen, destino)` traduce texto entre `codice` y
  `python`. Si ambos lenguajes son iguales, devuelve el texto igual.
- `t.convertir_archivo(origen, destino)` lee un archivo de texto, lo convierte
  y escribe el destino. Si el origen o el destino son binarios (`.iso`, `.zip`,
  `.pdf`, imagenes, etc.) o si la conversion falla, copia el archivo sin
  alterar sus bytes y avisa en la clave `nota`.
- `t.lenguaje(ruta)` devuelve `codice`, `python`, `texto`, el nombre de otro
  lenguaje o `binario`.
- `t.soportados()` devuelve un resumen de lo que hace la libreria.

Desde la terminal tambien se puede usar:

```
codice traducir programa.codice programa.py
```

Ejemplo:

```
importar "traduccion" as t

variable r = t.convertir_archivo("programa.codice", "programa.py")
imprimir(r["convertido"])
imprimir(r["nota"])
```

La conversion es deterministica y cubre un subconjunto de ambos lenguajes:
funciones, clases, `si`/`sino`, bucles, `try`/`except`/`finally`, listas y
operaciones basicas. No es un traductor universal de todos los lenguajes ni
entiende cada libreria externa; para eso hace falta un modelo de lenguaje mas
amplio. Los archivos binarios se copian, no se reinterpretan.

Ejemplo financiero:

```
importar "finanzas" como finanzas

variable prestamo = 250000
variable tabla = finanzas.amortizacion(prestamo, 0.11, 12)
para cada fila en tabla
    imprimir(fila["pago"], fila["cuota"], fila["saldo"])
fin
```

### Apps Android (`android`)

La librería `android` genera un proyecto Android Studio con una pantalla
simple, un botón y un mensaje de toast. Luego puedes compilar con Gradle e
instalar el APK con `adb`.

```
importar "android" como android

variable app = android.proyecto("MiApp", "com.ejemplo.miapp")
android.pantalla("Hola desde Codice")
android.permiso("android.permission.INTERNET")

variable build = android.compilar()
imprimir(build["codigo"])
imprimir(build["error"])

android.instalar()
```

Funciones principales:

- `android.proyecto(nombre, paquete, min_sdk, target_sdk)`: crea
  `proyectos/<nombre>` con el proyecto Gradle/Android Studio.
- `android.pantalla(mensaje, paquete)`: reemplaza la pantalla principal con el
  texto indicado.
- `android.permiso("android.permission.CAMERA")`: añade un permiso al manifiesto.
- `android.compilar("debug")`: ejecuta `./gradlew assembleDebug` o `gradle
  assembleDebug` y devuelve un diccionario con `codigo`, `salida` y `error`.
- `android.instalar()`: instala el APK debug con `adb`.

Para compilar e instalar hace falta Android SDK, JDK y Gradle (o Android
Studio). La librería genera el proyecto; la compilación y el emulador los
hace esas herramientas. Si no encuentras Gradle, `android.compilar()` devuelve
un código de error y el mensaje del sistema.

---

## 14. Aplicaciones completas

### Aplicaciones de escritorio (`escritorio`)

Crea ventanas con botones, campos y dialogos. Se ejecuta desde la terminal:

```
importar "escritorio" como esc

variable app = esc.aplicacion("Mi app", 520, 400)
esc.etiqueta(app, "Nombre:")
variable campo = esc.campo(app)

funcion saludar()
    esc.mensaje("Saludo", "Hola " + esc.texto_de(campo))
fin

esc.boton(app, "Saludar", saludar)
esc.boton(app, "Cerrar", funcion() esc.cerrar(app) fin)
esc.ejecutar(app)
```

Otros controles: `caja`, `lista`, `barra`, `cuaderno` y `pestana`,
`casilla`, `desplegable`, `escala`, `tela` (lienzo), `menu`, `opcion_menu`,
`temporizador` y `detener_temporizador`. Dibujo: `linea`, `rectangulo`,
`ovalo`, `arco`, `punto`, `texto_tela`, `imagen_tela` y `limpiar`.

### Bases de datos (`base_de_datos`)

SQLite en disco o en memoria:

```
importar "base_de_datos" como bd

variable conn = bd.conectar("mi_base.db")
si no bd.existe_tabla(conn, "productos")
    bd.crear_tabla(conn, "productos", {
        "id": "INTEGER PRIMARY KEY",
        "nombre": "TEXT",
        "precio": "REAL",
    })
fin
bd.insertar(conn, "productos", {"nombre": "Pluma", "precio": 12.0})
variable filas = bd.seleccionar(conn, "productos", "precio < ?", [20])
para cada p en filas
    imprimir(p["nombre"], p["precio"])
fin
bd.cerrar(conn)
```

### Reportes en PDF (`reportes_pdf` y `graficas`)

```
importar "reportes_pdf" como rep
importar "graficas" como graf

variable pdf = rep.nuevo("reporte.pdf", "Ventas del mes")
pdf.titulo("Ventas del mes")
pdf.linea()
pdf.parrafo("Resumen de ventas por producto.")
rep.tabla_encabezado(pdf, ["Producto", "Total"], [["Pluma", "$3,600"], ["Lapiz", "$2,500"]])
pdf.encabezado("Grafica")
graf.barras(pdf, ["Ene", "Feb", "Mar"], [1200, 1800, 1500], "Ventas")
pdf.guardar()
```

`graficas` tambien dibuja en una ventana con `barras_tela`, `lineas_tela`
y `pastel_tela`.

### Calculos avanzados (`calculos`)

```
importar "calculos" como cal

imprimir(cal.media([12, 15, 18, 21]))
imprimir(cal.desviacion([12, 15, 18, 21], falso))
variable ajuste = cal.regresion_lineal([100, 200, 300], [1500, 2200, 2900])
imprimir(ajuste["pendiente"], ajuste["ordenada"])
imprimir(cal.integral_simpson(funcion(x) retornar x ^ 2 fin, 0, 3))
imprimir(cal.matriz_inversa([[1, 2], [3, 4]]))
imprimir(cal.convertir(100, "km", "m"))
imprimir(cal.convertir(25, "c", "f"))
```

Incluye estadistica (media, mediana, moda, varianza, percentiles,
correlacion y regresion), analisis numerico (derivada, integral, raiz de
ecuaciones, Newton), matrices (suma, producto, determinante, inversa) y
conversion de unidades (longitud, masa, volumen, tiempo, velocidad,
datos, presion y temperatura).

---

## 15. La terminal interactiva

Al escribir `codice` sin argumentos se abre la terminal interactiva.
Puedes escribir instrucciones sueltas o bloques completos:

```
codice> variable x = 10
codice> x * 2
=> 20
codice> funcion cuadrado(n)
...     retornar n * n
... fin
codice> cuadrado(7)
=> 49
codice> salir
```

Comandos de la terminal: `ayuda`, `limpiar`, `salir`.

---

## 16. Mensajes de error

Todos los errores están en español e indican la línea:

```
Error de sintaxis: Se esperaba 'fin' para cerrar el 'si' (linea 4, columna 5)
Error en tiempo de ejecucion: No existe nada llamado 'nombre' (linea 7, columna 12)
Error de tipo: No se pueden sumar texto y numero (linea 3, columna 20)
Error de archivo: No se encontro el archivo 'datos.txt'
```

---

## 17. Ejemplos incluidos

En la carpeta `ejemplos` del editor (Menú → Ejemplos):

1. `01_hola_mundo.codice` — conceptos básicos.
2. `02_avanzado.codice` — clases, herencia, excepciones y métodos.
3. `03_calculadora.codice` — calculadora interactiva.
4. `04_finanzas.codice` — nómina, IVA, amortización, VAN y TIR.
5. `05_registro_gastos.codice` — archivos y JSON.
6. `06_juego_adivinar.codice` — juego con ciclos y números aleatorios.
7. `07_app_escritorio.codice` — aplicación de escritorio con ventana y botones.
8. `08_base_de_datos.codice` — inventario en SQLite con consultas y filtros.
9. `09_reporte_pdf.codice` — reporte PDF con tablas y gráficas.
10. `10_calculos.codice` — estadística, regresión, matrices y unidades.

---

## 18. Atajos del editor

| Tecla          | Acción            |
|----------------|-------------------|
| `F5`           | Ejecutar archivo  |
| `Ctrl+Enter`   | Ejecutar archivo  |
| `Ctrl+S`       | Guardar           |
| `Ctrl+O`       | Abrir             |
| `Ctrl+L`       | Limpiar terminal  |

---

## 19. Codice Designer (diseño visual)

**Codice Designer** es una aplicación de escritorio incluida en la instalación
(acceso directo en el escritorio). Permite crear programas con ventanas, botones
y demás controles de forma visual, y escribir el código de cada objeto con doble
clic, como en Qt Designer o Visual Studio. La interfaz usa un **tema oscuro**
estilo Visual Studio, con Cuadro de herramientas a la izquierda, lienzo de
documento con pestañas en el centro, Explorador de soluciones y Propiedades a
la derecha, y consola abajo.

### Flujo de trabajo

1. Abre **Codice Designer** desde el escritorio.
2. En el **Cuadro de herramientas** (panel izquierdo) se muestran los
   controles por categorías: **General** (botón, etiqueta, campo, área de
   texto, casilla, botón de opción, desplegable, escala, barra de progreso,
   separador, imagen, lienzo), **Contenedores** (marco, panel, pestañas) y
   **Datos** (lista, tabla, árbol). Haz clic en un control para añadirlo.
3. Se añade al lienzo. **Arrástralo** para moverlo y usa la **esquina inferior
   derecha** (asa roja) para redimensionarlo.
3b. Las **ventanas** también se mueven: arrastra su **barra de título** azul y
   redimensiónalas desde su **esquina inferior derecha** (asa roja), igual que
   en Visual Studio. Las ventanas nuevas aparecen en cascada para que puedas
   verlas todas.
4. Con el control seleccionado, edita sus **propiedades** en el panel derecho
   (nombre, texto, posición, tamaño).
5. En la pestaña **Explorador** (a la derecha) verás el árbol del proyecto:
   la solución, cada ventana y sus controles, y el código generado. Haz clic
   sobre una ventana para activarla o sobre un control para seleccionarlo;
   **Eliminar** borra el control seleccionado.
6. Puedes crear **varias ventanas**: pulsa **Ventana** (o Archivo → Nueva
   ventana) y cambia entre ellas en la pestaña **Explorador**. Cada ventana
   tiene su propio título, tamaño, controles y código de inicio.
7. Haz **doble clic** en un control o en el área vacía de la ventana: se abre
   una **nueva pestaña de documento** (como en Visual Studio) con el código y el
   esqueleto de la función (`funcion boton1_clic() ... fin`, o `funcion
   iniciar()` para la ventana):
   - `Clic` (botón, etiqueta, campo, lista, casilla, desplegable, barra).
   - `Cambio` (campo, casilla, desplegable, lista, barra).
   - `Tecla` (campo).
   - `Doble clic` (etiqueta, lista, campo, botón).
   - `Arrastrar`, `Soltar` (lienzo).
   Escribe el código Códice en la pestaña. Se guarda automáticamente al cerrarla
   (menú **Editar → Cerrar pestaña**) o al ejecutar, ver o compilar.
7b. Con el **clic derecho** sobre el lienzo se abre un menú con **Eliminar**,
   **Editar codigo**, **Ver codigo** y **Ver codigo completo**.
7c. La **consola** inferior muestra la salida (`imprimir`) del código ejecutado,
   como la terminal integrada de Visual Studio Code.
7d. **Base de datos SQLite**: menú **Proyecto → Base de datos SQLite**. Crea o
   abre un archivo `.db`, crea tablas, añade o quita columnas, y **Ver SQL**
   muestra el código raíz. Con **Vincular al control seleccionado** se genera
   automáticamente el código de conexión y carga (`bd.conectar`,
   `bd.seleccionar` y `esc.tabla_agregar`) en el control (tabla o lista) que
   tengas seleccionado. Con **Codigo raiz** ves el código de conexión completo.
7. Con **Ver código** se abre una ventana con el código generado; con
   **Ejecutar** se genera, se guarda en `app_generada.codice` y se ejecuta.

La barra superior **Acciones** solo tiene lo esencial: Nuevo, Abrir, Guardar,
Ver y Ejecutar (el resto está en el menú **Archivo**).

### Ejemplo: botón que saluda

Diseña una ventana, añade un botón, doble clic y escribe:

```
esc.mensaje("Saludo", "¡Hola desde Codice Designer!")
```

Cierra la pestaña del botón (Editar → Cerrar pestaña) y pulsa **Ejecutar**. La
aplicación se abrirá y el botón mostrará el mensaje al hacer clic.

### Código generado

El diseñador produce código Códice ordinario, listo para seguir editándolo:

```
# Generado con Codice Designer
importar "escritorio" como esc

variable app = esc.aplicacion("Mi aplicacion", 560, 400)

funcion boton1_clic()
    esc.mensaje("Saludo", "¡Hola desde Codice Designer!")
fin

variable boton1 = esc.boton(app, "Saludar", boton1_clic)
esc.colocar(boton1, 60, 60)
esc.dimensionar(boton1, 90, 30)

esc.ejecutar(app)
```

### Compilar a .exe

El botón **Compilar** (o Archivo → Compilar .exe) empaqueta el proyecto y
genera un **ejecutable de Windows** autocontenido:

```
carpeta_del_proyecto/
  app.codice          # codigo generado
  lanzador.py         # arranca el interprete empaquetado
  dist/Nombre.exe     # el ejecutable final
```

El `.exe` resultante funciona en cualquier PC con Windows, sin instalar
Códice. La primera compilación tarda unos segundos (usa PyInstaller).

### Comandos especiales

| Comando                            | Acción                                    |
|------------------------------------|-------------------------------------------|
| `CodiceDesigner.exe prueba`        | Autocomprobación: genera código y lo imprime |
| `CodiceDesigner.exe captura`       | Abre la ventana con controles de ejemplo   |

---

## 20. Qt6 (PySide6) en Codice

El lenguaje incluye **Qt6 real** (PySide6). Se usa importando el módulo `qt6`:

```
importar "qt6" como qt

variable app = qt.aplicacion("Mi app Qt6", 640, 460)
variable etiqueta = qt.etiqueta(app, "Hola desde Qt6")
qt.colocar(etiqueta, 40, 30)
qt.dimensionar(etiqueta, 300, 30)
variable boton = qt.boton(app, "Saludar", funcion()
    qt.mensaje(app, "Qt6", "¡Funciona!")
fin)
qt.colocar(boton, 40, 80)
qt.dimensionar(boton, 130, 32)
qt.barra_estado(app, "Listo")
qt.ejecutar(app)
```

La API es la misma que la biblioteca clásica (`escritorio`), con los mismos
nombres en español. Controles disponibles: `etiqueta`, `boton`, `campo`,
`area`, `casilla`, `radio`, `desplegable`, `lista`, `tabla`, `arbol`, `barra`,
`escala`, `deslizador_vertical`, `dial`, `separador`, `panel`, `marco`,
`pestanas`, `apilador`, `divisor`, `lienzo`, `area_desplazable`, `calendario`,
`fecha`, `fecha_hora`, `numero_entero`, `numero_decimal`, `contador`,
`barra_estado`, `barra_herramientas`, `boton_barra`, `menu`, `opcion_menu`,
`evento`, `colocar`, `dimensionar`, `texto_de`, `establecer`, `verificar`,
`marcar`, `tabla_agregar`, `tabla_limpiar`, `arbol_agregar`, `lista_*`,
`mensaje`, `mensaje_error`, `aviso`, `pedir_texto`, `pedir_numero`,
`pedir_archivo`, `guardar_archivo`, `elegir_color`, `elegir_fuente`,
`temporizador`, `dialogo` y `ventana_secundaria`.

### Qt6 en Codice Designer

**Qt6 (PySide6) es el motor predeterminado** del diseñador y el recomendado
para las aplicaciones nuevas: mejor aspecto, más controles y eventos con
coordenadas reales. En el desplegable **Motor** de la barra superior puedes
cambiar a **Tkinter** si necesitas compatibilidad con el motor clásico; el
código generado usa `qt.*` en lugar de `esc.*` según el motor elegido.
El botón **Compilar** empaqueta PySide6 automáticamente (el `.exe` resultante
es más grande, pero funciona sin instalar nada).

## 21. Terminal de Códice, librerías y cookbook

### La terminal interactiva

`codice` sin argumentos abre una terminal que entiende **comandos del sistema**
y, además, código Códice:

| Comando | Descripción |
| --- | --- |
| `ruta` / `donde` | Muestra el directorio actual |
| `cambiar <dir>` | Cambia de directorio |
| `listar [dir]` | Lista archivos y carpetas |
| `buscar <nombre> [dir]` | Busca archivos por nombre |
| `ver <archivo>` | Muestra el contenido de un archivo |
| `copiar <origen> <destino>` | Copia un archivo |
| `mover <origen> <destino>` | Mueve un archivo |
| `crear_carpeta <ruta>` | Crea una carpeta |
| `eliminar <ruta>` | Elimina un archivo |
| `limpiar` / `reiniciar` | Limpia la pantalla / la memoria |
| `ayuda`, `salir` | Ayuda y salir |

También puedes escribir código directamente en la misma terminal:
`imprimir("Hola")`, `variable x = 10`, `si x > 5 ... fin`.

### Gestión de librerías y dependencias

- `codice instalar <archivo.codice>` instala una librería en tu PC.
- `codice nueva-libreria <nombre>` crea el esqueleto de una librería nueva.
- `codice ejemplos` lista los ejemplos prácticos (cookbook).
- `codice docs` abre el manual en PDF.
- `codice --analizar <archivo.codice>` revisa la sintaxis sin ejecutar.

Al instalar Códice, **todas las librerías** quedan disponibles en la PC:
`matematicas`, `textos`, `listas`, `fechas`, `archivos`, `finanzas`,
`datos_json`, `sistema`, `comandos`, `base_de_datos`, `reportes_pdf`,
`calculos`, `graficas`, `escritorio` y `qt6`.

### Librería `comandos`

```
importar "comandos" como terminal

imprimir(terminal.ruta())
imprimir(terminal.listar("."))
imprimir(terminal.buscar("codice", "."))
```

### Cookbook (recetas rápidas)

- **Buscar un archivo**: `terminal.buscar("factura", "C:/Users/YazLyz/Documents")`.
- **Cambiar de torre**: `terminal.cambiar("C:/Users/YazLyz/Desktop")`.
- **Tabla SQL**: `codice ejemplos` → `08_base_de_datos.codice`.
- **App de escritorio**: `codice ejemplos` → `07_app_escritorio.codice`.
- **PDF**: `codice ejemplos` → `09_reporte_pdf.codice`.

### Empaquetado y multiplataforma

- El intérprete es Python: el mismo `.codice` funciona en **Windows, Linux y macOS**
  (`python3 codice.py programa.codice`).
- Para **Windows**, Codice Designer y el compilador generan un `.exe` autocontenido
  con todo (intérprete, librerías y recursos).
- `codice --analizar` sirve como comprobación de "compilación" antes de ejecutar.

### Publicar y distribuir

- **Licencia**: MIT (`LICENCIA.txt`).
- **Bitácora**: `CHANGELOG.md`.
- **Página de descarga**: `pagina_web/index.html` (sube la carpeta con
  `descargas/InstaladorCodice.exe` a GitHub Pages o cualquier hosting).
- **Construir la release**: `python3 construir_todo.py` genera los cuatro
  ejecutables y deja la entrega en `build/entrega/`.
- **Paquetes**: `codice publicar <archivo> <nombre>`, `codice paquetes` y
  `codice instalar <nombre>` gestionan un registro local de librerías.

## 22. Operadores logicos, compilacion y librerias nuevas

### Operadores logicos en español

| Operador | Significado | Ejemplo |
| --- | --- | --- |
| `y` / `tambien` | conjunción | `verdadero tambien verdadero` |
| `o` | disyunción | `falso o verdadero` |
| `no` | negación | `no verdadero` |
| `entonces` | implicación | `falso entonces 1 > 2` |
| `tampoco` | ni… ni (NOR) | `falso tampoco falso` |
| `todo` | todos los elementos de una lista | `todo [verdadero, verdadero]` |

`este`, `aqui` y `esto` pueden usarse como nombres de variable.

### Compilacion multiplataforma

```
codice compilar programa.codice --plataforma windows
codice compilar programa.codice --plataforma linux
codice compilar programa.codice --plataforma macos
```

El ejecutable se crea en `dist/`. El comando se ejecuta en el sistema de
destino. Android requiere Buildozer (Linux) o Termux.

### Librerias nuevas

- `red`: `obtener`, `descargar`, `json`.
- `compresion`: `comprimir_zip`, `descomprimir_zip`, `contenido_zip`.
- `comandos`: `ruta`, `cambiar`, `listar`, `buscar`, `ver`,
  `nombre_plataforma`, `ejecutar_orden`, `equivalencias`.

La tabla de equivalencias Windows/Linux/macOS está en `COMANDOS.md` y en el
PDF `COMANDOS_COMPILAR.pdf`.

### Documentos

- `COMANDOS.md`: lista de operadores, comandos y funciones.
- `manual/GUIA_PUBLICAR.pdf`: pasos para publicar y proteger el lenguaje.
- `manual/GUIA_REPOSITORIO.pdf`: cómo subir el repositorio y monetizar.
- `manual/COMANDOS_COMPILAR.pdf`: comandos de compilación y librerías.
- `pagina_web/`: página con secciones de videos y descargas.

### Licencia semi-libre y repositorio

- `LICENCIA_SEMILIBRE.txt`: uso personal/educativo gratuito; uso comercial con
  licencia de pago. `LICENCIA.txt` (MIT) se mantiene para las librerías base.
- `README.md` y `.gitignore` están listos para GitHub.
- Pasos de git, GitHub Pages y releases en `manual/GUIA_REPOSITORIO.pdf`.

## 23. Depuracion y registro de fallos

Cuando el código falla, Códice muestra un **reporte extenso** en consola con el
tipo de error, la línea y columna, el código con un cursor que señala el punto
exacto, el mensaje y una **sugerencia** para corregirlo:

```
============================================================
FALLO  ·  Error en tiempo de ejecucion
Ubicacion: linea 2, columna 14
Codigo:
    imprimir(a + b)
                 ^
Mensaje:    No existe nada llamado 'b'
Sugerencia: Revisa el nombre: puede estar mal escrito o no declararse con 'variable'.
============================================================
```

- `codice --depurar programa.codice` además guarda todos los fallos en
  `errores.log` para revisarlos después.
- Funciones internas (para quien amplíe el lenguaje):
  `formatear_error(error, lineas)`, `registrar_fallo(error, lineas)`,
  `guardar_registro()` (log de fallos) y `sugerencia_para(error)`.
- Las sugerencias se ajustan al mensaje: nombres no declarados, errores de
  tipo, claves de diccionario, índices, divisiones entre cero, módulos y más.

## 24. Auditoria, reparaciones y agentes de IA

### Auditoría
`python3 pruebas/auditoria_codice.py` ejecuta **133 pruebas** de sintaxis,
bucles, errores y librerías. Estado: **0 fallos**.

### Reparaciones aplicadas tras la auditoría
- Las expresiones que empiezan por `verdadero`, `falso`, `nulo`, `no` o `todo`
  ya son sentencias válidas (`todo [verdadero, verdadero]`).
- `rango(5, 0)` ahora cuenta hacia atrás (5, 4, 3, 2, 1).
- `romper`, `continuar` y `retornar` fuera de su contexto muestran un mensaje
  claro en lugar de una excepción interna.
- `importar "no_existe"` indica “No se encontro el modulo…”.

### Agentes de inteligencia artificial (`ia`)
- **Agente local** (sin clave): `ia.analizar(codigo)` informa funciones, bucles,
  condicionales, retornos y avisos (por ejemplo, un `mientras verdadero` sin
  `romper`). `ia.informe(codigo)` lo devuelve en texto.
- **Agente en la nube**: define la variable de entorno `CODICE_IA_API_KEY` y usa
  `ia.preguntar(clave, texto)`, `ia.resumir(...)` y `ia.revisar(clave, codigo)`.
  La clave se lee del entorno y **nunca** se escribe en el código.

```
importar "ia" como ia
imprimir(ia.informe("funcion suma(a, b)\n    retornar a + b\nfin"))
```

---

Códice versión 1.0.0 — hecho en español.
