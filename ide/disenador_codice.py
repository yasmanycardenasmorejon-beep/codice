# Codice Designer: disenador visual de aplicaciones de escritorio
# Ejecutar con:  codice disenador_codice.codice
#
# Estilo Qt Designer / Visual Studio:
#   - Paleta lateral con iconos; anade controles a la ventana activa.
#   - Muevelos arrastrando y redimensionalos desde la esquina (asienta roja).
#   - Doble clic en un control: abre la pestana de codigo y enfoca el evento.
#   - Lista de ventanas y de componentes para seleccionar y eliminar.
#   - "Compilar" genera un .exe ejecutable del proyecto.

importar "qt6" como qt
importar "datos_json" como datos_json
importar "base_de_datos" como bd

# ==================================================================
# Modelo
# ==================================================================
variable controles = []
variable seleccion = nulo
variable ventana_titulo = "Mi aplicacion"
variable ventana_ancho = 560
variable ventana_alto = 400
variable codigo_iniciar = ""
variable archivo_proyecto = nulo
variable carpeta_proyecto = ""
variable ruta_app = ruta_actual() + "/app_generada.codice"
variable arrastrando = falso
variable redimensionando = falso
variable moviendo_ventana = falso
variable redimensionando_ventana = falso
variable offset_x = 0
variable offset_y = 0
variable contador = 0
variable ventanas = []
variable ventana_activa = 1
variable contador_ventanas = 0
variable motor = "Qt6"
variable protegido = falso
variable ultimo_iid = ""
variable cuaderno_docs = nulo
variable pagina_diseno = nulo
variable nombres_pestanas = []
variable areas_pestanas = []
variable paginas_pestanas = []
variable es_ventana_pestanas = []
variable seleccion_es_ventana = falso
variable eleccion_inicio = ""

# Base de datos SQLite (disenio visual)
variable bd_ruta = ""
variable bd_conn = nulo
variable bd_tabla = ""
variable bd_tablas = []
variable bd_cols = []
variable bd_v = nulo
variable bd_tablas_lista = nulo
variable bd_cols_lista = nulo
variable bd_ruta_campo = nulo
variable bd_nueva_tabla = nulo
variable bd_col_nombre = nulo
variable bd_col_tipo = nulo

# Editor de tabla (columnas y titulos)
variable tbl_v = nulo
variable tbl_lista = nulo
variable tbl_nombre = nulo
variable tbl_titulo = nulo
variable tbl_edit = nulo
variable tbl_cols_n = []
variable tbl_cols_t = []
variable tbl_indice = -1

# Referencias de la interfaz
variable app = nulo
variable barra = nulo
variable paleta = nulo
variable panel = nulo
variable pestanas_panel = nulo
variable marco_diseno = nulo
variable marco_codigo = nulo
variable tela_diseno = nulo
variable area_consola = nulo
variable marco_consola = nulo
variable w_titulo = nulo
variable w_ancho = nulo
variable w_alto = nulo
variable LIENZO_ANCHO = 796
variable LIENZO_ALTO = 648
variable ORIGEN_X = 10
variable ORIGEN_Y = 10
variable TITULO_ALTO = 24
variable BARRA_ALTO = 52
variable CONSOLA_ALTO = 120
variable lista_componentes = nulo
variable selector_motor = nulo
variable etiqueta_motor = nulo
variable cuaderno_paleta = nulo
variable p_basicos = nulo
variable p_contenedores = nulo
variable p_datos = nulo
variable arbol_herramientas = nulo
variable arbol_explorador = nulo
variable marco_explorador = nulo
variable iid_ventanas = {}
variable iid_controles = {}
variable nombres_iid = {}
variable solucion_nombre = "MiProyecto"
variable TIPOS = {
    "Boton": "boton",
    "Etiqueta": "etiqueta",
    "Campo": "campo",
    "Area de texto": "area",
    "Casilla": "casilla",
    "Boton de opcion": "radio",
    "Desplegable": "desplegable",
    "Escala": "escala",
    "Barra de progreso": "barra",
    "Separador": "separador",
    "Imagen": "imagen",
    "Lienzo": "lienzo",
    "Marco": "marco",
    "Panel": "panel",
    "Pestanas": "pestanas",
    "Lista": "lista",
    "Tabla": "tabla",
    "Arbol": "arbol",
    "Reporte": "reporte",
}

variable TEXTOS_CONTROL = {
    "boton": "Boton",
    "etiqueta": "Etiqueta",
    "campo": "Campo",
    "area": "Area de texto",
    "casilla": "Casilla",
    "radio": "Boton de opcion",
    "desplegable": "Desplegable",
    "escala": "Escala",
    "barra": "Barra de progreso",
    "separador": "Separador",
    "imagen": "Imagen",
    "lienzo": "Lienzo",
    "marco": "Marco",
    "panel": "Panel",
    "pestanas": "Pestanas",
    "lista": "Lista",
    "tabla": "Tabla",
    "arbol": "Arbol",
    "reporte": "Reporte",
}
variable lista_ventanas = nulo
variable p_nombre = nulo
variable p_texto = nulo
variable p_x = nulo
variable p_y = nulo
variable p_ancho = nulo
variable p_alto = nulo
variable area_evento = nulo
variable area_iniciar = nulo
variable ventana_codigo = nulo
variable area_codigo = nulo
variable p_extra = nulo
variable e_columnas = nulo
variable p_columnas = nulo
variable e_elementos = nulo
variable p_elementos = nulo
variable b_vincular = nulo
variable p_vinculo = nulo
variable tabla_elegida_bd = ""
variable catalogo_v = nulo
variable area_destino_catalogo = nulo
variable ed_columnas = nulo
variable ed_filas = nulo
variable b_editar_tabla = nulo
variable p_nombre_reporte = nulo
variable p_texto_reporte = nulo
variable p_x_reporte = nulo
variable p_y_reporte = nulo
variable p_ancho_reporte = nulo
variable p_alto_reporte = nulo
variable p_columnas_reporte = nulo
variable p_vinculo_reporte = nulo
variable b_vincular_reporte = nulo
variable b_editar_tabla_reporte = nulo
variable vl_cols_elegidas = []
variable barra_ventanas = nulo
variable botones_barra = []
variable ini_nombre = nulo
variable ini_carpeta = nulo
variable ini_lista = nulo
variable app_tipo = ""

# ==================================================================
# Utilidades
# ==================================================================
funcion sanitizar(nombre)
    variable resultado = ""
    variable i = 0
    mientras i < longitud(nombre)
        variable c = nombre.subtexto(i, i + 1)
        si c == " " o c == "-"
            resultado = resultado + "_"
        sino si coincide(c, "^[A-Za-z0-9_]$")
            resultado = resultado + c
        fin
        i = i + 1
    fin
    si resultado == ""
        resultado = "objeto"
    fin
    si coincide(resultado.subtexto(0, 1), "^[0-9]")
        resultado = "obj_" + resultado
    fin
    retornar resultado
fin

funcion texto_comillas(t)
    variable s = texto(t)
    s = s.reemplazar("\\", "\\\\")
    s = s.reemplazar("\"", "\\\"")
    s = s.reemplazar("\n", "\\n")
    retornar "\"" + s + "\""
fin


funcion control_por_nombre(nombre)
    si nombre == nulo
        retornar nulo
    fin
    variable i = 0
    mientras i < longitud(controles)
        si controles[i]["nombre"] == nombre
            retornar controles[i]
        fin
        i = i + 1
    fin
    retornar nulo
fin

funcion control_bajo(x, y)
    variable i = longitud(controles) - 1
    mientras i >= 0
        variable c = controles[i]
        si x >= c["x"] y x <= c["x"] + c["ancho"] y y >= c["y"] y y <= c["y"] + c["alto"]
            retornar c
        fin
        i = i - 1
    fin
    retornar nulo
fin

funcion soporta_evento(tipo)
    retornar tipo == "boton" o tipo == "casilla" o tipo == "desplegable" o tipo == "escala" o tipo == "radio"
fin

funcion texto_por_defecto(tipo)
    si tipo == "marco"
        retornar "Marco"
    sino si tipo == "boton"
        retornar "Boton"
    sino si tipo == "etiqueta"
        retornar "Etiqueta"
    sino si tipo == "casilla"
        retornar "Casilla"
    sino si tipo == "radio"
        retornar "Opcion"
    sino si tipo == "desplegable"
        retornar "Seleccion"
    sino si tipo == "pestanas"
        retornar "Pestanas"
    sino si tipo == "panel"
        retornar "Panel"
    sino si tipo == "reporte"
        retornar "Reporte"
    fin
    retornar ""
fin

funcion medidas_por_defecto(tipo)
    si tipo == "marco"
        retornar [220, 130]
    sino si tipo == "boton"
        retornar [90, 30]
    sino si tipo == "etiqueta"
        retornar [90, 24]
    sino si tipo == "campo"
        retornar [150, 24]
    sino si tipo == "area"
        retornar [180, 80]
    sino si tipo == "lista"
        retornar [150, 90]
    sino si tipo == "casilla"
        retornar [110, 24]
    sino si tipo == "radio"
        retornar [110, 24]
    sino si tipo == "desplegable"
        retornar [140, 24]
    sino si tipo == "barra"
        retornar [170, 20]
    sino si tipo == "escala"
        retornar [170, 30]
    sino si tipo == "lienzo"
        retornar [220, 150]
    sino si tipo == "pestanas"
        retornar [220, 120]
    sino si tipo == "panel"
        retornar [200, 110]
    sino si tipo == "tabla"
        retornar [240, 120]
    sino si tipo == "arbol"
        retornar [200, 130]
    sino si tipo == "reporte"
        retornar [380, 210]
    sino si tipo == "imagen"
        retornar [160, 120]
    sino si tipo == "separador"
        retornar [170, 10]
    fin
    retornar [100, 30]
fin

funcion linea_creacion(c, destino)
    variable nombre = c["nombre"]
    variable tipo = c["tipo"]
    variable texto_c = texto_comillas(c["texto"])
    variable accion = ""
    si soporta_evento(tipo) y c["codigo"]["clic"] != ""
        accion = ", " + nombre + "_clic"
    fin
    si tipo == "boton"
        retornar "variable " + nombre + " = esc.boton(" + destino + ", " + texto_c + accion + ")"
    sino si tipo == "etiqueta"
        retornar "variable " + nombre + " = esc.etiqueta(" + destino + ", " + texto_c + ")"
    sino si tipo == "campo"
        retornar "variable " + nombre + " = esc.campo(" + destino + ", " + texto_c + ")"
    sino si tipo == "casilla"
        retornar "variable " + nombre + " = esc.casilla(" + destino + ", " + texto_c + accion + ")"
    sino si tipo == "desplegable"
        si accion != ""
            retornar "variable " + nombre + " = esc.desplegable(" + destino + ", " + _elementos_literal(c) + ", " + nombre + "_clic)"
        fin
        retornar "variable " + nombre + " = esc.desplegable(" + destino + ", " + _elementos_literal(c) + ")"
    sino si tipo == "area"
        retornar "variable " + nombre + " = esc.area(" + destino + ")"
    sino si tipo == "lista"
        retornar "variable " + nombre + " = esc.lista(" + destino + ")"
    sino si tipo == "barra"
        retornar "variable " + nombre + " = esc.barra(" + destino + ")"
    sino si tipo == "escala"
        si accion != ""
            retornar "variable " + nombre + " = esc.escala(" + destino + ", 0, 100, " + nombre + "_clic)"
        fin
        retornar "variable " + nombre + " = esc.escala(" + destino + ", 0, 100)"
    sino si tipo == "lienzo"
        retornar "variable " + nombre + " = esc.tela(" + destino + ", " + texto(c["ancho"]) + ", " + texto(c["alto"]) + ", "blanco")"
    sino si tipo == "marco"
        retornar "variable " + nombre + " = esc.caja(" + destino + ", " + texto_c + ")"
    sino si tipo == "pestanas"
        retornar "variable " + nombre + " = esc.cuaderno(" + destino + ")"
    sino si tipo == "separador"
        retornar "variable " + nombre + " = esc.separador(" + destino + ")"
    sino si tipo == "panel"
        retornar "variable " + nombre + " = esc.panel(" + destino + ", " + texto_c + ")"
    sino si tipo == "radio"
        si accion != ""
            retornar "variable " + nombre + " = esc.radio(" + destino + ", " + texto_c + ", " + nombre + "_clic)"
        fin
        retornar "variable " + nombre + " = esc.radio(" + destino + ", " + texto_c + ")"
    sino si tipo == "tabla"
        variable cols = []
        variable titulos = []
        variable i = 0
        mientras i < longitud(c["columnas"])
            cols.agregar(texto_comillas(c["columnas"][i]))
            titulos.agregar(texto_comillas(c["titulos"][i]))
            i = i + 1
        fin
        variable linea = "variable " + nombre + " = esc.tabla(" + destino + ", [" + cols.unir(", ") + "], [" + titulos.unir(", ") + "])"
        si c["conexion"] != ""
            linea = linea + "\n# Conexion: " + c["conexion"]
        fin
        retornar linea
    sino si tipo == "arbol"
        retornar "variable " + nombre + " = esc.arbol(" + destino + ")"
    sino si tipo == "reporte"
        retornar "variable " + nombre + " = esc.reporte(" + destino + ", " + texto_c + ")"
    sino si tipo == "imagen"
        variable ruta_img = "assets/logo.png"
        si c.tiene("ruta") y c["ruta"] != ""
            ruta_img = c["ruta"]
        fin
        retornar "variable " + nombre + " = esc.imagen(" + destino + ", " + texto_comillas(ruta_img) + ")"
    fin
    retornar ""
fin

funcion linea_creacion_qt(c, destino)
    variable nombre = c["nombre"]
    variable tipo = c["tipo"]
    variable texto_c = texto_comillas(c["texto"])
    variable accion = ""
    si soporta_evento(tipo) y c["codigo"]["clic"] != ""
        accion = ", " + nombre + "_clic"
    fin
    si tipo == "boton"
        retornar "variable " + nombre + " = qt.boton(" + destino + ", " + texto_c + accion + ")"
    sino si tipo == "etiqueta"
        retornar "variable " + nombre + " = qt.etiqueta(" + destino + ", " + texto_c + ")"
    sino si tipo == "campo"
        retornar "variable " + nombre + " = qt.campo(" + destino + ", " + texto_c + ")"
    sino si tipo == "casilla"
        retornar "variable " + nombre + " = qt.casilla(" + destino + ", " + texto_c + accion + ")"
    sino si tipo == "radio"
        retornar "variable " + nombre + " = qt.radio(" + destino + ", " + texto_c + accion + ")"
    sino si tipo == "desplegable"
        retornar "variable " + nombre + " = qt.desplegable(" + destino + ", " + _elementos_literal(c) + accion + ")"
    sino si tipo == "area"
        retornar "variable " + nombre + " = qt.area(" + destino + ")"
    sino si tipo == "lista"
        retornar "variable " + nombre + " = qt.lista(" + destino + ", " + _elementos_literal(c) + ")"
    sino si tipo == "barra"
        retornar "variable " + nombre + " = qt.barra(" + destino + ")"
    sino si tipo == "escala"
        retornar "variable " + nombre + " = qt.escala(" + destino + ", 0, 100" + accion + ")"
    sino si tipo == "lienzo"
        retornar "variable " + nombre + " = qt.lienzo(" + destino + ", " + texto(c["ancho"]) + ", " + texto(c["alto"]) + ")"
    sino si tipo == "marco"
        retornar "variable " + nombre + " = qt.marco(" + destino + ", " + texto_c + ")"
    sino si tipo == "panel"
        retornar "variable " + nombre + " = qt.panel(" + destino + ", " + texto_c + ")"
    sino si tipo == "pestanas"
        retornar "variable " + nombre + " = qt.pestanas(" + destino + ")"
    sino si tipo == "separador"
        retornar "variable " + nombre + " = qt.separador(" + destino + ")"
    sino si tipo == "tabla"
        variable tits = ["Columna 1", "Columna 2"]
        si c.tiene("titulos") y longitud(c["titulos"]) > 0
            tits = c["titulos"]
        fin
        variable cols_txt = []
        para cada t en tits
            cols_txt.agregar(texto_comillas(t))
        fin
        retornar "variable " + nombre + " = qt.tabla(" + destino + ", [" + cols_txt.unir(", ") + "])"
    sino si tipo == "arbol"
        retornar "variable " + nombre + " = qt.arbol(" + destino + ")"
    sino si tipo == "reporte"
        retornar "variable " + nombre + " = qt.reporte(" + destino + ", " + texto_c + ")"
    sino si tipo == "imagen"
        variable ruta_img = "assets/logo.png"
        si c.tiene("ruta") y c["ruta"] != ""
            ruta_img = c["ruta"]
        fin
        retornar "variable " + nombre + " = qt.imagen(" + destino + ", " + texto_comillas(ruta_img) + ")"
    fin
    retornar ""
fin

# ==================================================================
# Ventanas
# ==================================================================
funcion ventana_actual()
    variable i = 0
    mientras i < longitud(ventanas)
        si ventanas[i]["numero"] == ventana_activa
            retornar ventanas[i]
        fin
        i = i + 1
    fin
    retornar nulo
fin

funcion indice_ventana()
    variable i = 0
    mientras i < longitud(ventanas)
        si ventanas[i]["numero"] == ventana_activa
            retornar i
        fin
        i = i + 1
    fin
    retornar -1
fin

funcion sincronizar_ventana()
    variable v = ventana_actual()
    si v == nulo
        retornar nulo
    fin
    controles = v["controles"]
    ventana_titulo = v["titulo"]
    ventana_ancho = v["ancho"]
    ventana_alto = v["alto"]
    codigo_iniciar = v["codigo_iniciar"]
    seleccion = nulo
    qt.establecer(w_titulo, ventana_titulo)
    qt.establecer(w_ancho, texto(ventana_ancho))
    qt.establecer(w_alto, texto(ventana_alto))
    qt.establecer(area_iniciar, codigo_iniciar)
    actualizar_propiedades()
    actualizar_arbol()
    ajustar_lienzo()
fin

funcion guardar_ventana()
    variable v = ventana_actual()
    si v == nulo
        retornar nulo
    fin
    v["titulo"] = ventana_titulo
    v["ancho"] = ventana_ancho
    v["alto"] = ventana_alto
    v["codigo_iniciar"] = codigo_iniciar
    v["controles"] = controles
fin

funcion crear_ventana()
    contador_ventanas = contador_ventanas + 1
    variable numero = contador_ventanas
    variable v = {
        "numero": numero,
        "nombre": "ventana" + texto(numero),
        "titulo": "Ventana " + texto(numero),
        "ancho": 480,
        "alto": 340,
        "ox": 16 + (numero mod 5) * 28,
        "oy": 16 + (numero mod 5) * 28,
        "controles": [],
        "codigo_iniciar": "",
        "minimizada": falso,
        "maximizada": falso,
    }
    ventanas.agregar(v)
    ventana_activa = numero
    # No cerrar las pestanas de las otras ventanas: cada una se puede
    # editar por separado. Solo sincronizar el panel y abrir la pestana
    # de c�digo de esta ventana si no est� abierta.
    sincronizar_ventana()
    si indice_pestana(v["nombre"]) < 0
        abrir_pestana_ventana(v["nombre"])
    fin
    actualizar_barra_ventanas()
    consola("Ventana creada: " + v["nombre"])
fin

funcion activar_ventana(nombre)
    guardar_ventana()
    # Solo activar: MANTENER las pestanas de las otras ventanas abiertas
    # para que cada una se pueda editar por separado.
    variable i = 0
    mientras i < longitud(ventanas)
        si ventanas[i]["nombre"] == nombre
            ventana_activa = ventanas[i]["numero"]
        fin
        i = i + 1
    fin
    sincronizar_ventana()
    consola("Ventana activa: " + nombre)
fin

funcion seleccionar_de_lista_ventanas()
    variable i = qt.lista_indice(lista_ventanas)
    si i >= 0 y i < longitud(ventanas)
        activar_ventana(ventanas[i]["nombre"])
    fin
fin

funcion eliminar_ventana()
    variable v = ventana_actual()
    si v == nulo
        qt.aviso(app, "Eliminar ventana", "No hay ninguna ventana activa")
        retornar nulo
    fin
    si longitud(ventanas) <= 1
        qt.aviso(app, "Eliminar ventana", "No puedes eliminar la unica ventana del proyecto")
        retornar nulo
    fin
    si no qt.preguntar(app, "Eliminar ventana", "¿Eliminar la ventana " + v["titulo"] + "?")
        retornar nulo
    fin
    variable nombre = v["nombre"]
    variable titulo = v["titulo"]
    # cerrar las pestanas de codigo de la ventana y de sus controles
    cerrar_pestana(nombre)
    para cada c en v["controles"]
        cerrar_pestana(c["nombre"])
    fin
    # quitar la ventana del proyecto
    variable nuevas = []
    variable i = 0
    mientras i < longitud(ventanas)
        si ventanas[i]["numero"] != v["numero"]
            nuevas.agregar(ventanas[i])
        fin
        i = i + 1
    fin
    ventanas = nuevas
    ventana_activa = ventanas[0]["numero"]
    seleccion = nulo
    sincronizar_ventana()
    actualizar_lista_ventanas()
    actualizar_barra_ventanas()
    consola("Ventana eliminada: " + titulo)
fin

funcion actualizar_lista_ventanas()
    qt.lista_vaciar(lista_ventanas)
    variable i = 0
    mientras i < longitud(ventanas)
        qt.lista_agregar(lista_ventanas, ventanas[i]["nombre"] + "  (" + ventanas[i]["titulo"] + ")")
        i = i + 1
    fin
    qt.lista_seleccionar(lista_ventanas, indice_ventana())
fin

# ==================================================================
# Consola y dibujo
# ==================================================================
funcion consola(mensaje)
    qt.consola_append(area_consola, mensaje)
fin

funcion dibujar()
    qt.lienzo_limpiar(tela_diseno)
    variable geo = qt.geometria(tela_diseno)
    variable ancho_tela = geo[2]
    variable alto_tela = geo[3]
    variable i = 0
    mientras i < ancho_tela
        qt.lienzo_linea(tela_diseno, i, 0, i, alto_tela, "#e3e3e3", 1)
        i = i + 20
    fin
    i = 0
    mientras i < alto_tela
        qt.lienzo_linea(tela_diseno, 0, i, ancho_tela, i, "#e3e3e3", 1)
        i = i + 20
    fin
    variable i = 0
    mientras i < longitud(ventanas)
        variable v = ventanas[i]
        si v["numero"] != ventana_activa y no ventana_minimizada(v)
            dibujar_ventana(v, falso)
        fin
        i = i + 1
    fin
    variable activa = ventana_actual()
    si activa != nulo y no ventana_minimizada(activa)
        dibujar_ventana(activa, verdadero)
    fin
fin

funcion ajustar_lienzo()
    # El lienzo ocupa toda el area central; la ventana se dibuja centrada.
    dibujar()
fin

funcion origen_x()
    variable v = ventana_actual()
    variable geo = qt.geometria(tela_diseno)
    si v == nulo
        retornar ORIGEN_X
    fin
    variable x = entero((geo[2] - v["ancho"]) / 2)
    si x < 10
        x = 10
    fin
    retornar x
fin

funcion origen_y()
    variable v = ventana_actual()
    variable geo = qt.geometria(tela_diseno)
    si v == nulo
        retornar ORIGEN_Y
    fin
    variable y = entero((geo[3] - v["alto"]) / 2)
    si y < 10
        y = 10
    fin
    retornar y
fin

funcion dibujar_ventana(v, activa)
    variable ox = origen_x() + v["ox"]
    variable oy = origen_y() + v["oy"]
    variable x2 = ox + v["ancho"]
    variable y2 = oy + v["alto"]
    variable borde_ventana = "azul"
    si activa
        borde_ventana = "#1565c0"
    fin
    qt.lienzo_rectangulo(tela_diseno, ox, oy, x2, y2, "blanco", "#9e9e9e", 1)
    qt.lienzo_rectangulo(tela_diseno, ox, oy, x2, oy + TITULO_ALTO, "#1565c0", "#1565c0", 1)
    variable bx = x2 - 8
    variable tx_titulo = ox + entero((v["ancho"] - longitud(v["titulo"]) * 7) / 2)
    si tx_titulo < ox + 8
        tx_titulo = ox + 8
    fin
    si tx_titulo > bx - 70
        tx_titulo = bx - 70
    fin
    qt.lienzo_texto(tela_diseno, tx_titulo, oy + 17, v["titulo"], "blanco", 11)
    # Minimizar / maximizar / cerrar, como en una ventana real (solo diseño).
    variable by = oy + 8
    variable bw = 20
    variable bh = 10
    qt.lienzo_rectangulo_redondo(tela_diseno, bx - 76, by, bx - 76 + bw, by + bh, 3, "blanco", "blanco", 1)
    qt.lienzo_texto(tela_diseno, bx - 76 + 6, oy + 12, "—", "blanco", 8)
    qt.lienzo_rectangulo_redondo(tela_diseno, bx - 48, by, bx - 48 + bw, by + bh, 3, "blanco", "blanco", 1)
    qt.lienzo_texto(tela_diseno, bx - 48 + 4, oy + 12, "□", "blanco", 8)
    qt.lienzo_rectangulo_redondo(tela_diseno, bx - 20, by, bx - 20 + bw, by + bh, 3, "blanco", "rojo", 1)
    qt.lienzo_texto(tela_diseno, bx - 20 + 4, oy + 12, "×", "rojo", 9)
    para cada c en v["controles"]
        dibujar_control(c, ox, oy)
    fin
    si activa
        qt.lienzo_rectangulo(tela_diseno, x2 - 9, y2 - 9, x2, y2, "rojo", "rojo", 1)
        variable s = control_por_nombre(seleccion)
        si s != nulo
            variable x1 = ox + s["x"]
            variable y1 = oy + TITULO_ALTO + s["y"]
            variable x2s = x1 + s["ancho"]
            variable y2s = y1 + s["alto"]
            qt.lienzo_linea(tela_diseno, x1, y1, x2s, y1, "rojo", 2)
            qt.lienzo_linea(tela_diseno, x2s, y1, x2s, y2s, "rojo", 2)
            qt.lienzo_linea(tela_diseno, x2s, y2s, x1, y2s, "rojo", 2)
            qt.lienzo_linea(tela_diseno, x1, y2s, x1, y1, "rojo", 2)
            qt.lienzo_rectangulo(tela_diseno, x2s - 7, y2s - 7, x2s, y2s, "rojo", "rojo", 1)
            variable mx = (x1 + x2s) / 2
            variable my = (y1 + y2s) / 2
            qt.lienzo_rectangulo(tela_diseno, x1 - 3, y1 - 3, x1 + 3, y1 + 3, "rojo", "rojo", 1)
            qt.lienzo_rectangulo(tela_diseno, x2s - 3, y1 - 3, x2s + 3, y1 + 3, "rojo", "rojo", 1)
            qt.lienzo_rectangulo(tela_diseno, x1 - 3, y2s - 3, x1 + 3, y2s + 3, "rojo", "rojo", 1)
            qt.lienzo_rectangulo(tela_diseno, x2s - 3, y2s - 3, x2s + 3, y2s + 3, "rojo", "rojo", 1)
            qt.lienzo_rectangulo(tela_diseno, mx - 3, y1 - 3, mx + 3, y1 + 3, "rojo", "rojo", 1)
            qt.lienzo_rectangulo(tela_diseno, mx - 3, y2s - 3, mx + 3, y2s + 3, "rojo", "rojo", 1)
            qt.lienzo_rectangulo(tela_diseno, x1 - 3, my - 3, x1 + 3, my + 3, "rojo", "rojo", 1)
            qt.lienzo_rectangulo(tela_diseno, x2s - 3, my - 3, x2s + 3, my + 3, "rojo", "rojo", 1)
        fin
    fin
fin

funcion dibujar_control(c, ox, oy)
    variable x1 = ox + c["x"]
    variable y1 = oy + TITULO_ALTO + c["y"]
    variable x2 = x1 + c["ancho"]
    variable y2 = y1 + c["alto"]
    variable borde = "#c8c8c8"
    si c["nombre"] == seleccion
        borde = "rojo"
    fin
    variable tipo = c["tipo"]
    variable medio = y1 + (c["alto"] / 2) - 5
    si tipo == "boton"
        qt.lienzo_rectangulo_redondo(tela_diseno, x1, y1, x2, y2, 4, "#e8e8e8", "#8a8a8a", 1)
        variable tx = x1 + (c["ancho"] - longitud(c["texto"]) * 6) / 2
        si tx < x1 + 4
            tx = x1 + 4
        fin
        qt.lienzo_texto(tela_diseno, tx, medio, c["texto"], "negro", 10)
    sino si tipo == "etiqueta"
        qt.lienzo_texto(tela_diseno, x1 + 2, medio, c["texto"], "negro", 10)
    sino si tipo == "campo"
        qt.lienzo_rectangulo_redondo(tela_diseno, x1, y1, x2, y2, 2, "blanco", "#7a7a7a", 1)
        qt.lienzo_texto(tela_diseno, x1 + 6, medio, c["texto"], "#9e9e9e", 10)
    sino si tipo == "area"
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y2, "blanco", "gris", 1)
        variable yy = y1 + 14
        mientras yy < y2 - 4
            qt.lienzo_linea(tela_diseno, x1 + 5, yy, x2 - 5, yy, "gris_claro", 1)
            yy = yy + 10
        fin
    sino si tipo == "lista"
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y2, "blanco", "gris", 1)
        variable yy = y1 + 14
        mientras yy < y2 - 4
            qt.lienzo_rectangulo(tela_diseno, x1 + 6, yy - 2, x1 + 10, yy + 2, "azul", "azul", 1)
            qt.lienzo_linea(tela_diseno, x1 + 16, yy, x2 - 6, yy, "gris_claro", 1)
            yy = yy + 13
        fin
    sino si tipo == "casilla"
        qt.lienzo_rectangulo(tela_diseno, x1, medio - 7, x1 + 14, medio + 7, "blanco", "gris", 1)
        qt.lienzo_linea(tela_diseno, x1 + 3, medio, x1 + 6, medio + 4, "verde", 2)
        qt.lienzo_linea(tela_diseno, x1 + 6, medio + 4, x1 + 11, medio - 5, "verde", 2)
        qt.lienzo_texto(tela_diseno, x1 + 18, medio, c["texto"], "negro", 10)
    sino si tipo == "desplegable"
        qt.lienzo_rectangulo_redondo(tela_diseno, x1, y1, x2, y2, 2, "blanco", "#7a7a7a", 1)
        qt.lienzo_texto(tela_diseno, x1 + 6, medio, c["texto"], "#9e9e9e", 10)
        qt.lienzo_rectangulo_redondo(tela_diseno, x2 - 18, y1 + 1, x2 - 1, y2 - 1, 2, "#f0f0f0", "#7a7a7a", 1)
        qt.lienzo_linea(tela_diseno, x2 - 13, medio - 2, x2 - 9, medio + 2, "negro", 2)
        qt.lienzo_linea(tela_diseno, x2 - 9, medio + 2, x2 - 5, medio - 2, "negro", 2)
    sino si tipo == "barra"
        qt.lienzo_rectangulo(tela_diseno, x1, medio - 4, x2, medio + 4, "blanco", "gris", 1)
        qt.lienzo_rectangulo(tela_diseno, x1 + 1, medio - 3, x1 + (c["ancho"] * 0.6), medio + 3, "verde", "verde", 1)
    sino si tipo == "escala"
        qt.lienzo_linea(tela_diseno, x1, medio, x2, medio, "gris", 3)
        qt.lienzo_rectangulo(tela_diseno, x1 + (c["ancho"] * 0.3), medio - 7, x1 + (c["ancho"] * 0.3) + 14, medio + 7, "azul", "azul", 1)
    sino si tipo == "lienzo"
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y2, "blanco", "gris", 1)
        qt.lienzo_linea(tela_diseno, x1 + 6, y2 - 10, x1 + (c["ancho"] * 0.35), y1 + (c["alto"] * 0.5), "azul", 2)
        qt.lienzo_linea(tela_diseno, x1 + (c["ancho"] * 0.35), y1 + (c["alto"] * 0.5), x1 + (c["ancho"] * 0.6), y1 + (c["alto"] * 0.7), "azul", 2)
        qt.lienzo_linea(tela_diseno, x1 + (c["ancho"] * 0.6), y1 + (c["alto"] * 0.7), x2 - 6, y1 + 8, "azul", 2)
    sino si tipo == "pestanas"
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y2, "blanco", "gris", 1)
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x1 + 52, y1 + 15, "azul", "azul", 1)
        qt.lienzo_rectangulo(tela_diseno, x1 + 52, y1, x1 + 104, y1 + 15, "gris_claro", "gris", 1)
        qt.lienzo_linea(tela_diseno, x1, y1 + 15, x2, y1 + 15, "gris", 1)
    sino si tipo == "marco"
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y2, "blanco", "gris", 1)
        qt.lienzo_texto(tela_diseno, x1 + 4, y1 + 11, c["texto"], "negro", 9)
    sino si tipo == "panel"
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y2, "blanco", "gris", 1)
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y1 + 14, "gris_claro", "gris", 1)
    sino si tipo == "radio"
        qt.lienzo_rectangulo(tela_diseno, x1, medio - 7, x1 + 14, medio + 7, "blanco", "gris", 1)
        qt.lienzo_ovalo(tela_diseno, x1 + 4, medio - 3, x1 + 10, medio + 3, "azul", "azul", 1)
        qt.lienzo_texto(tela_diseno, x1 + 18, medio, c["texto"], "negro", 10)
    sino si tipo == "tabla"
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y2, "blanco", "#9e9e9e", 1)
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y1 + 18, "#1976d2", "#1976d2", 1)
        variable titulos = ["Columna 1", "Columna 2", "Columna 3"]
        si c.tiene("titulos") y longitud(c["titulos"]) > 0
            titulos = c["titulos"]
        fin
        variable nc = longitud(titulos)
        variable ac = c["ancho"] / nc
        variable k = 0
        mientras k < nc
            qt.lienzo_texto(tela_diseno, x1 + k * ac + 4, y1 + 13, titulos[k], "blanco", 9)
            si k > 0
                qt.lienzo_linea(tela_diseno, x1 + k * ac, y1, x1 + k * ac, y2, "#c8c8c8", 1)
            fin
            k = k + 1
        fin
        variable yy = y1 + 18
        variable fila = 0
        mientras yy < y2
            si fila mod 2 == 1
                qt.lienzo_rectangulo(tela_diseno, x1 + 1, yy, x2 - 1, yy + 14, "#f0f4f8", "#f0f4f8", 1)
            fin
            qt.lienzo_linea(tela_diseno, x1, yy, x2, yy, "#d8d8d8", 1)
            yy = yy + 14
            fila = fila + 1
        fin
    sino si tipo == "arbol"
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y2, "blanco", "gris", 1)
        variable yy = y1 + 12
        mientras yy < y2 - 4
            qt.lienzo_linea(tela_diseno, x1 + 8, yy, x1 + 14, yy, "azul", 2)
            qt.lienzo_linea(tela_diseno, x1 + 14, yy, x2 - 8, yy, "gris_claro", 1)
            yy = yy + 14
        fin
    sino si tipo == "reporte"
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y2, "blanco", "#9e9e9e", 1)
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y1 + 18, "#1976d2", "#1976d2", 1)
        qt.lienzo_texto(tela_diseno, x1 + 8, y1 + 13, "Reporte", "blanco", 10)
        variable vin = "Sin vinculo"
        si c.tiene("tabla_bd")
            vin = "Tabla: " + c["tabla_bd"]
        fin
        qt.lienzo_texto(tela_diseno, x1 + 8, y1 + 38, vin, "#17a2b8", 9)
    sino si tipo == "reporte_titulo"
        qt.lienzo_rectangulo_redondo(tela_diseno, x1, y1, x2, y2, 4, "blanco", "#2e7d32", 1)
        qt.lienzo_texto(tela_diseno, x1 + 6, y1 + 14, c["texto"], "#2e7d32", 16)
    sino si tipo == "reporte_subtitulo"
        qt.lienzo_rectangulo_redondo(tela_diseno, x1, y1, x2, y2, 4, "blanco", "#1565c0", 1)
        qt.lienzo_texto(tela_diseno, x1 + 6, y1 + 14, c["texto"], "#1565c0", 13)
    sino si tipo == "reporte_tabla"
        variable nc = longitud(c["columnas"]) + 1
        variable ac = c["ancho"] / nc
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y2, "blanco", "#9e9e9e", 1)
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y1 + 24, "#1976d2", "#1976d2", 1)
        variable titulos = ["Registro"]
        si c.tiene("columnas")
            titulos = c["columnas"]
        fin
        variable k = 0
        mientras k < nc
            qt.lienzo_texto(tela_diseno, x1 + k * ac + 4, y1 + 16, titulos[k], "blanco", 9)
            si k > 0
                qt.lienzo_linea(tela_diseno, x1 + k * ac, y1, x1 + k * ac, y2, "#c8c8c8", 1)
            fin
            k = k + 1
        fin
        variable yy = y1 + 24
        variable fila = 0
        variable max_filas = 8
        si c.tiene("filas")
            max_filas = min(longitud(c["filas"]), 8)
        fin
        mientras fila < max_filas
            si fila mod 2 == 1
                qt.lienzo_rectangulo(tela_diseno, x1 + 1, yy, x2 - 1, yy + 20, "#f0f4f8", "#f0f4f8", 1)
            fin
            qt.lienzo_texto(tela_diseno, x1 + 4, yy + 12, fila + 1, "#888888", 8)
            variable col = 0
            mientras col < nc
                variable txt = ""
                si col == 0
                    txt = fila + 1
                sino si c.tiene("filas") y longitud(c["filas"]) > fila
                    si col < longitud(c["filas"][fila])
                        txt = c["filas"][fila][col - 1]
                    fin
                fin
                qt.lienzo_texto(tela_diseno, x1 + col * ac + 4, yy + 12, txt, "#444444", 8)
                col = col + 1
            fin
            qt.lienzo_linea(tela_diseno, x1, yy, x2, yy, "#d8d8d8", 1)
            yy = yy + 20
            fila = fila + 1
        fin
        si longitud(c["filas"]) > max_filas
            qt.lienzo_texto(tela_diseno, x1 + 4, yy + 12, "..." + longitud(c["filas"]) - max_filas + 1 + " filas mas", "#aaa", 8)
        fin
    sino si tipo == "reporte_pie"
        qt.lienzo_rectangulo_redondo(tela_diseno, x1, y1, x2, y2, 4, "blanco", "#6d4c41", 1)
        qt.lienzo_texto(tela_diseno, x1 + 6, y1 + 14, c["texto"], "#6d4c41", 11)
    sino si tipo == "imagen"
        qt.lienzo_rectangulo(tela_diseno, x1, y1, x2, y2, "blanco", "gris", 1)
        qt.lienzo_linea(tela_diseno, x1 + 8, y2 - 12, x1 + (c["ancho"] * 0.4), y1 + (c["alto"] * 0.4), "verde", 2)
        qt.lienzo_linea(tela_diseno, x1 + (c["ancho"] * 0.4), y1 + (c["alto"] * 0.4), x2 - 8, y2 - 12, "verde", 2)
        qt.lienzo_ovalo(tela_diseno, x1 + 11, y1 + 11, x1 + 21, y1 + 21, "azul", "azul", 1)
    sino si tipo == "separador"
        qt.lienzo_linea(tela_diseno, x1, medio, x2, medio, "gris", 2)
    fin
    variable tx_nombre = x1 + entero((c["ancho"] - longitud(c["nombre"]) * 5) / 2)
    si tx_nombre < x1
        tx_nombre = x1
    fin
    si c["alto"] >= 14
        qt.lienzo_texto(tela_diseno, tx_nombre, y1 - 12, c["nombre"], "#0d47a1", 9)
    sino
        qt.lienzo_texto(tela_diseno, tx_nombre, y1 - 12, c["nombre"], "#0d47a1", 9)
    fin
fin

# ==================================================================
# Seleccion y propiedades
# ==================================================================
funcion actualizar_propiedades()
    variable c = control_por_nombre(seleccion)
    si c == nulo
        qt.establecer(p_nombre, "")
        qt.establecer(p_texto, "")
        qt.establecer(p_x, "")
        qt.establecer(p_y, "")
        qt.establecer(p_ancho, "")
        qt.establecer(p_alto, "")
        qt.establecer(area_evento, "")
        qt.control_visible(p_extra, falso)
        qt.control_visible(e_columnas, falso)
        qt.control_visible(p_columnas, falso)
        qt.control_visible(e_elementos, falso)
        qt.control_visible(p_elementos, falso)
        qt.control_visible(b_vincular, falso)
        qt.control_visible(p_vinculo, falso)
        retornar nulo
    fin
    qt.establecer(p_nombre, c["nombre"])
    qt.establecer(p_texto, c["texto"])
    qt.establecer(p_x, texto(c["x"]))
    qt.establecer(p_y, texto(c["y"]))
    qt.establecer(p_ancho, texto(c["ancho"]))
    qt.establecer(p_alto, texto(c["alto"]))
    qt.establecer(area_evento, c["codigo"]["clic"])
    variable tipo = c["tipo"]
    variable es_tabla = tipo == "tabla"
    variable es_lista = tipo == "desplegable" o tipo == "lista"
    qt.control_visible(p_extra, es_tabla o es_lista o tipo == "reporte")
    qt.control_visible(e_columnas, es_tabla)
    qt.control_visible(p_columnas, es_tabla)
    qt.control_visible(e_elementos, es_lista)
    qt.control_visible(p_elementos, es_lista)
    qt.control_visible(b_vincular, es_tabla o es_lista o tipo == "reporte")
    qt.control_visible(p_vinculo, es_tabla o es_lista o tipo == "reporte")
    qt.control_visible(b_editar_tabla, es_tabla)
    si es_tabla
        qt.establecer(p_extra, "Tabla: columnas y vinculo a base de datos")
        variable tits = []
        si c.tiene("titulos")
            tits = c["titulos"]
        fin
        qt.establecer(p_columnas, tits.unir(", "))
        variable vin = "Sin vinculo"
        si c.tiene("conexion") y c["conexion"] != ""
            vin = c["conexion"]
            si c.tiene("tabla_bd")
                vin = vin + " : " + c["tabla_bd"]
            fin
        fin
        qt.establecer(p_vinculo, vin)
    fin
    si es_lista
        qt.establecer(p_extra, "Elementos (uno por linea) o vinculo a base de datos")
        variable elems = []
        si c.tiene("elementos")
            elems = c["elementos"]
        fin
        qt.establecer(p_elementos, elems.unir("\n"))
        variable vin_l = "Sin vinculo"
        si c.tiene("conexion") y c["conexion"] != ""
            vin_l = c["conexion"]
            si c.tiene("tabla_bd")
                vin_l = vin_l + " : " + c["tabla_bd"]
            fin
            si c.tiene("columnas_bd")
                vin_l = vin_l + " (" + c["columnas_bd"].unir(", ") + ")"
            fin
        fin
        qt.establecer(p_vinculo, vin_l)
    fin
    si tipo == "reporte"
        qt.establecer(p_extra, "Reporte: titulo, base de datos y tabla vinculadas")
        variable vin = "Sin vinculo"
        si c.tiene("conexion") y c["conexion"] != ""
            vin = c["conexion"]
            si c.tiene("tabla_bd")
                vin = vin + " : " + c["tabla_bd"]
            fin
        fin
        qt.establecer(p_vinculo, vin)
    fin
fin

# ---- pestana Reporte: actualizacion de propiedades ----
funcion actualizar_propiedades_reporte()
    variable c = control_por_nombre(seleccion)
    si c == nulo
        qt.establecer(p_nombre_reporte, "")
        qt.establecer(p_texto_reporte, "")
        qt.establecer(p_x_reporte, "")
        qt.establecer(p_y_reporte, "")
        qt.establecer(p_ancho_reporte, "")
        qt.establecer(p_alto_reporte, "")
        qt.control_visible(panel_reporte, falso)
        qt.control_visible(preview_titulo, falso)
        qt.control_visible(area_preview, falso)
        qt.control_visible(b_vincular_reporte, falso)
        qt.control_visible(p_vinculo_reporte, falso)
        qt.control_visible(b_editar_tabla_reporte, falso)
        retornar nulo
    fin
    qt.establecer(p_nombre_reporte, c["nombre"])
    qt.establecer(p_texto_reporte, c["texto"])
    qt.establecer(p_x_reporte, texto(c["x"]))
    qt.establecer(p_y_reporte, texto(c["y"]))
    qt.establecer(p_ancho_reporte, texto(c["ancho"]))
    qt.establecer(p_alto_reporte, texto(c["alto"]))
    qt.control_visible(panel_reporte, verdadero)
    qt.control_visible(preview_titulo, verdadero)
    qt.control_visible(area_preview, verdadero)
    qt.control_visible(b_vincular_reporte, verdadero)
    qt.control_visible(p_vinculo_reporte, verdadero)
    qt.control_visible(b_editar_tabla_reporte, verdadero)
    variable tipo = c["tipo"]
    si tipo == "reporte_tabla"
        variable col = c["columnas"].unir(", ")
        qt.establecer(p_columnas_reporte, col)
    sino
        qt.establecer(p_columnas_reporte, "")
    fin
    variable vin = "Sin vinculo"
    si c.tiene("conexion") y c["conexion"] != ""
        vin = c["conexion"]
        si c.tiene("tabla_bd")
            vin = vin + " : " + c["tabla_bd"]
        fin
    fin
    qt.establecer(p_vinculo_reporte, vin)
    actualizar_preview()
fin

funcion abrir_pestana_reporte(nombre)
    variable indice = indice_pestana(nombre)
    si indice >= 0
        qt.pestana_elegir(cuaderno_docs, indice + 1)
        retornar nulo
    fin
    variable c = control_por_nombre(nombre)
    si c == nulo
        retornar nulo
    fin
    variable indice_panel = indice_pestana("Reporte")
    si indice_panel < 0
        actualizar_propiedades()
        retornar nulo
    fin
    variable pagina = qt.pestana(cuaderno_docs, c["tipo"] + " - " + c["nombre"])
    variable geo = qt.geometria(cuaderno_docs)
    variable b_guardar = qt.boton(pagina, "Guardar", funcion()
        guardar_pestana_por_indice(qt.cuaderno_actual(cuaderno_docs) - 1)
        consola("Codigo guardado")
    fin)
    qt.colocar(b_guardar, 10, 8)
    qt.dimensionar(b_guardar, 110, 28)
    variable b_cerrar = qt.boton(pagina, "Cerrar pestana", funcion() cerrar_pestana_activa() fin)
    qt.colocar(b_cerrar, 130, 8)
    qt.dimensionar(b_cerrar, 130, 28)
    variable area = qt.area_texto(pagina, 30, c["codigo"]["clic"])
    qt.colocar(area, 10, 44)
    qt.dimensionar(area, geo[2] - 20, geo[3] - 70)
    nombre_pestana = c["nombre"]
    qt.menu_contextual(area, [["Insertar funcion de ejemplo...", funcion()
        abrir_catalogo(area)
    fin]])
    nombres_pestanas.agregar(nombre_pestana)
    areas_pestanas.agregar(area)
    paginas_pestanas.agregar(pagina)
    es_ventana_pestanas.agregar(falso)
    qt.pestana_elegir(cuaderno_docs, longitud(nombres_pestanas))
fin

funcion actualizar_preview()
    variable c = control_por_nombre(seleccion)
    si c == nulo o c["tipo"] != "reporte_tabla"
        qt.establecer(area_preview, "Selecciona una tabla de reporte")
        retornar nulo
    fin
    si c.tiene("filas") y longitud(c["filas"]) > 0
        variable salida = ""
        para cada fila en c["filas"]
            salida = salida + fila.unir(" | ") + "\n"
        fin
        qt.establecer(area_preview, salida)
    sino
        qt.establecer(area_preview, "Sin datos de la tabla vinculada (ejecuta la app para cargar)")
    fin
fin

funcion seleccionar(c)
    si c == nulo
        seleccion = nulo
    sino
        seleccion = c["nombre"]
    fin
    actualizar_propiedades()
    dibujar()
    actualizar_arbol()
fin

funcion indice_control(nombre)
    variable i = 0
    mientras i < longitud(controles)
        si controles[i]["nombre"] == nombre
            retornar i
        fin
        i = i + 1
    fin
    retornar -1
fin

funcion actualizar_arbol()
    protegido = verdadero
    qt.arbol_limpiar(arbol_explorador)
    iid_ventanas = {}
    iid_controles = {}
    nombres_iid = {}
    variable sol = qt.arbol_agregar_id(arbol_explorador, "",
                                    "Solucion '" + solucion_nombre + "'")
    variable i = 0
    mientras i < longitud(ventanas)
        variable v = ventanas[i]
        variable nodo_v = qt.arbol_agregar_id(arbol_explorador, sol,
                                           v["nombre"] + " (" + v["titulo"] + ")")
        iid_ventanas[v["nombre"]] = nodo_v
        variable j = 0
        mientras j < longitud(v["controles"])
            variable c = v["controles"][j]
            variable iid_c = qt.arbol_agregar_id(arbol_explorador, nodo_v, c["nombre"])
            iid_controles[c["nombre"]] = iid_c
            nombres_iid[iid_c] = c["nombre"]
            j = j + 1
        fin
        i = i + 1
    fin
    qt.arbol_agregar_id(arbol_explorador, sol, "Codigo generado")
    qt.arbol_expander(arbol_explorador)
    variable nodo = nulo
    si seleccion != nulo y seleccion en iid_controles
        nodo = iid_controles[seleccion]
    fin
    si nodo == nulo
        variable v = ventana_actual()
        si v != nulo y v["nombre"] en iid_ventanas
            nodo = iid_ventanas[v["nombre"]]
        fin
    fin
    si nodo != nulo
        ultimo_iid = nodo
        qt.arbol_elegir(arbol_explorador, nodo)
    fin
    protegido = falso
fin

funcion al_seleccionar_explorador()
    si protegido
        retornar nulo
    fin
    variable iid = qt.arbol_seleccion(arbol_explorador)
    si iid == "" o iid == ultimo_iid
        retornar nulo
    fin
    ultimo_iid = iid
    variable i = 0
    mientras i < longitud(ventanas)
        si iid_ventanas[ventanas[i]["nombre"]] == iid
            seleccion_es_ventana = verdadero
            activar_ventana(ventanas[i]["nombre"])
            retornar nulo
        fin
        i = i + 1
    fin
    seleccion_es_ventana = falso
    variable nombre = nulo
    si iid en nombres_iid
        nombre = nombres_iid[iid]
    fin
    si nombre != nulo
        variable c = control_por_nombre(nombre)
        si c != nulo
            seleccionar(c)
        fin
    fin
fin

funcion al_seleccionar_herramienta()
    si protegido
        retornar nulo
    fin
    variable texto = qt.arbol_texto_seleccion(arbol_herramientas)
    si texto en TIPOS
        anadir(TIPOS[texto])
    fin
fin

funcion seleccionar_de_arbol()
    variable i = qt.lista_indice(lista_componentes)
    si i >= 0 y i < longitud(controles)
        seleccionar(controles[i])
    fin
fin

# ==================================================================
# Catalogo de funciones de ejemplo (clic derecho en el codigo)
# ==================================================================
funcion lista_snippets()
    retornar [
        {"nombre": "Cerrar esta ventana", "desc": "Cierra la ventana actual.",
"codigo": "qt.ventana_cerrar(app)"},
        {"nombre": "Abrir otra ventana", "desc": "Crea y muestra una ventana secundaria con un boton para cerrarla.",
"codigo": "variable v2 = qt.ventana_secundaria('Nueva ventana', 360, 220, app)\nvariable e2 = qt.etiqueta(v2, 'Contenido de la nueva ventana')\nqt.colocar(e2, 20, 20)\nvariable b2 = qt.boton(v2, 'Cerrar', funcion()\n    qt.ventana_cerrar(v2)\nfin)\nqt.colocar(b2, 20, 60)\nqt.dimensionar(b2, 120, 30)\nqt.ventana_mostrar(v2)"},
        {"nombre": "Mostrar un mensaje", "desc": "Dialogo con un texto.",
"codigo": "qt.mensaje(app, 'Titulo', 'Texto del mensaje')"},
        {"nombre": "Preguntar si o no", "desc": "Dialogo de confirmacion con dos ramas.",
"codigo": "si qt.preguntar(app, 'Confirmar', 'Esta seguro')\n    # hacer algo si responde si\nsino\n    # hacer algo si responde no\nfin"},
        {"nombre": "Leer un campo de texto", "desc": "Guarda lo escrito en un campo en una variable.",
"codigo": "variable valor = qt.texto_de(campo2)"},
        {"nombre": "Escribir en un campo", "desc": "Cambia el texto de un campo o etiqueta.",
"codigo": "qt.establecer(campo2, 'nuevo texto')"},
        {"nombre": "Validar campo vacio", "desc": "Avisa y se sale si el campo esta vacio.",
"codigo": "si qt.texto_de(campo2) == ''\n    qt.mensaje(app, 'Falta un dato', 'Complete el campo antes de continuar')\n    retornar nulo\nfin"},
        {"nombre": "Cargar tabla desde base de datos", "desc": "Llena el objeto tabla con una tabla SQLite.",
"codigo": "qt.tabla_vincular(tabla3, 'datos.db', 'nombre_tabla')"},
        {"nombre": "Guardar registro (INSERT)", "desc": "Inserta los valores de dos campos en una base de datos.",
"codigo": "bd.ejecutar_sql(conn, 'INSERT INTO nombre_tabla (col1, col2) VALUES (?, ?)', [qt.texto_de(campo2), qt.texto_de(campo4)])"},
        {"nombre": "Eliminar fila seleccionada", "desc": "Borra de la base la fila seleccionada en la tabla.",
"codigo": "variable fila = qt.tabla_fila_actual(tabla3)\nsi fila >= 0\n    variable id = qt.tabla_celda(tabla3, fila, 0)\n    bd.ejecutar_sql(conn, 'DELETE FROM nombre_tabla WHERE id = ?', [numero(id)])\n    qt.tabla_vincular(tabla3, 'datos.db', 'nombre_tabla')\nfin"},
        {"nombre": "Filtrar tabla por texto", "desc": "Consulta con LIKE y rellena la tabla con el resultado.",
"codigo": "variable filtro = qt.texto_de(campo2)\nqt.tabla_limpiar(tabla3)\npara cada fila en bd.consultar(conn, 'SELECT * FROM nombre_tabla WHERE col1 LIKE ?', ['%' + filtro + '%'])\n    qt.tabla_agregar(tabla3, [texto(fila['id']), fila['col1']])\nfin"},
        {"nombre": "Llenar desplegable desde base de datos", "desc": "Carga valores distintos de una columna (o varias unidas).",
"codigo": "qt.lista_vincular(desplegable4, 'datos.db', 'nombre_tabla', 'col1')"},
        {"nombre": "Recorrer filas de la tabla", "desc": "Lee cada fila del objeto tabla.",
"codigo": "variable i = 0\nmientras i < qt.tabla_contar_filas(tabla3)\n    variable celda = qt.tabla_celda(tabla3, i, 0)\n    imprimir(celda)\n    i = i + 1\nfin"},
        {"nombre": "Conectar base de datos", "desc": "Abre (o crea) un archivo SQLite.",
"codigo": "variable conn = bd.conectar('datos.db')"},
        {"nombre": "Crear tabla SQL", "desc": "Crea una tabla con id automatico si no existe.",
"codigo": "bd.ejecutar_sql(conn, 'CREATE TABLE IF NOT EXISTS nombre_tabla (id INTEGER PRIMARY KEY, col1 TEXT, col2 REAL)')"},
        {"nombre": "Consulta SQL con parametros", "desc": "SELECT seguro con valores aparte.",
"codigo": "para cada fila en bd.consultar(conn, 'SELECT * FROM nombre_tabla WHERE col1 = ?', ['valor'])\n    imprimir(texto(fila))\nfin"},
        {"nombre": "Guardar datos en JSON", "desc": "Escribe una lista o diccionario en un archivo.",
"codigo": "escribir_archivo('datos.json', json_codificar(datos))"},
        {"nombre": "Leer datos JSON", "desc": "Carga datos desde un archivo JSON.",
"codigo": "variable datos = json_decodificar(leer_archivo('datos.json'))"},
        {"nombre": "Temporizador", "desc": "Ejecuta algo despues de N milisegundos.",
"codigo": "qt.temporizador(app, 2000, funcion()\n    # algo que pasa a los 2 segundos\nfin, falso)"},
        {"nombre": "Salir de la aplicacion", "desc": "Termina el programa.",
"codigo": "salir()"},
    ]
fin

funcion abrir_catalogo(area)
    area_destino_catalogo = area
    variable snippets = lista_snippets()
    variable d = qt.dialogo("Funciones de ejemplo", 560, 460)
    variable e = qt.etiqueta(d, "Seleccione una funcion para insertarla en el codigo:")
    qt.colocar(e, 12, 12)
    variable lst = qt.lista(d)
    qt.colocar(lst, 12, 38)
    qt.dimensionar(lst, 250, 330)
    para cada s en snippets
        qt.lista_agregar(lst, s["nombre"])
    fin
    variable desc = qt.zona_txt(d, 12, "", verdadero)
    qt.colocar(desc, 276, 38)
    qt.dimensionar(desc, 266, 330)
    qt.lista_evento(lst, funcion()
        variable i = qt.lista_indice(lst)
        si i >= 0 y i < longitud(snippets)
            qt.establecer(desc, snippets[i]["desc"] + "\n\n" + snippets[i]["codigo"])
        fin
    fin)
    qt.lista_seleccionar(lst, 0)
    variable b_ins = qt.boton(d, "Insertar", funcion()
        variable i = qt.lista_indice(lst)
        si i >= 0 y i < longitud(snippets)
            qt.insertar_codigo(area_destino_catalogo, snippets[i]["codigo"] + "\n")
            consola("Funcion insertada: " + snippets[i]["nombre"])
        fin
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_ins, 12, 384)
    qt.dimensionar(b_ins, 120, 32)
    variable b_can = qt.boton(d, "Cancelar", funcion()
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_can, 144, 384)
    qt.dimensionar(b_can, 120, 32)
    qt.ejecutar(d)
fin

# ==================================================================
# Editor del objeto tabla (columnas, tipos y filas de ejemplo)
# ==================================================================
funcion guardar_edicion_tabla()
    variable c = control_por_nombre(seleccion)
    si c == nulo
        retornar nulo
    fin
    variable nuevos_t = []
    variable nuevos_c = []
    variable nuevos_tipos = []
    variable i = 0
    mientras i < qt.tabla_contar_filas(ed_columnas)
        variable nom = qt.tabla_celda(ed_columnas, i, 0)
        nuevos_t.agregar(nom)
        nuevos_c.agregar(sanitizar(nom))
        nuevos_tipos.agregar(qt.tabla_celda(ed_columnas, i, 1))
        i = i + 1
    fin
    c["titulos"] = nuevos_t
    c["columnas"] = nuevos_c
    c["tipos"] = nuevos_tipos
    variable nuevas_filas = []
    i = 0
    mientras i < qt.tabla_contar_filas(ed_filas)
        variable fila = []
        variable j = 0
        mientras j < qt.tabla_contar_columnas(ed_filas)
            fila.agregar(qt.tabla_celda(ed_filas, i, j))
            j = j + 1
        fin
        nuevas_filas.agregar(fila)
        i = i + 1
    fin
    c["filas"] = nuevas_filas
    actualizar_propiedades()
    dibujar()
    consola("Objeto tabla actualizado: " + texto(longitud(nuevos_t)) + " columnas, " + texto(longitud(nuevas_filas)) + " filas")
fin

funcion editar_tabla_objeto()
    variable c = control_por_nombre(seleccion)
    si c == nulo o c["tipo"] != "tabla"
        qt.aviso(app, "Tabla", "Selecciona una tabla del disenio")
        retornar nulo
    fin
    variable d = qt.dialogo("Editar objeto tabla: " + c["nombre"], 680, 600)
    variable e1 = qt.etiqueta(d, "Columnas del objeto (edita nombre y tipo: TEXT, INTEGER, REAL):")
    qt.colocar(e1, 12, 12)
    ed_columnas = qt.tabla(d, ["Nombre", "Tipo"])
    qt.colocar(ed_columnas, 12, 36)
    qt.dimensionar(ed_columnas, 640, 150)
    variable tits = []
    variable tipos = []
    si c.tiene("titulos")
        tits = c["titulos"]
    fin
    si c.tiene("tipos")
        tipos = c["tipos"]
    fin
    variable c_idx = 0
    mientras c_idx < longitud(tits)
        variable tipo = "TEXT"
        si c_idx < longitud(tipos)
            tipo = tipos[c_idx]
        fin
        qt.tabla_agregar(ed_columnas, [tits[c_idx], tipo])
        c_idx = c_idx + 1
    fin
    variable b_addcol = qt.boton(d, "Anadir columna", funcion()
        qt.tabla_agregar(ed_columnas, ["columna" + texto(qt.tabla_contar_filas(ed_columnas) + 1), "TEXT"])
    fin)
    qt.colocar(b_addcol, 12, 194)
    qt.dimensionar(b_addcol, 140, 28)
    variable b_delcol = qt.boton(d, "Quitar columna", funcion()
        variable i = qt.tabla_fila_actual(ed_columnas)
        si i >= 0
            qt.tabla_quitar_fila(ed_columnas, i)
        fin
    fin)
    qt.colocar(b_delcol, 162, 194)
    qt.dimensionar(b_delcol, 140, 28)

    variable e2 = qt.etiqueta(d, "Filas de ejemplo (datos que vera la tabla al iniciar la app):")
    qt.colocar(e2, 12, 234)
    ed_filas = qt.tabla(d, tits)
    qt.colocar(ed_filas, 12, 258)
    qt.dimensionar(ed_filas, 640, 200)
    si c.tiene("filas")
        para cada fila en c["filas"]
            qt.tabla_agregar(ed_filas, fila)
        fin
    fin
    variable b_addfila = qt.boton(d, "Anadir fila", funcion()
        variable vacios = []
        variable j = 0
        mientras j < qt.tabla_contar_columnas(ed_filas)
            vacios.agregar("")
            j = j + 1
        fin
        qt.tabla_agregar(ed_filas, vacios)
    fin)
    qt.colocar(b_addfila, 12, 466)
    qt.dimensionar(b_addfila, 140, 28)
    variable b_delfila = qt.boton(d, "Quitar fila", funcion()
        variable i = qt.tabla_fila_actual(ed_filas)
        si i >= 0
            qt.tabla_quitar_fila(ed_filas, i)
        fin
    fin)
    qt.colocar(b_delfila, 162, 466)
    qt.dimensionar(b_delfila, 140, 28)

    variable b_guardar = qt.boton(d, "Guardar", funcion()
        guardar_edicion_tabla()
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_guardar, 380, 520)
    qt.dimensionar(b_guardar, 130, 32)
    variable b_cancelar = qt.boton(d, "Cancelar", funcion()
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_cancelar, 522, 520)
    qt.dimensionar(b_cancelar, 130, 32)
    qt.ejecutar(d)
fin

# ==================================================================
# Vinculo de listas y desplegables a columnas de la base de datos
# ==================================================================
funcion vincular_lista_bd()
    variable c = control_por_nombre(seleccion)
    si c == nulo
        retornar nulo
    fin
    si bd_conn == nulo
        variable ruta = qt.pedir_archivo(app, "Abrir base de datos para vincular")
        si ruta == "" o ruta == nulo
            retornar nulo
        fin
        bd_ruta = ruta
        intentar
            bd_conn = bd.conectar(ruta)
        atrapar e
            qt.aviso(app, "Vincular", "No se pudo abrir la base de datos: " + texto(e))
            retornar nulo
        fin
    fin
    variable tablas = bd.tablas(bd_conn)
    si longitud(tablas) == 0
        qt.aviso(app, "Vincular", "La base de datos no tiene tablas")
        retornar nulo
    fin
    vl_cols_elegidas = []
    variable d = qt.dialogo("Vincular lista a base de datos", 620, 440)
    variable e1 = qt.etiqueta(d, "Tabla:")
    qt.colocar(e1, 12, 12)
    variable lst_tablas = qt.lista(d)
    qt.colocar(lst_tablas, 12, 34)
    qt.dimensionar(lst_tablas, 200, 280)
    para cada t en tablas
        qt.lista_agregar(lst_tablas, t)
    fin
    variable e2 = qt.etiqueta(d, "Columnas (elige y anade una o varias):")
    qt.colocar(e2, 228, 12)
    variable lst_cols = qt.lista(d)
    qt.colocar(lst_cols, 228, 34)
    qt.dimensionar(lst_cols, 180, 280)
    variable e3 = qt.etiqueta(d, "Elegidas:")
    qt.colocar(e3, 424, 12)
    variable lst_elegidas = qt.lista(d)
    qt.colocar(lst_elegidas, 424, 34)
    qt.dimensionar(lst_elegidas, 180, 280)
    qt.lista_evento(lst_tablas, funcion()
        variable i = qt.lista_indice(lst_tablas)
        si i >= 0 y i < longitud(tablas)
            qt.lista_vaciar(lst_cols)
            para cada col en bd.columnas(bd_conn, tablas[i])
                qt.lista_agregar(lst_cols, col["nombre"])
            fin
        fin
    fin)
    variable b_add = qt.boton(d, "Anadir columna >>", funcion()
        variable i = qt.lista_indice(lst_cols)
        si i >= 0
            variable nom = qt.lista_texto(lst_cols, i)
            si no (nom en vl_cols_elegidas)
                vl_cols_elegidas.agregar(nom)
                qt.lista_agregar(lst_elegidas, nom)
            fin
        fin
    fin)
    qt.colocar(b_add, 228, 322)
    qt.dimensionar(b_add, 180, 28)
    variable b_ok = qt.boton(d, "Vincular", funcion()
        variable i = qt.lista_indice(lst_tablas)
        si i < 0 o longitud(vl_cols_elegidas) == 0
            qt.aviso(d, "Vincular", "Elige una tabla y al menos una columna")
            retornar nulo
        fin
        c["conexion"] = bd_ruta
        c["tabla_bd"] = tablas[i]
        c["columnas_bd"] = vl_cols_elegidas
        variable v = ventana_actual()
        variable cols_lit = "["
        variable j = 0
        mientras j < longitud(vl_cols_elegidas)
            si j > 0
                cols_lit = cols_lit + ", "
            fin
            cols_lit = cols_lit + texto_comillas(vl_cols_elegidas[j])
            j = j + 1
        fin
        cols_lit = cols_lit + "]"
        variable linea = "qt.lista_vincular(" + c["nombre"] + ", " + texto_comillas(bd_ruta) + ", " + texto_comillas(tablas[i]) + ", " + cols_lit + ")"
        si no (linea en v["codigo_iniciar"])
            si v["codigo_iniciar"] != ""
                v["codigo_iniciar"] = v["codigo_iniciar"] + "\n"
            fin
            v["codigo_iniciar"] = v["codigo_iniciar"] + linea
            qt.establecer(area_iniciar, v["codigo_iniciar"])
        fin
        qt.ventana_cerrar(d)
        actualizar_propiedades()
        consola(c["nombre"] + " vinculado a " + tablas[i] + " (" + vl_cols_elegidas.unir(", ") + ")")
    fin)
    qt.colocar(b_ok, 12, 368)
    qt.dimensionar(b_ok, 130, 32)
    variable b_can = qt.boton(d, "Cancelar", funcion()
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_can, 154, 368)
    qt.dimensionar(b_can, 130, 32)
    qt.lista_seleccionar(lst_tablas, 0)
    qt.ejecutar(d)
fin

funcion vincular_control_bd()
    variable c = control_por_nombre(seleccion)
    si c == nulo o c["tipo"] != "tabla"
        qt.aviso(app, "Vincular", "Selecciona una tabla del disenio")
        retornar nulo
    fin
    si bd_conn == nulo
        variable ruta = qt.pedir_archivo(app, "Abrir base de datos para vincular")
        si ruta == "" o ruta == nulo
            retornar nulo
        fin
        bd_ruta = ruta
        intentar
            bd_conn = bd.conectar(ruta)
        atrapar e
            qt.aviso(app, "Vincular", "No se pudo abrir la base de datos: " + texto(e))
            retornar nulo
        fin
    fin
    variable tablas = bd.tablas(bd_conn)
    si longitud(tablas) == 0
        qt.aviso(app, "Vincular", "La base de datos no tiene tablas. Crea una en el Area de trabajo SQL.")
        retornar nulo
    fin
    tabla_elegida_bd = ""
    variable d = qt.dialogo("Vincular tabla", 380, 320)
    variable e = qt.etiqueta(d, "Tabla de la base de datos:")
    qt.colocar(e, 12, 12)
    variable lst = qt.lista(d)
    qt.colocar(lst, 12, 38)
    qt.dimensionar(lst, 340, 200)
    para cada t en tablas
        qt.lista_agregar(lst, t)
    fin
    qt.lista_seleccionar(lst, 0)
    variable b_ok = qt.boton(d, "Vincular", funcion()
        tabla_elegida_bd = qt.lista_texto(lst, qt.lista_indice(lst))
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_ok, 12, 250)
    qt.dimensionar(b_ok, 120, 30)
    variable b_no = qt.boton(d, "Cancelar", funcion()
        tabla_elegida_bd = ""
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_no, 144, 250)
    qt.dimensionar(b_no, 120, 30)
    qt.ejecutar(d)
    si tabla_elegida_bd == ""
        retornar nulo
    fin
    variable columnas = bd.columnas(bd_conn, tabla_elegida_bd)
    variable noms = []
    para cada col en columnas
        noms.agregar(col["nombre"])
    fin
    c["conexion"] = bd_ruta
    c["tabla_bd"] = tabla_elegida_bd
    c["columnas"] = noms
    c["titulos"] = noms
    variable v = ventana_actual()
    variable linea = "qt.tabla_vincular(" + c["nombre"] + ", " + texto_comillas(bd_ruta) + ", " + texto_comillas(tabla_elegida_bd) + ")"
    si no (linea en v["codigo_iniciar"])
        si v["codigo_iniciar"] != ""
            v["codigo_iniciar"] = v["codigo_iniciar"] + "\n"
        fin
        v["codigo_iniciar"] = v["codigo_iniciar"] + linea
        qt.establecer(area_iniciar, v["codigo_iniciar"])
    fin
    actualizar_propiedades()
    dibujar()
    consola("Tabla " + c["nombre"] + " vinculada a " + tabla_elegida_bd + " (se carga al iniciar)")
fin

funcion vincular_reporte_bd()
    variable c = control_por_nombre(seleccion)
    si c == nulo o c["tipo"] != "reporte"
        qt.aviso(app, "Vincular", "Selecciona un Reporte del disenio")
        retornar nulo
    fin
    si bd_conn == nulo
        variable ruta = qt.pedir_archivo(app, "Abrir base de datos para vincular")
        si ruta == "" o ruta == nulo
            retornar nulo
        fin
        bd_ruta = ruta
        intentar
            bd_conn = bd.conectar(ruta)
        atrapar e
            qt.aviso(app, "Vincular", "No se pudo abrir la base de datos: " + texto(e))
            retornar nulo
        fin
    fin
    variable tablas = bd.tablas(bd_conn)
    si longitud(tablas) == 0
        qt.aviso(app, "Vincular", "La base de datos no tiene tablas")
        retornar nulo
    fin
    variable tabla_elegida_bd = ""
    variable d = qt.dialogo("Vincular reporte", 420, 200)
    variable e = qt.etiqueta(d, "Tabla de la base de datos:")
    qt.colocar(e, 12, 12)
    variable lst = qt.lista(d)
    qt.colocar(lst, 12, 40)
    qt.dimensionar(lst, 380, 100)
    para cada t en tablas
        qt.lista_agregar(lst, t)
    fin
    qt.lista_seleccionar(lst, 0)
    variable b_ok = qt.boton(d, "Vincular", funcion()
        tabla_elegida_bd = qt.lista_texto(lst, qt.lista_indice(lst))
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_ok, 12, 150)
    qt.dimensionar(b_ok, 120, 30)
    variable b_no = qt.boton(d, "Cancelar", funcion()
        tabla_elegida_bd = ""
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_no, 144, 150)
    qt.dimensionar(b_no, 120, 30)
    qt.ejecutar(d)
    si tabla_elegida_bd == ""
        retornar nulo
    fin
    c["conexion"] = bd_ruta
    c["tabla_bd"] = tabla_elegida_bd
    variable v = ventana_actual()
    actualizar_propiedades()
    dibujar()
    consola("Reporte " + c["nombre"] + " vinculado a tabla " + tabla_elegida_bd)
fin

funcion vincular_reporte_tabla_bd()
    variable c = control_por_nombre(seleccion)
    si c == nulo o c["tipo"] != "reporte_tabla"
        qt.aviso(app, "Vincular", "Selecciona una tabla de reporte del disenio")
        retornar nulo
    fin
    si bd_conn == nulo
        variable ruta = qt.pedir_archivo(app, "Abrir base de datos para vincular")
        si ruta == "" o ruta == nulo
            retornar nulo
        fin
        bd_ruta = ruta
        intentar
            bd_conn = bd.conectar(ruta)
        atrapar e
            qt.aviso(app, "Vincular", "No se pudo abrir la base de datos: " + texto(e))
            retornar nulo
        fin
    fin
    variable tablas = bd.tablas(bd_conn)
    si longitud(tablas) == 0
        qt.aviso(app, "Vincular", "La base de datos no tiene tablas")
        retornar nulo
    fin
    variable tabla_elegida_bd = ""
    variable d = qt.dialogo("Vincular tabla a reporte", 420, 200)
    variable e = qt.etiqueta(d, "Tabla de la base de datos:")
    qt.colocar(e, 12, 12)
    variable lst = qt.lista(d)
    qt.colocar(lst, 12, 40)
    qt.dimensionar(lst, 380, 100)
    para cada t en tablas
        qt.lista_agregar(lst, t)
    fin
    qt.lista_seleccionar(lst, 0)
    variable b_ok = qt.boton(d, "Vincular", funcion()
        tabla_elegida_bd = qt.lista_texto(lst, qt.lista_indice(lst))
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_ok, 12, 150)
    qt.dimensionar(b_ok, 120, 30)
    variable b_no = qt.boton(d, "Cancelar", funcion()
        tabla_elegida_bd = ""
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_no, 144, 150)
    qt.dimensionar(b_no, 120, 30)
    qt.ejecutar(d)
    si tabla_elegida_bd == ""
        retornar nulo
    fin
    variable columnas = bd.columnas(bd_conn, tabla_elegida_bd)
    c["conexion"] = bd_ruta
    c["tabla_bd"] = tabla_elegida_bd
    c["columnas"] = []
    variable col_nombres = []
    para cada col en columnas
        c["columnas"].agregar(col["nombre"])
        col_nombres.agregar(col["nombre"])
    fin
    c["titulos"] = col_nombres
    c["filas"] = []
    variable v = ventana_actual()
    variable linea = "qt.tabla_vincular(" + c["nombre"] + ", " + texto_comillas(bd_ruta) + ", " + texto_comillas(tabla_elegida_bd) + ")"
    si no (linea en v["codigo_iniciar"])
        si v["codigo_iniciar"] != ""
            v["codigo_iniciar"] = v["codigo_iniciar"] + "\n"
        fin
        v["codigo_iniciar"] = v["codigo_iniciar"] + linea
        qt.establecer(area_iniciar, v["codigo_iniciar"])
    fin
    actualizar_propiedades()
    actualizar_propiedades_reporte()
    dibujar()
    consola("Tabla de reporte " + c["nombre"] + " vinculada a " + tabla_elegida_bd + " (se carga al iniciar)")
fin

funcion vincular_reporte_titulo_bd()
    variable c = control_por_nombre(seleccion)
    si c == nulo o c["tipo"] != "reporte_titulo"
        qt.aviso(app, "Vincular", "Selecciona un titulo de reporte del disenio")
        retornar nulo
    fin
    variable ruta = qt.pedir_archivo(app, "Abrir base de datos para vincular")
    si ruta == "" o ruta == nulo
        retornar nulo
    fin
    intentar
        bd_conn = bd.conectar(ruta)
    atrapar e
        qt.aviso(app, "Vincular", "No se pudo abrir la base de datos: " + texto(e))
        retornar nulo
    fin
    c["conexion"] = ruta
    c["tabla_bd"] = ""
    actualizar_propiedades_reporte()
    consola("Titulo de reporte " + c["nombre"] + " vinculado a BD")
fin

funcion vincular_reporte_subtitulo_bd()
    variable c = control_por_nombre(seleccion)
    si c == nulo o c["tipo"] != "reporte_subtitulo"
        qt.aviso(app, "Vincular", "Selecciona un subtitulo de reporte del disenio")
        retornar nulo
    fin
    variable ruta = qt.pedir_archivo(app, "Abrir base de datos para vincular")
    si ruta == "" o ruta == nulo
        retornar nulo
    fin
    intentar
        bd_conn = bd.conectar(ruta)
    atrapar e
        qt.aviso(app, "Vincular", "No se pudo abrir la base de datos: " + texto(e))
        retornar nulo
    fin
    c["conexion"] = ruta
    c["tabla_bd"] = ""
    actualizar_propiedades_reporte()
    consola("Subtitulo de reporte " + c["nombre"] + " vinculado a BD")
fin

funcion vincular_reporte_pie_bd()
    variable c = control_por_nombre(seleccion)
    si c == nulo o c["tipo"] != "reporte_pie"
        qt.aviso(app, "Vincular", "Selecciona un pie de pagina de reporte del disenio")
        retornar nulo
    fin
    variable ruta = qt.pedir_archivo(app, "Abrir base de datos para vincular")
    si ruta == "" o ruta == nulo
        retornar nulo
    fin
    intentar
        bd_conn = bd.conectar(ruta)
    atrapar e
        qt.aviso(app, "Vincular", "No se pudo abrir la base de datos: " + texto(e))
        retornar nulo
    fin
    c["conexion"] = ruta
    c["tabla_bd"] = ""
    actualizar_propiedades_reporte()
    consola("Pie de pagina de reporte " + c["nombre"] + " vinculado a BD")
fin

funcion vincular_objeto_bd()
    variable c = control_por_nombre(seleccion)
    si c == nulo
        qt.aviso(app, "Propiedades", "Selecciona un control del disenio")
        retornar nulo
    fin
    variable nombre = qt.texto_de(p_nombre)
    si nombre != ""
        c["nombre"] = sanitizar(nombre)
    fin
    c["texto"] = qt.texto_de(p_texto)
    intentar
        c["x"] = entero(numero(qt.texto_de(p_x)))
        c["y"] = entero(numero(qt.texto_de(p_y)))
        c["ancho"] = entero(numero(qt.texto_de(p_ancho)))
        c["alto"] = entero(numero(qt.texto_de(p_alto)))
    atrapar e
        qt.aviso(app, "Propiedades", "Posicion y tamano deben ser numeros enteros")
        retornar nulo
    fin
    si c["tipo"] == "tabla"
        variable nuevos = []
        variable cols = []
        para cada t en qt.texto_de(p_columnas).separar(",")
            nuevos.agregar(t)
            cols.agregar(sanitizar(t))
        fin
        si longitud(nuevos) > 0
            c["titulos"] = nuevos
            c["columnas"] = cols
        fin
    fin
    si c["tipo"] == "desplegable" o c["tipo"] == "lista"
        variable elems = []
        para cada linea en qt.texto_de(p_elementos).separar("\n")
            si linea != ""
                elems.agregar(linea)
            fin
        fin
        c["elementos"] = elems
    fin
    seleccion = c["nombre"]
    actualizar_propiedades()
    dibujar()
    actualizar_arbol()
    consola("Propiedades aplicadas a " + seleccion)
fin

funcion aplicar_ventana()
    ventana_titulo = qt.texto_de(w_titulo)
    intentar
        ventana_ancho = entero(numero(qt.texto_de(w_ancho)))
        ventana_alto = entero(numero(qt.texto_de(w_alto)))
    atrapar e
        qt.aviso(app, "Ventana", "Ancho y alto deben ser numeros enteros")
        retornar nulo
    fin
    si ventana_ancho < 100
        ventana_ancho = 100
    fin
    si ventana_alto < 80
        ventana_alto = 80
    fin
    guardar_ventana()
    actualizar_lista_ventanas()
    ajustar_lienzo()
    actualizar_propiedades()
    consola("Ventana: " + ventana_titulo + " (" + texto(ventana_ancho) + "x" + texto(ventana_alto) + ")")
fin

# ==================================================================
# Controles
# ==================================================================
funcion anadir_control(tipo, texto_control, ancho, alto)
    contador = contador + 1
    variable nombre = sanitizar(tipo) + texto(contador)
    variable c = {
        "tipo": tipo,
        "nombre": nombre,
        "texto": texto_control,
        "x": 30 + (contador mod 6) * 14,
        "y": 40 + (contador mod 6) * 14,
        "ancho": ancho,
        "alto": alto,
        "codigo": {"clic": ""},
    }
    si tipo == "tabla"
        c["columnas"] = ["Columna1", "Columna2", "Columna3"]
        c["titulos"] = ["Columna 1", "Columna 2", "Columna 3"]
        c["conexion"] = ""
    fin
    si tipo == "reporte"
        c["conexion"] = ""
        c["tabla_bd"] = ""
        c["columnas_bd"] = []
    fin
    si tipo == "reporte_titulo" o tipo == "reporte_subtitulo" o tipo == "reporte_pie"
        c["conexion"] = ""
        c["tabla_bd"] = ""
        c["columnas_bd"] = []
        c["lugar"] = "reporte"
    fin
    controles.agregar(c)
    guardar_ventana()
    seleccionar(c)
    actualizar_arbol()
    consola("Anadido " + nombre + " (" + tipo + ")")
fin

funcion anadir(tipo)
    si tipo == "reporte_titulo"
        anadir_control("reporte_titulo", "Título", 100, 30)
    sino si tipo == "reporte_subtitulo"
        anadir_control("reporte_subtitulo", "Subtítulo", 100, 24)
    sino si tipo == "reporte_tabla"
        anadir_control("reporte_tabla", "Tabla", 300, 120)
    sino si tipo == "reporte_pie"
        anadir_control("reporte_pie", "Pie de página", 80, 24)
    sino
        variable etiqueta = tipo
        si tipo en TEXTOS_CONTROL
            etiqueta = TEXTOS_CONTROL[tipo]
        fin
        variable ancho = 120
        variable alto = 30
        si tipo == "area"
            ancho = 260
            alto = 90
        sino si tipo == "lienzo"
            ancho = 260
            alto = 180
        sino si tipo == "lista"
            ancho = 220
            alto = 140
        sino si tipo == "tabla"
            ancho = 360
            alto = 180
        fin
        anadir_control(tipo, etiqueta, ancho, alto)
    fin
fin

funcion aplicar_propiedades()
    variable c = control_por_nombre(p_nombre.texto())
    si c == nulo
        qt.aviso(app, "Aplicar propiedades", "Selecciona un control del diseno")
        retornar falso
    fin
    variable textoE = p_texto.texto()
    si longitud(textoE) > 0
        c["texto"] = textoE
    fin
    si p_x != nulo y longitud(p_x.texto()) > 0
        c["x"] = entero(numero(p_x.texto()))
    fin
    si p_y != nulo y longitud(p_y.texto()) > 0
        c["y"] = entero(numero(p_y.texto()))
    fin
    si p_ancho != nulo y longitud(p_ancho.texto()) > 0
        c["ancho"] = entero(numero(p_ancho.texto()))
    fin
    si p_alto != nulo y longitud(p_alto.texto()) > 0
        c["alto"] = entero(numero(p_alto.texto()))
    fin
    si p_columnas != nulo y longitud(p_columnas.texto()) > 0
        c["columnas"] = division(p_columnas.texto(), ",")
    fin
    guardar_ventana()
    actualizar_propiedades()
    actualizar_arbol()
    consola("Propiedades aplicadas a " + c["nombre"])
    retornar verdadero
fin

funcion borrar_control()
    variable c = control_por_nombre(seleccion)
    si c == nulo
        # Sin control seleccionado: ofrecer eliminar la ventana activa.
        eliminar_ventana()
        retornar nulo
    fin
    variable i = 0
    mientras i < longitud(controles)
        si controles[i]["nombre"] == c["nombre"]
            controles.quitar_en(i)
        fin
        i = i + 1
    fin
    seleccion = nulo
    actualizar_propiedades()
    dibujar()
    actualizar_arbol()
    consola("Eliminado " + c["nombre"])
fin

funcion guardar_evento()
    variable c = control_por_nombre(seleccion)
    si c == nulo
        qt.aviso(app, "Evento", "Selecciona un control del disenio")
        retornar nulo
    fin
    c["codigo"]["clic"] = qt.texto_de(area_evento)
    consola("Codigo del evento guardado para " + c["nombre"])
fin

funcion guardar_iniciar()
    codigo_iniciar = qt.texto_de(area_iniciar)
    guardar_ventana()
    consola("Codigo de inicio guardado")
fin

# ==================================================================
# Eventos del lienio de disenio
# ==================================================================
# ==================================================================
# Ventanas de diseno interactivas: minimizar, maximizar, seleccionar
# ==================================================================
funcion ventana_minimizada(v)
    retornar v.tiene("minimizada") y v["minimizada"]
fin

funcion geometria_ventana(v)
    retornar [origen_x() + v["ox"], origen_y() + v["oy"], v["ancho"], v["alto"]]
fin

funcion ventana_bajo(x, y)
    variable activa = ventana_actual()
    si activa != nulo y no ventana_minimizada(activa)
        variable ga = geometria_ventana(activa)
        si x >= ga[0] y x <= ga[0] + ga[2] y y >= ga[1] y y <= ga[1] + ga[3]
            retornar activa
        fin
    fin
    variable i = longitud(ventanas) - 1
    mientras i >= 0
        variable v = ventanas[i]
        si no ventana_minimizada(v)
            variable g = geometria_ventana(v)
            si x >= g[0] y x <= g[0] + g[2] y y >= g[1] y y <= g[1] + g[3]
                retornar v
            fin
        fin
        i = i - 1
    fin
    retornar nulo
fin

funcion boton_restaurar(v, x)
    variable b = qt.boton(barra_ventanas, v["titulo"], funcion()
        restaurar_ventana(v)
    fin)
    qt.colocar(b, x, 4)
    qt.dimensionar(b, 150, 26)
    retornar b
fin

funcion actualizar_barra_ventanas()
    para cada b en botones_barra
        qt.control_visible(b, falso)
    fin
    botones_barra = []
    variable x = 8
    para cada v en ventanas
        si ventana_minimizada(v)
            botones_barra.agregar(boton_restaurar(v, x))
            x = x + 158
        fin
    fin
fin

funcion minimizar_ventana(v)
    v["minimizada"] = verdadero
    si v["numero"] == ventana_activa
        variable i = 0
        mientras i < longitud(ventanas)
            si ventanas[i]["numero"] != v["numero"] y no ventana_minimizada(ventanas[i])
                ventana_activa = ventanas[i]["numero"]
                sincronizar_ventana()
                romper
            fin
            i = i + 1
        fin
    fin
    actualizar_barra_ventanas()
    dibujar()
    consola("Ventana minimizada: " + v["titulo"] + " (restaurala desde la barra inferior)")
fin

funcion restaurar_ventana(v)
    v["minimizada"] = falso
    ventana_activa = v["numero"]
    sincronizar_ventana()
    actualizar_barra_ventanas()
    dibujar()
    consola("Ventana restaurada: " + v["titulo"])
fin

funcion maximizar_ventana(v)
    ventana_activa = v["numero"]
    sincronizar_ventana()
    si v.tiene("maximizada") y v["maximizada"]
        variable prev = v["_prev"]
        v["ancho"] = prev["ancho"]
        v["alto"] = prev["alto"]
        v["ox"] = prev["ox"]
        v["oy"] = prev["oy"]
        v["maximizada"] = falso
        consola("Ventana restaurada de tamano: " + v["titulo"])
    sino
        v["_prev"] = {"ancho": v["ancho"], "alto": v["alto"], "ox": v["ox"], "oy": v["oy"]}
        variable geo = qt.geometria(tela_diseno)
        v["ancho"] = geo[2] - 20
        v["alto"] = geo[3] - 20
        v["ox"] = 0
        v["oy"] = 0
        v["maximizada"] = verdadero
        consola("Ventana maximizada en el lienzo: " + v["titulo"])
    fin
    guardar_ventana()
    actualizar_propiedades()
    dibujar()
fin

funcion al_poner(e)
    arrastrando = falso
    redimensionando = falso
    moviendo_ventana = falso
    redimensionando_ventana = falso
    variable v = ventana_bajo(e["x"], e["y"])
    si v == nulo
        retornar nulo
    fin
    # Un solo clic en cualquier ventana la activa y la deja editar.
    si v["numero"] != ventana_activa
        ventana_activa = v["numero"]
        sincronizar_ventana()
        dibujar()
    fin
    variable g = geometria_ventana(v)
    variable dxw = e["x"] - g[0]
    variable dyw = e["y"] - g[1]
    # Botones de la barra de titulo, usables sin ejecutar el proyecto.
    # Cada uno es un boton redondeado con su simbolo.
    si dyw >= 0 y dyw <= TITULO_ALTO
        variable bx = v["ancho"] - 8
        variable by = g[1] + 8
        variable bw = 20
        variable bh = 10
        si dxw >= bx - 76 y dxw <= bx - 76 + bw y dyw >= by y dyw <= by + bh
            minimizar_ventana(v)
            retornar nulo
        fin
        si dxw >= bx - 48 y dxw <= bx - 48 + bw y dyw >= by y dyw <= by + bh
            maximizar_ventana(v)
            retornar nulo
        fin
        si dxw >= bx - 20 y dxw <= bx - 20 + bw y dyw >= by y dyw <= by + bh
            # Pulsar el boton cerrar (solo baja la ventana; conservar datos).
            v["minimizada"] = verdadero
            v["maximizada"] = falso
            actualizar_barra_ventanas()
            dibujar()
            consola("Ventana minimizada: " + v["titulo"])
            retornar nulo
        fin
        moviendo_ventana = verdadero
        offset_x = dxw
        offset_y = dyw
        retornar nulo
    fin
    si dxw >= v["ancho"] - 12 y dxw <= v["ancho"] y dyw >= v["alto"] - 12 y dyw <= v["alto"]
        redimensionando_ventana = verdadero
        retornar nulo
    fin
    variable dx = dxw
    variable dy = dyw - TITULO_ALTO
    variable c = control_bajo(dx, dy)
    seleccionar(c)
    si c != nulo
        variable x2 = c["x"] + c["ancho"]
        variable y2 = c["y"] + c["alto"]
        si dx >= x2 - 10 y dx <= x2 y dy >= y2 - 10 y dy <= y2
            redimensionando = verdadero
        sino
            arrastrando = verdadero
            offset_x = dx - c["x"]
            offset_y = dy - c["y"]
        fin
    fin
fin

funcion al_arrastrar(e)
    variable v = ventana_actual()
    si v == nulo
        retornar nulo
    fin
    variable dxw = e["x"] - origen_x() - v["ox"]
    variable dyw = e["y"] - origen_y() - v["oy"]
    si redimensionando_ventana
        variable nuevo_ancho = entero(dxw)
        variable nuevo_alto = entero(dyw)
        si nuevo_ancho >= 140 y nuevo_alto >= 90
            ventana_ancho = nuevo_ancho
            ventana_alto = nuevo_alto
        fin
        guardar_ventana()
        ajustar_lienzo()
        actualizar_propiedades()
        retornar nulo
    fin
    si moviendo_ventana
        v["ox"] = entero((e["x"] - origen_x() - offset_x) / 5) * 5
        v["oy"] = entero((e["y"] - origen_y() - offset_y) / 5) * 5
        dibujar()
        retornar nulo
    fin
    variable c = control_por_nombre(seleccion)
    si c == nulo
        retornar nulo
    fin
    variable dx = dxw
    variable dy = dyw - TITULO_ALTO
    si redimensionando
        variable nuevo_ancho = entero(dx - c["x"])
        variable nuevo_alto = entero(dy - c["y"])
        si nuevo_ancho >= 20 y nuevo_alto >= 16
            c["ancho"] = nuevo_ancho
            c["alto"] = nuevo_alto
        fin
    sino si arrastrando
        c["x"] = entero((dx - offset_x) / 5) * 5
        c["y"] = entero((dy - offset_y) / 5) * 5
    fin
    actualizar_propiedades()
    dibujar()
fin

funcion al_soltar(e)
    arrastrando = falso
    redimensionando = falso
    moviendo_ventana = falso
    redimensionando_ventana = falso
fin

funcion al_doble_clic(e)
    variable v = ventana_actual()
    si v == nulo
        retornar nulo
    fin
    variable dx = e["x"] - origen_x() - v["ox"]
    variable dy = e["y"] - origen_y() - v["oy"] - TITULO_ALTO
    variable c = control_bajo(dx, dy)
    si c != nulo
        seleccionar(c)
        abrir_pestana_control(c["nombre"])
        consola("Editando el evento de " + c["nombre"])
    sino
        abrir_pestana_ventana(v["nombre"])
        consola("Editando el codigo de inicio de " + v["titulo"])
    fin
fin

# ---- pestañas de codigo por control ----
funcion indice_pestana(nombre)
    variable i = 0
    mientras i < longitud(nombres_pestanas)
        si nombres_pestanas[i] == nombre
            retornar i
        fin
        i = i + 1
    fin
    retornar -1
fin

funcion abrir_pestana_control(nombre)
    variable indice = indice_pestana(nombre)
    si indice >= 0
        qt.pestana_elegir(cuaderno_docs, indice + 1)
        retornar nulo
    fin
    variable pagina = qt.pestana(cuaderno_docs, nombre)
    variable geo = qt.geometria(cuaderno_docs)
    variable b_guardar = qt.boton(pagina, "Guardar", funcion()
        guardar_pestana_por_indice(qt.cuaderno_actual(cuaderno_docs) - 1)
        consola("Codigo guardado")
    fin)
    qt.colocar(b_guardar, 10, 8)
    qt.dimensionar(b_guardar, 110, 28)
    variable b_cerrar = qt.boton(pagina, "Cerrar pestana", cerrar_pestana_activa)
    qt.colocar(b_cerrar, 130, 8)
    qt.dimensionar(b_cerrar, 130, 28)
    variable c = control_por_nombre(nombre)
    variable codigo = ""
    si c != nulo
        codigo = c["codigo"]["clic"]
    fin
    si codigo == ""
        codigo = "funcion " + nombre + "_clic()\n    # Escribe el codigo del evento aqui\nfin\n"
    fin
    variable area = qt.area_texto(pagina, 30, codigo)
    qt.colocar(area, 10, 44)
    qt.dimensionar(area, geo[2] - 20, geo[3] - 70)
    qt.menu_contextual(area, [["Insertar funcion de ejemplo...", funcion()
        abrir_catalogo(area)
    fin]])
    nombres_pestanas.agregar(nombre)
    areas_pestanas.agregar(area)
    paginas_pestanas.agregar(pagina)
    es_ventana_pestanas.agregar(falso)
    qt.pestana_elegir(cuaderno_docs, longitud(nombres_pestanas))
fin

funcion ventana_por_nombre(nombre)
    variable i = 0
    mientras i < longitud(ventanas)
        si ventanas[i]["nombre"] == nombre
            retornar ventanas[i]
        fin
        i = i + 1
    fin
    retornar nulo
fin

funcion abrir_pestana_ventana(nombre)
    variable indice = indice_pestana(nombre)
    si indice >= 0
        qt.pestana_elegir(cuaderno_docs, indice + 1)
        retornar nulo
    fin
    variable v = ventana_por_nombre(nombre)
    si v == nulo
        retornar nulo
    fin
    variable pagina = qt.pestana(cuaderno_docs, v["titulo"])
    variable geo = qt.geometria(cuaderno_docs)
    variable b_guardar = qt.boton(pagina, "Guardar", funcion()
        guardar_pestana_por_indice(qt.cuaderno_actual(cuaderno_docs) - 1)
        consola("Codigo guardado")
    fin)
    qt.colocar(b_guardar, 10, 8)
    qt.dimensionar(b_guardar, 110, 28)
    variable b_cerrar = qt.boton(pagina, "Cerrar pestana", cerrar_pestana_activa)
    qt.colocar(b_cerrar, 130, 8)
    qt.dimensionar(b_cerrar, 130, 28)
    variable codigo = v["codigo_iniciar"]
    si codigo == ""
        codigo = "funcion iniciar()\n    # Codigo al iniciar la ventana\nfin\n"
    fin
    variable area = qt.area_texto(pagina, 30, codigo)
    qt.colocar(area, 10, 44)
    qt.dimensionar(area, geo[2] - 20, geo[3] - 70)
    qt.menu_contextual(area, [["Insertar funcion de ejemplo...", funcion()
        abrir_catalogo(area)
    fin]])
    nombres_pestanas.agregar(v["nombre"])
    areas_pestanas.agregar(area)
    paginas_pestanas.agregar(pagina)
    es_ventana_pestanas.agregar(verdadero)
    qt.pestana_elegir(cuaderno_docs, longitud(nombres_pestanas))
fin

funcion guardar_pestana_por_indice(indice)
    si indice < 0 o indice >= longitud(nombres_pestanas)
        retornar nulo
    fin
    variable nombre = nombres_pestanas[indice]
    variable codigo = qt.texto_de(areas_pestanas[indice])
    si es_ventana_pestanas[indice]
        variable v = ventana_por_nombre(nombre)
        si v != nulo
            v["codigo_iniciar"] = codigo
        fin
    sino
        variable c = control_por_nombre(nombre)
        si c != nulo
            c["codigo"]["clic"] = codigo
        fin
    fin
fin

funcion guardar_todas_las_pestanas()
    variable i = 0
    mientras i < longitud(nombres_pestanas)
        guardar_pestana_por_indice(i)
        i = i + 1
    fin
fin

funcion cerrar_pestana(nombre)
    variable indice = indice_pestana(nombre)
    si indice < 0
        retornar nulo
    fin
    guardar_pestana_por_indice(indice)
    qt.pestana_cerrar(cuaderno_docs, indice + 1)
    nombres_pestanas.quitar_en(indice)
    areas_pestanas.quitar_en(indice)
    paginas_pestanas.quitar_en(indice)
    es_ventana_pestanas.quitar_en(indice)
fin

funcion cerrar_pestana_activa()
    variable actual = qt.cuaderno_actual(cuaderno_docs)
    si actual > 0
        cerrar_pestana(nombres_pestanas[actual - 1])
    fin
fin

funcion cerrar_todas_las_pestanas()
    guardar_todas_las_pestanas()
    mientras longitud(nombres_pestanas) > 0
        qt.pestana_cerrar(cuaderno_docs, longitud(nombres_pestanas))
        nombres_pestanas.quitar_en(longitud(nombres_pestanas) - 1)
        areas_pestanas.quitar_en(longitud(areas_pestanas) - 1)
        paginas_pestanas.quitar_en(longitud(paginas_pestanas) - 1)
        es_ventana_pestanas.quitar_en(longitud(es_ventana_pestanas) - 1)
    fin
fin

# ==================================================================
# Codigo generado
# ==================================================================
funcion _elementos_literal(c)
    variable elems = []
    si c.tiene("elementos")
        elems = c["elementos"]
    fin
    variable partes = []
    para cada e en elems
        partes.agregar(texto_comillas(e))
    fin
    retornar "[" + partes.unir(", ") + "]"
fin

funcion _usa_bd()
    para cada v en ventanas
        si "bd." en v["codigo_iniciar"]
            retornar verdadero
        fin
        para cada c en v["controles"]
            si "bd." en c["codigo"]["clic"]
                retornar verdadero
            fin
            si c.tiene("conexion") y c["conexion"] != ""
                retornar verdadero
            fin
        fin
    fin
    retornar falso
fin

funcion _usa_bd_reportes()
    para cada v en ventanas
        para cada c en v["controles"]
            si c["tipo"] == "reporte" y c.tiene("tabla_bd")
                retornar verdadero
            fin
        fin
    fin
    retornar falso
fin

funcion generar()
    guardar_todas_las_pestanas()
    si motor == "Qt6"
        retornar generar_qt()
    fin
    variable lineas = []
    lineas.agregar("# Generado con Codice Designer")
    lineas.agregar("importar \"escritorio\" como esc")
    si _usa_bd() o _usa_bd_reportes()
        lineas.agregar("importar \"base_de_datos\" como bd")
    fin
    lineas.agregar("")
    variable primera = verdadero
    variable i = 0
    mientras i < longitud(ventanas)
        variable v = ventanas[i]
        variable destino = "app"
        si primera
            lineas.agregar("variable app = esc.aplicacion(" + texto_comillas(v["titulo"]) + ", " +
                           texto(v["ancho"]) + ", " + texto(v["alto"]) + ")")
            primera = falso
        sino
            destino = v["nombre"]
            lineas.agregar("variable " + destino + " = esc.ventana_secundaria(" +
                           texto_comillas(v["titulo"]) + ", " + texto(v["ancho"]) + ", " +
                           texto(v["alto"]) + ", app)")
        fin
        lineas.agregar("")
        variable nombre_inicio = "al_iniciar"
        si destino != "app"
            nombre_inicio = "al_iniciar_" + destino
        fin
        si v["codigo_iniciar"] != ""
            lineas.agregar("funcion " + nombre_inicio + "()")
            variable partes = v["codigo_iniciar"].separar("\n")
            variable l = 0
            mientras l < longitud(partes)
                lineas.agregar("    " + partes[l])
                l = l + 1
            fin
            lineas.agregar("fin")
            lineas.agregar("")
        fin
        para cada c en v["controles"]
            si c["tipo"] == "reporte"
                variable vinculado = c.tiene("conexion") y c["conexion"] != "" y c.tiene("tabla_bd") y c["tabla_bd"] != ""
                si vinculado
                    variable fn = "reporte_" + c["nombre"]
                    lineas.agregar("funcion " + fn + "()")
                    lineas.agregar("    variable conn = bd.conectar(" + texto_comillas(c["conexion"]) + ")")
                    lineas.agregar("    variable filas = bd.seleccionar(conn, " + texto_comillas(c["tabla_bd"]) + ")")
                    lineas.agregar("    reporte_datos(" + texto_comillas(c["texto"]) + ", filas)")
                    lineas.agregar("fin")
                    lineas.agregar("")
                    lineas.agregar(fn + "()")
                    lineas.agregar("")
                sino
                    variable fn = "reporte_" + c["nombre"]
                    lineas.agregar("funcion " + fn + "()")
                    lineas.agregar('    imprimir("Reporte " + c["texto"] + ": sin datos de conexión. Usa el botón Vincilar para conectar a una base de datos.")')
                    lineas.agregar("fin")
                    lineas.agregar("")
                    lineas.agregar(fn + "()")
                    lineas.agregar("")
                fin
            fin
        fin
        para cada c en v["controles"]
            si soporta_evento(c["tipo"]) y c["codigo"]["clic"] != ""
                lineas.agregar("funcion " + c["nombre"] + "_clic()")
                variable partes = c["codigo"]["clic"].separar("\n")
                variable l = 0
                mientras l < longitud(partes)
                    lineas.agregar("    " + partes[l])
                    l = l + 1
                fin
                lineas.agregar("fin")
                lineas.agregar("")
            fin
        fin
        para cada c en v["controles"]
            lineas.agregar(linea_creacion(c, destino))
            lineas.agregar("esc.colocar(" + c["nombre"] + ", " + texto(c["x"]) + ", " + texto(c["y"]) + ")")
            lineas.agregar("esc.dimensionar(" + c["nombre"] + ", " + texto(c["ancho"]) + ", " + texto(c["alto"]) + ")")
            si c["tipo"] == "tabla" y c.tiene("filas")
                para cada fila en c["filas"]
                    variable vals = []
                    para cada dato en fila
                        vals.agregar(texto_comillas(dato))
                    fin
                    lineas.agregar("esc.tabla_agregar(" + c["nombre"] + ", [" + vals.unir(", ") + "])")
                fin
            fin
            lineas.agregar("")
        fin
        si v["codigo_iniciar"] != ""
            lineas.agregar(nombre_inicio + "()")
            lineas.agregar("")
        fin
        i = i + 1
    fin
    lineas.agregar("esc.ejecutar(app)")
    retornar lineas.unir("\n")
fin

funcion generar_qt()
    variable lineas = []
    lineas.agregar("# Generado con Codice Designer (Qt6)")
    lineas.agregar("importar \"qt6\" como qt")
    si _usa_bd() o _usa_bd_reportes()
        lineas.agregar("importar \"base_de_datos\" como bd")
    fin
    lineas.agregar("")
    variable primera = verdadero
    variable i = 0
    mientras i < longitud(ventanas)
        variable v = ventanas[i]
        variable destino = "app"
        si primera
            lineas.agregar("variable app = qt.aplicacion(" + texto_comillas(v["titulo"]) + ", " +
                           texto(v["ancho"]) + ", " + texto(v["alto"]) + ")")
            primera = falso
        sino
            destino = v["nombre"]
            lineas.agregar("variable " + destino + " = qt.ventana_secundaria(" +
                           texto_comillas(v["titulo"]) + ", " + texto(v["ancho"]) + ", " +
                           texto(v["alto"]) + ", app)")
        fin
        lineas.agregar("")
        variable nombre_inicio = "al_iniciar"
        si destino != "app"
            nombre_inicio = "al_iniciar_" + destino
        fin
        si v["codigo_iniciar"] != ""
            lineas.agregar("funcion " + nombre_inicio + "()")
            variable partes = v["codigo_iniciar"].separar("\n")
            variable l = 0
            mientras l < longitud(partes)
                lineas.agregar("    " + partes[l])
                l = l + 1
            fin
            lineas.agregar("fin")
            lineas.agregar("")
        fin
        para cada c en v["controles"]
            si c["tipo"] == "reporte"
                variable vinculado = c.tiene("conexion") y c["conexion"] != "" y c.tiene("tabla_bd") y c["tabla_bd"] != ""
                si vinculado
                    variable fn = "reporte_" + c["nombre"]
                    lineas.agregar("funcion " + fn + "()")
                    lineas.agregar("    variable conn = bd.conectar(" + texto_comillas(c["conexion"]) + ")")
                    lineas.agregar("    variable filas = bd.seleccionar(conn, " + texto_comillas(c["tabla_bd"]) + ")")
                    lineas.agregar("    reporte_datos(" + texto_comillas(c["texto"]) + ", filas)")
                    lineas.agregar("fin")
                    lineas.agregar("")
                    lineas.agregar(fn + "()")
                    lineas.agregar("")
                sino
                    variable fn = "reporte_" + c["nombre"]
                    lineas.agregar("funcion " + fn + "()")
                    lineas.agregar('    imprimir("Reporte " + c["texto"] + ": sin datos de conexión. Usa el botón Vincilar para conectar a una base de datos.")')
                    lineas.agregar("fin")
                    lineas.agregar("")
                    lineas.agregar(fn + "()")
                    lineas.agregar("")
                fin
            fin
        fin
        para cada c en v["controles"]
            si soporta_evento(c["tipo"]) y c["codigo"]["clic"] != ""
                lineas.agregar("funcion " + c["nombre"] + "_clic()")
                variable partes = c["codigo"]["clic"].separar("\n")
                variable l = 0
                mientras l < longitud(partes)
                    lineas.agregar("    " + partes[l])
                    l = l + 1
                fin
                lineas.agregar("fin")
                lineas.agregar("")
            fin
        fin
        para cada c en v["controles"]
            lineas.agregar(linea_creacion_qt(c, destino))
            lineas.agregar("qt.colocar(" + c["nombre"] + ", " + texto(c["x"]) + ", " + texto(c["y"]) + ")")
            lineas.agregar("qt.dimensionar(" + c["nombre"] + ", " + texto(c["ancho"]) + ", " + texto(c["alto"]) + ")")
            si c["tipo"] == "tabla" y c.tiene("filas")
                para cada fila en c["filas"]
                    variable vals = []
                    para cada dato en fila
                        vals.agregar(texto_comillas(dato))
                    fin
                    lineas.agregar("qt.tabla_agregar(" + c["nombre"] + ", [" + vals.unir(", ") + "])")
                fin
            fin
            lineas.agregar("")
        fin
        si v["codigo_iniciar"] != ""
            lineas.agregar(nombre_inicio + "()")
            lineas.agregar("")
        fin
        i = i + 1
    fin
lineas.agregar("qt.barra_estado(app, \"Listo\")")
    lineas.agregar("qt.ejecutar(app)")
    retornar lineas.unir("\n")
fin

funcion mostrar_codigo()
    variable codigo = generar()
    si ventana_codigo != nulo
        intentar
            qt.ventana_cerrar(ventana_codigo)
        atrapar e
            # la ventana ya no existe
        fin
    fin
    ventana_codigo = qt.ventana_secundaria("Codigo generado", 780, 580, app)
    area_codigo = qt.area_texto(ventana_codigo, 26)
    qt.colocar(area_codigo, 6, 6)
    qt.dimensionar(area_codigo, 768, 480)
    variable b_ejecutar = qt.boton(ventana_codigo, "Ejecutar app", ejecutar_proyecto)
    qt.colocar(b_ejecutar, 6, 494)
    qt.dimensionar(b_ejecutar, 130, 32)
    variable b_cerrar = qt.boton(ventana_codigo, "Cerrar", funcion()
        qt.ventana_cerrar(ventana_codigo)
    fin)
    qt.colocar(b_cerrar, 146, 494)
    qt.dimensionar(b_cerrar, 90, 32)
    qt.establecer(area_codigo, codigo)
    consola("Codigo generado y mostrado")
fin

funcion mostrar_codigo_objeto()
    variable c = control_por_nombre(seleccion)
    si c != nulo
        qt.aviso(app, "Codigo de " + c["nombre"], c["codigo"]["clic"])
        retornar nulo
    fin
    variable v = ventana_actual()
    si v != nulo
        qt.aviso(app, "Codigo de " + v["titulo"], v["codigo_iniciar"])
    fin
fin

# ==================================================================
# Base de datos SQLite (editor visual)
# ==================================================================
funcion bd_refrescar_tablas()
    si bd_conn == nulo
        retornar nulo
    fin
    bd_tablas = bd.tablas(bd_conn)
    qt.lista_vaciar(bd_tablas_lista)
    para cada t en bd_tablas
        qt.lista_agregar(bd_tablas_lista, t)
    fin
    bd_tabla = ""
    bd_cols = []
    qt.lista_vaciar(bd_cols_lista)
fin

funcion bd_refrescar_columnas()
    si bd_conn == nulo o bd_tabla == ""
        retornar nulo
    fin
    bd_cols = bd.columnas(bd_conn, bd_tabla)
    qt.lista_vaciar(bd_cols_lista)
    para cada col en bd_cols
        qt.lista_agregar(bd_cols_lista, col["nombre"] + "  " + col["tipo"])
    fin
fin

funcion bd_elegir_tabla()
    variable i = qt.lista_indice(bd_tablas_lista)
    si i >= 0 y i < longitud(bd_tablas)
        bd_tabla = bd_tablas[i]
        bd_refrescar_columnas()
        consola("Tabla seleccionada: " + bd_tabla)
    fin
fin

funcion bd_nueva()
    variable ruta = qt.guardar_archivo(app, "Nueva base de datos", "base_datos.db")
    si ruta == "" o ruta == nulo
        retornar nulo
    fin
    bd_ruta = ruta
    qt.establecer(bd_ruta_campo, bd_ruta)
    intentar
        bd_conn = bd.conectar(bd_ruta)
        bd_refrescar_tablas()
        consola("Base de datos creada: " + bd_ruta)
    atrapar e
        qt.mensaje_error(app, "Base de datos", texto(e))
    fin
fin

funcion bd_abrir()
    variable ruta = qt.pedir_archivo(app, "Abrir base de datos")
    si ruta == "" o ruta == nulo
        retornar nulo
    fin
    bd_ruta = ruta
    qt.establecer(bd_ruta_campo, bd_ruta)
    intentar
        bd_conn = bd.conectar(bd_ruta)
        bd_refrescar_tablas()
        consola("Base de datos abierta: " + bd_ruta)
    atrapar e
        qt.mensaje_error(app, "Base de datos", texto(e))
    fin
fin

funcion bd_crear_tabla()
    si bd_conn == nulo
        qt.aviso(app, "Base de datos", "Abre o crea una base de datos primero")
        retornar nulo
    fin
    variable nombre = sanitizar(qt.texto_de(bd_nueva_tabla))
    si nombre == ""
        nombre = "tabla" + texto(longitud(bd_tablas) + 1)
    fin
    intentar
        bd.crear_tabla(bd_conn, nombre, {"id": "INTEGER PRIMARY KEY"})
        bd_refrescar_tablas()
        # Dejar la tabla nueva seleccionada para poder anadirle columnas.
        bd_tabla = nombre
        variable i = 0
        mientras i < longitud(bd_tablas)
            si bd_tablas[i] == nombre
                qt.lista_seleccionar(bd_tablas_lista, i)
            fin
            i = i + 1
        fin
        bd_refrescar_columnas()
        consola("Tabla creada: " + nombre + ". Anade columnas con los campos de abajo.")
    atrapar e
        qt.mensaje_error(app, "Base de datos", texto(e))
    fin
fin

funcion bd_anadir_columna()
    si bd_conn == nulo o bd_tabla == ""
        qt.aviso(app, "Base de datos", "Selecciona una tabla")
        retornar nulo
    fin
    variable nombre = sanitizar(qt.texto_de(bd_col_nombre))
    variable tipo = qt.texto_de(bd_col_tipo)
    si nombre == ""
        retornar nulo
    fin
    intentar
        bd.ejecutar_sql(bd_conn, "ALTER TABLE " + bd_tabla + " ADD COLUMN " + nombre + " " + tipo)
        bd_refrescar_columnas()
        consola("Columna anadida: " + nombre)
    atrapar e
        qt.mensaje_error(app, "Base de datos", texto(e))
    fin
fin

funcion bd_quitar_columna()
    si bd_conn == nulo o bd_tabla == ""
        retornar nulo
    fin
    variable i = qt.lista_indice(bd_cols_lista)
    si i < 0 o i >= longitud(bd_cols)
        retornar nulo
    fin
    variable nombre = bd_cols[i]["nombre"]
    intentar
        bd.ejecutar_sql(bd_conn, "ALTER TABLE " + bd_tabla + " DROP COLUMN " + nombre)
        bd_refrescar_columnas()
        consola("Columna quitada: " + nombre)
    atrapar e
        qt.aviso(app, "Base de datos", "No se pudo quitar la columna: " + texto(e))
    fin
fin

funcion bd_ver_sql()
    si bd_conn == nulo
        qt.aviso(app, "Base de datos", "Abre o crea una base de datos primero")
        retornar nulo
    fin
    variable filas = bd.consultar(bd_conn, "SELECT name, sql FROM sqlite_master WHERE type = 'table'")
    variable partes = []
    para cada fila en filas
        si fila["sql"] != nulo
            partes.agregar(fila["sql"])
        fin
    fin
    qt.aviso(app, "SQL de la base de datos", partes.unir("\n\n"))
fin

funcion bd_codigo_conexion()
    variable codigo = "importar "base_de_datos" como bd\n"
    codigo = codigo + "variable conn = bd.conectar(" + texto_comillas(bd_ruta) + ")\n"
    retornar codigo
fin

funcion bd_vincular()
    variable c = control_por_nombre(seleccion)
    si c == nulo
        qt.aviso(app, "Vincular", "Selecciona un control del disenio")
        retornar nulo
    fin
    si bd_tabla == ""
        qt.aviso(app, "Vincular", "Selecciona una tabla de la base de datos")
        retornar nulo
    fin
    variable codigo = "variable conn = bd.conectar(" + texto_comillas(bd_ruta) + ")\n"
    codigo = codigo + "variable filas = bd.seleccionar(conn, " + texto_comillas(bd_tabla) + ")\n"
    variable cols = []
    para cada col en bd_cols
        cols.agregar("fila[" + texto_comillas(col["nombre"]) + "]")
    fin
    variable prefijo = "esc"
    si motor == "Qt6"
        prefijo = "qt"
    fin
    codigo = codigo + "para cada fila en filas\n"
    codigo = codigo + "    " + prefijo + ".tabla_agregar(" + c["nombre"] + ", [" + cols.unir(", ") + "])\n"
    codigo = codigo + "fin"
    c["codigo"]["clic"] = codigo
    consola("Tabla " + bd_tabla + " vinculada a " + c["nombre"])
    qt.aviso(app, "Codigo de conexion generado", codigo)
fin

funcion bd_generar()
    si bd_ruta == ""
        qt.aviso(app, "Base de datos", "Abre o crea una base de datos primero")
        retornar nulo
    fin
    variable codigo = bd_codigo_conexion()
    si bd_tabla != ""
        codigo = codigo + "variable filas = bd.seleccionar(conn, " + texto_comillas(bd_tabla) + ")\n"
    fin
    variable partes = []
    para cada t en bd_tablas
        partes.agregar(t)
    fin
    codigo = codigo + "# Tablas: " + partes.unir(", ") + "\n"
    qt.aviso(app, "Codigo raiz de la conexion", codigo)
fin

# ==================================================================
# Area de trabajo SQL: editor de codigo + tablas editables
# ==================================================================
variable sql_v = nulo
variable sql_tablas_lista = nulo
variable sql_cols_lista = nulo
variable sql_datos = nulo
variable sql_editor = nulo
variable sql_estado = nulo
variable sql_ruta_campo = nulo
variable sql_col_nombre = nulo
variable sql_col_tipo = nulo
variable sql_tabla_actual = ""
variable sql_rids = []
variable sql_cols = []
variable sql_borrados = []
variable sql_modo = "tabla"

funcion sql_estado_poner(texto_estado)
    qt.establecer(sql_estado, texto_estado)
fin

funcion sql_refrescar_tablas()
    si bd_conn == nulo
        retornar nulo
    fin
    bd_tablas = bd.tablas(bd_conn)
    qt.lista_vaciar(sql_tablas_lista)
    para cada t en bd_tablas
        qt.lista_agregar(sql_tablas_lista, t)
    fin
    sql_tabla_actual = ""
    sql_cargar_datos()
fin

funcion sql_refrescar_columnas()
    si bd_conn == nulo o sql_tabla_actual == ""
        retornar nulo
    fin
    bd_cols = bd.columnas(bd_conn, sql_tabla_actual)
    qt.lista_vaciar(sql_cols_lista)
    para cada col en bd_cols
        qt.lista_agregar(sql_cols_lista, col["nombre"] + "  " + col["tipo"])
    fin
fin

funcion sql_cargar_datos()
    sql_rids = []
    sql_borrados = []
    sql_cols = []
    si bd_conn == nulo o sql_tabla_actual == ""
        qt.tabla_definir_columnas(sql_datos, ["(selecciona una tabla)"])
        qt.tabla_limpiar(sql_datos)
        sql_modo = "tabla"
        retornar nulo
    fin
    sql_modo = "tabla"
    variable columnas = bd.columnas(bd_conn, sql_tabla_actual)
    para cada col en columnas
        sql_cols.agregar(col["nombre"])
    fin
    qt.tabla_definir_columnas(sql_datos, sql_cols)
    variable filas = bd.consultar(bd_conn, "SELECT rowid AS _rid, * FROM " + sql_tabla_actual + ")")
    para cada fila en filas
        sql_rids.agregar(fila["_rid"])
        variable valores = []
        para cada c en sql_cols
            valores.agregar(texto(fila[c]))
        fin
        qt.tabla_agregar(sql_datos, valores)
    fin
    sql_estado_poner("Tabla " + sql_tabla_actual + ": " + texto(longitud(filas)) + " fila(s). Edita las celdas y pulsa Guardar cambios.")
fin

funcion sql_elegir_tabla()
    variable i = qt.lista_indice(sql_tablas_lista)
    si i >= 0 y i < longitud(bd_tablas)
        sql_tabla_actual = bd_tablas[i]
        sql_refrescar_columnas()
        sql_cargar_datos()
    fin
fin

funcion sql_conectar(ruta)
    bd_ruta = ruta
    qt.establecer(sql_ruta_campo, ruta)
    intentar
        bd_conn = bd.conectar(ruta)
        sql_refrescar_tablas()
        si bd_v != nulo
            bd_refrescar_tablas()
        fin
        sql_estado_poner("Base de datos abierta: " + ruta)
    atrapar e
        qt.mensaje_error(sql_v, "Base de datos", texto(e))
    fin
fin

funcion sql_abrir()
    variable ruta = qt.pedir_archivo(sql_v, "Abrir base de datos")
    si ruta != "" y ruta != nulo
        sql_conectar(ruta)
    fin
fin

funcion sql_crear()
    variable ruta = qt.guardar_archivo(sql_v, "Nueva base de datos", "base_datos.db")
    si ruta != "" y ruta != nulo
        sql_conectar(ruta)
    fin
fin

funcion sql_ejecutar()
    si bd_conn == nulo
        qt.aviso(sql_v, "SQL", "Abre o crea una base de datos primero")
        retornar nulo
    fin
    variable sql = qt.texto_de(sql_editor)
    si sql == ""
        retornar nulo
    fin
    intentar
        variable s = sql.minusculas()
        si coincide(s, "^ *(select|pragma|with)")
            variable filas = bd.consultar(bd_conn, sql)
            sql_modo = "resultado"
            sql_rids = []
            sql_borrados = []
            sql_cols = []
            si longitud(filas) > 0
                para cada k en filas[0].claves()
                    sql_cols.agregar(k)
                fin
            sino
                sql_cols = ["(sin columnas)"]
            fin
            qt.tabla_definir_columnas(sql_datos, sql_cols)
            para cada fila en filas
                variable valores = []
                para cada c en sql_cols
                    valores.agregar(texto(fila[c]))
                fin
                qt.tabla_agregar(sql_datos, valores)
            fin
            sql_estado_poner("Consulta OK: " + texto(longitud(filas)) + " fila(s).")
        sino
            variable n = bd.ejecutar_sql(bd_conn, sql)
            sql_estado_poner("Ejecutado OK. Filas afectadas: " + texto(n))
            variable previa = sql_tabla_actual
            sql_refrescar_tablas()
            si previa != ""
                variable j = 0
                mientras j < longitud(bd_tablas)
                    si bd_tablas[j] == previa
                        qt.lista_seleccionar(sql_tablas_lista, j)
                        sql_tabla_actual = previa
                    fin
                    j = j + 1
                fin
            fin
            si sql_tabla_actual != ""
                sql_refrescar_columnas()
                sql_cargar_datos()
            fin
        fin
    atrapar e
        sql_estado_poner("Error SQL: " + texto(e))
        qt.mensaje_error(sql_v, "Error SQL", texto(e))
    fin
fin

funcion sql_guardar()
    si sql_modo != "tabla" o sql_tabla_actual == ""
        qt.aviso(sql_v, "Guardar", "Abre una tabla para editar sus datos (no un resultado de consulta)")
        retornar nulo
    fin
    intentar
        para cada rid en sql_borrados
            bd.ejecutar_sql(bd_conn, "DELETE FROM " + sql_tabla_actual + " WHERE rowid = ?", [rid])
        fin
        variable n = qt.tabla_contar_filas(sql_datos)
        variable i = 0
        mientras i < n
            variable valores = []
            para cada c en sql_cols
                variable v = qt.tabla_celda(sql_datos, i, longitud(valores))
                si v == "" y c == "id"
                    v = nulo
                fin
                valores.agregar(v)
            fin
            variable rid = sql_rids[i]
            si rid == nulo
                variable signos = []
                para cada c en sql_cols
                    signos.agregar("?")
                fin
                bd.ejecutar_sql(bd_conn, "INSERT INTO " + sql_tabla_actual + " (" + sql_cols.unir(", ") + ") VALUES (" + signos.unir(", ") + ")", valores)
            sino
                variable asignaciones = []
                para cada c en sql_cols
                    asignaciones.agregar(c + " = ?")
                fin
                valores.agregar(rid)
                bd.ejecutar_sql(bd_conn, "UPDATE " + sql_tabla_actual + " SET " + asignaciones.unir(", ") + " WHERE rowid = ?", valores)
            fin
            i = i + 1
        fin
        sql_cargar_datos()
        sql_estado_poner("Cambios guardados en " + sql_tabla_actual)
    atrapar e
        sql_estado_poner("Error al guardar: " + texto(e))
        qt.mensaje_error(sql_v, "Guardar", texto(e))
    fin
fin

funcion sql_anadir_fila()
    si sql_modo != "tabla" o sql_tabla_actual == ""
        retornar nulo
    fin
    variable vacios = []
    para cada c en sql_cols
        vacios.agregar("")
    fin
    qt.tabla_agregar(sql_datos, vacios)
    sql_rids.agregar(nulo)
    sql_estado_poner("Fila nueva anadida. Escribe los valores y pulsa Guardar cambios.")
fin

funcion sql_quitar_fila()
    variable i = qt.tabla_fila_actual(sql_datos)
    si i < 0 o i >= longitud(sql_rids)
        retornar nulo
    fin
    variable rid = sql_rids[i]
    si rid != nulo
        sql_borrados.agregar(rid)
    fin
    sql_rids = sql_rids[:i] + sql_rids[i + 1:]
    qt.tabla_quitar_fila(sql_datos, i)
    sql_estado_poner("Fila quitada. Pulsa Guardar cambios para aplicar.")
fin

funcion sql_nueva_tabla()
    si bd_conn == nulo
        qt.aviso(sql_v, "SQL", "Abre o crea una base de datos primero")
        retornar nulo
    fin
    variable nombre = sanitizar(qt.pedir_texto(sql_v, "Nueva tabla", "Nombre de la tabla:"))
    si nombre == ""
        retornar nulo
    fin
    intentar
        bd.crear_tabla(bd_conn, nombre, {"id": "INTEGER PRIMARY KEY"})
        sql_refrescar_tablas()
        variable i = 0
        mientras i < longitud(bd_tablas)
            si bd_tablas[i] == nombre
                qt.lista_seleccionar(sql_tablas_lista, i)
            fin
            i = i + 1
        fin
        sql_tabla_actual = nombre
        sql_refrescar_columnas()
        sql_cargar_datos()
        sql_estado_poner("Tabla " + nombre + " creada. Anade columnas a la izquierda.")
    atrapar e
        qt.mensaje_error(sql_v, "Nueva tabla", texto(e))
    fin
fin

funcion sql_eliminar_tabla()
    si bd_conn == nulo o sql_tabla_actual == ""
        qt.aviso(sql_v, "SQL", "Selecciona una tabla")
        retornar nulo
    fin
    si qt.preguntar(sql_v, "Eliminar tabla", "Eliminar la tabla " + sql_tabla_actual + " y todos sus datos?")
        intentar
            bd.ejecutar_sql(bd_conn, "DROP TABLE " + sql_tabla_actual + ")")
            sql_refrescar_tablas()
            sql_estado_poner("Tabla eliminada")
        atrapar e
            qt.mensaje_error(sql_v, "Eliminar tabla", texto(e))
        fin
    fin
fin

funcion sql_anadir_columna()
    si bd_conn == nulo o sql_tabla_actual == ""
        qt.aviso(sql_v, "SQL", "Selecciona una tabla")
        retornar nulo
    fin
    variable nombre = sanitizar(qt.texto_de(sql_col_nombre))
    variable tipo = qt.texto_de(sql_col_tipo)
    si nombre == ""
        retornar nulo
    fin
    intentar
        bd.ejecutar_sql(bd_conn, "ALTER TABLE " + sql_tabla_actual + " ADD COLUMN " + nombre + " " + tipo)
        qt.establecer(sql_col_nombre, "")
        sql_refrescar_columnas()
        sql_cargar_datos()
        sql_estado_poner("Columna " + nombre + " anadida")
    atrapar e
        qt.mensaje_error(sql_v, "Anadir columna", texto(e))
    fin
fin

funcion sql_quitar_columna()
    si bd_conn == nulo o sql_tabla_actual == ""
        retornar nulo
    fin
    variable i = qt.lista_indice(sql_cols_lista)
    si i < 0 o i >= longitud(bd_cols)
        retornar nulo
    fin
    variable nombre = bd_cols[i]["nombre"]
    si nombre == "id"
        qt.aviso(sql_v, "SQL", "La columna id no se puede quitar")
        retornar nulo
    fin
    intentar
        bd.ejecutar_sql(bd_conn, "ALTER TABLE " + sql_tabla_actual + " DROP COLUMN " + nombre)
        sql_refrescar_columnas()
        sql_cargar_datos()
        sql_estado_poner("Columna " + nombre + " quitada")
    atrapar e
        qt.mensaje_error(sql_v, "Quitar columna", texto(e))
    fin
fin

funcion abrir_sql()
    si sql_v != nulo
        qt.ventana_mostrar(sql_v)
        retornar nulo
    fin
    sql_v = qt.ventana_secundaria("Area de trabajo SQL", 1080, 720, app)
    variable e_ruta = qt.etiqueta(sql_v, "Base de datos:")
    qt.colocar(e_ruta, 12, 14)
    sql_ruta_campo = qt.campo(sql_v, "")
    qt.colocar(sql_ruta_campo, 110, 10)
    qt.dimensionar(sql_ruta_campo, 500, 26)
    variable b_abrir = qt.boton(sql_v, "Abrir", sql_abrir)
    qt.colocar(b_abrir, 620, 10)
    qt.dimensionar(b_abrir, 90, 26)
    variable b_crear = qt.boton(sql_v, "Crear", sql_crear)
    qt.colocar(b_crear, 720, 10)
    qt.dimensionar(b_crear, 90, 26)

    variable e_tablas = qt.etiqueta(sql_v, "Tablas")
    qt.colocar(e_tablas, 12, 52)
    sql_tablas_lista = qt.lista(sql_v)
    qt.colocar(sql_tablas_lista, 12, 74)
    qt.dimensionar(sql_tablas_lista, 220, 170)
    qt.lista_evento(sql_tablas_lista, sql_elegir_tabla)
    variable b_refrescar = qt.boton(sql_v, "Refrescar", sql_refrescar_tablas)
    qt.colocar(b_refrescar, 12, 252)
    qt.dimensionar(b_refrescar, 105, 28)
    variable b_nueva_t = qt.boton(sql_v, "Nueva tabla", sql_nueva_tabla)
    qt.colocar(b_nueva_t, 127, 252)
    qt.dimensionar(b_nueva_t, 105, 28)
    variable b_eliminar_t = qt.boton(sql_v, "Eliminar tabla", sql_eliminar_tabla)
    qt.colocar(b_eliminar_t, 12, 286)
    qt.dimensionar(b_eliminar_t, 220, 28)

    variable e_cols = qt.etiqueta(sql_v, "Columnas de la tabla")
    qt.colocar(e_cols, 12, 330)
    sql_cols_lista = qt.lista(sql_v)
    qt.colocar(sql_cols_lista, 12, 352)
    qt.dimensionar(sql_cols_lista, 220, 130)
    sql_col_nombre = qt.campo(sql_v, "")
    qt.colocar(sql_col_nombre, 12, 492)
    qt.dimensionar(sql_col_nombre, 120, 26)
    sql_col_tipo = qt.desplegable(sql_v, ["TEXT", "INTEGER", "REAL", "BLOB"])
    qt.colocar(sql_col_tipo, 142, 492)
    qt.dimensionar(sql_col_tipo, 90, 26)
    variable b_add_col = qt.boton(sql_v, "Anadir columna", sql_anadir_columna)
    qt.colocar(b_add_col, 12, 526)
    qt.dimensionar(b_add_col, 220, 28)
    variable b_del_col = qt.boton(sql_v, "Quitar columna", sql_quitar_columna)
    qt.colocar(b_del_col, 12, 560)
    qt.dimensionar(b_del_col, 220, 28)

    variable e_editor = qt.etiqueta(sql_v, "Editor SQL (escribe codigo y ejecutalo)")
    qt.colocar(e_editor, 250, 52)
    sql_editor = qt.zona_txt(sql_v, 6, "SELECT name FROM sqlite_master WHERE type = 'table'", falso)
    qt.colocar(sql_editor, 250, 74)
    qt.dimensionar(sql_editor, 810, 130)
    variable b_ejecutar = qt.boton(sql_v, "Ejecutar SQL", sql_ejecutar)
    qt.colocar(b_ejecutar, 250, 212)
    qt.dimensionar(b_ejecutar, 130, 30)
    sql_estado = qt.etiqueta(sql_v, "Abre o crea una base de datos para empezar.")
    qt.colocar(sql_estado, 395, 218)
    qt.dimensionar(sql_estado, 665, 24)

    variable e_datos = qt.etiqueta(sql_v, "Datos de la tabla (edita las celdas directamente)")
    qt.colocar(e_datos, 250, 254)
    sql_datos = qt.tabla(sql_v, ["(selecciona una tabla)"])
    qt.colocar(sql_datos, 250, 276)
    qt.dimensionar(sql_datos, 810, 330)
    variable b_guardar = qt.boton(sql_v, "Guardar cambios", sql_guardar)
    qt.colocar(b_guardar, 250, 616)
    qt.dimensionar(b_guardar, 150, 30)
    variable b_add_fila = qt.boton(sql_v, "Anadir fila", sql_anadir_fila)
    qt.colocar(b_add_fila, 412, 616)
    qt.dimensionar(b_add_fila, 130, 30)
    variable b_del_fila = qt.boton(sql_v, "Quitar fila", sql_quitar_fila)
    qt.colocar(b_del_fila, 554, 616)
    qt.dimensionar(b_del_fila, 130, 30)

    si bd_conn != nulo
        qt.establecer(sql_ruta_campo, bd_ruta)
        sql_refrescar_tablas()
    fin
    qt.ventana_mostrar(sql_v)
    consola("Area de trabajo SQL abierta")
fin

funcion abrir_bd()
    si bd_v != nulo
        intentar
            qt.ventana_cerrar(bd_v)
        atrapar e
            bd_v = nulo
        fin
    fin
    bd_v = qt.ventana_secundaria("Base de datos SQLite", 780, 540, app)
    variable m = qt.marco_plano(bd_v, "#f0f0f0", "#c8c8c8")
    qt.colocar(m, 0, 0)
    qt.dimensionar(m, 780, 540)
    variable e1 = qt.etiqueta(m, "Archivo SQLite:")
    qt.colocar(e1, 10, 8)
    bd_ruta_campo = qt.campo(m)
    qt.colocar(bd_ruta_campo, 120, 6)
    qt.dimensionar(bd_ruta_campo, 420, 24)
    variable b_nueva = qt.boton(m, "Nueva", bd_nueva)
    qt.colocar(b_nueva, 550, 6)
    qt.dimensionar(b_nueva, 90, 28)
    variable b_abrir = qt.boton(m, "Abrir", bd_abrir)
    qt.colocar(b_abrir, 650, 6)
    qt.dimensionar(b_abrir, 90, 28)
    variable e2 = qt.etiqueta(m, "Tablas:")
    qt.colocar(e2, 10, 42)
    bd_tablas_lista = qt.lista(m)
    qt.colocar(bd_tablas_lista, 10, 64)
    qt.dimensionar(bd_tablas_lista, 220, 150)
    qt.lista_evento(bd_tablas_lista, bd_elegir_tabla)
    variable e3 = qt.etiqueta(m, "Columnas (nombre  tipo):")
    qt.colocar(e3, 250, 42)
    bd_cols_lista = qt.lista(m)
    qt.colocar(bd_cols_lista, 250, 64)
    qt.dimensionar(bd_cols_lista, 270, 150)
    variable e4 = qt.etiqueta(m, "Nueva tabla:")
    qt.colocar(e4, 10, 226)
    bd_nueva_tabla = qt.campo(m)
    qt.colocar(bd_nueva_tabla, 120, 224)
    qt.dimensionar(bd_nueva_tabla, 150, 24)
    variable b_crear = qt.boton(m, "Crear tabla", bd_crear_tabla)
    qt.colocar(b_crear, 280, 224)
    qt.dimensionar(b_crear, 120, 28)
    variable e5 = qt.etiqueta(m, "Columna:")
    qt.colocar(e5, 10, 258)
    bd_col_nombre = qt.campo(m)
    qt.colocar(bd_col_nombre, 80, 256)
    qt.dimensionar(bd_col_nombre, 130, 24)
    bd_col_tipo = qt.desplegable(m, ["TEXT", "INTEGER", "REAL", "BLOB"])
    qt.colocar(bd_col_tipo, 220, 256)
    qt.dimensionar(bd_col_tipo, 110, 24)
    variable b_acol = qt.boton(m, "Anadir columna", bd_anadir_columna)
    qt.colocar(b_acol, 340, 256)
    qt.dimensionar(b_acol, 140, 28)
    variable b_qcol = qt.boton(m, "Quitar columna", bd_quitar_columna)
    qt.colocar(b_qcol, 490, 256)
    qt.dimensionar(b_qcol, 140, 28)
    variable b_sql = qt.boton(m, "Ver SQL", bd_ver_sql)
    qt.colocar(b_sql, 10, 300)
    qt.dimensionar(b_sql, 110, 30)
    variable b_gen = qt.boton(m, "Codigo raiz", bd_generar)
    qt.colocar(b_gen, 130, 300)
    qt.dimensionar(b_gen, 120, 30)
    variable b_vinc = qt.boton(m, "Vincular al control seleccionado", bd_vincular)
    qt.colocar(b_vinc, 260, 300)
    qt.dimensionar(b_vinc, 220, 30)
    variable b_cerrar = qt.boton(m, "Cerrar", funcion()
        qt.ventana_cerrar(bd_v)
    fin)
    qt.colocar(b_cerrar, 490, 300)
    qt.dimensionar(b_cerrar, 100, 30)
    consola("Ventana de base de datos abierta")
fin

funcion tbl_refrescar()
    qt.lista_vaciar(tbl_lista)
    variable i = 0
    mientras i < longitud(tbl_cols_n)
        qt.lista_agregar(tbl_lista, tbl_cols_n[i] + "  |  " + tbl_cols_t[i])
        i = i + 1
    fin
fin

funcion tbl_elegir()
    tbl_indice = qt.lista_indice(tbl_lista)
    si tbl_indice >= 0 y tbl_indice < longitud(tbl_cols_n)
        qt.establecer(tbl_nombre, tbl_cols_n[tbl_indice])
        qt.establecer(tbl_titulo, tbl_cols_t[tbl_indice])
    fin
fin

funcion tbl_anadir()
    variable n = sanitizar(qt.texto_de(tbl_nombre))
    variable t = qt.texto_de(tbl_titulo)
    si n == ""
        n = "columna" + texto(longitud(tbl_cols_n) + 1)
    fin
    si t == ""
        t = n
    fin
    tbl_cols_n.agregar(n)
    tbl_cols_t.agregar(t)
    tbl_refrescar()
fin

funcion tbl_quitar()
    si tbl_indice >= 0 y tbl_indice < longitud(tbl_cols_n)
        tbl_cols_n.quitar_en(tbl_indice)
        tbl_cols_t.quitar_en(tbl_indice)
        tbl_refrescar()
    fin
fin

funcion tbl_aplicar()
    si tbl_edit == nulo
        retornar nulo
    fin
    tbl_edit["columnas"] = tbl_cols_n
    tbl_edit["titulos"] = tbl_cols_t
    dibujar()
    qt.aviso(app, "Tabla", "Columnas aplicadas a " + tbl_edit["nombre"])
    consola("Tabla editada: " + tbl_edit["nombre"])
fin

funcion editar_tabla()
    variable c = control_por_nombre(seleccion)
    si c == nulo o c["tipo"] != "tabla"
        retornar nulo
    fin
    tbl_edit = c
    tbl_cols_n = []
    tbl_cols_t = []
    para cada n en c["columnas"]
        tbl_cols_n.agregar(n)
    fin
    para cada t en c["titulos"]
        tbl_cols_t.agregar(t)
    fin
    si tbl_v != nulo
        intentar
            qt.ventana_cerrar(tbl_v)
        atrapar e
            tbl_v = nulo
        fin
    fin
    tbl_v = qt.ventana_secundaria("Editar tabla " + c["nombre"], 580, 400, app)
    variable m = qt.marco_plano(tbl_v, "#f0f0f0", "#c8c8c8")
    qt.colocar(m, 0, 0)
    qt.dimensionar(m, 580, 400)
    variable e1 = qt.etiqueta(m, "Columnas (nombre  |  titulo):")
    qt.colocar(e1, 10, 8)
    tbl_lista = qt.lista(m)
    qt.colocar(tbl_lista, 10, 30)
    qt.dimensionar(tbl_lista, 310, 190)
    qt.lista_evento(tbl_lista, tbl_elegir)
    variable e2 = qt.etiqueta(m, "Nombre:")
    qt.colocar(e2, 340, 30)
    tbl_nombre = qt.campo(m)
    qt.colocar(tbl_nombre, 340, 50)
    qt.dimensionar(tbl_nombre, 220, 24)
    variable e3 = qt.etiqueta(m, "Titulo:")
    qt.colocar(e3, 340, 84)
    tbl_titulo = qt.campo(m)
    qt.colocar(tbl_titulo, 340, 104)
    qt.dimensionar(tbl_titulo, 220, 24)
    variable b_anadir = qt.boton(m, "Anadir", tbl_anadir)
    qt.colocar(b_anadir, 340, 140)
    qt.dimensionar(b_anadir, 100, 28)
    variable b_quitar = qt.boton(m, "Quitar", tbl_quitar)
    qt.colocar(b_quitar, 460, 140)
    qt.dimensionar(b_quitar, 100, 28)
    variable b_ok = qt.boton(m, "Aplicar", tbl_aplicar)
    qt.colocar(b_ok, 340, 180)
    qt.dimensionar(b_ok, 220, 30)
    tbl_refrescar()
    consola("Editando tabla " + c["nombre"])
fin

funcion editar_objeto()
    variable c = control_por_nombre(seleccion)
    si c != nulo y c["tipo"] == "tabla"
        editar_tabla()
        retornar nulo
    fin
    editar_seleccionado()
fin

funcion editar_seleccionado()
    variable c = control_por_nombre(seleccion)
    si c != nulo
        abrir_pestana_control(c["nombre"])
        retornar nulo
    fin
    variable v = ventana_actual()
    si v != nulo
        abrir_pestana_ventana(v["nombre"])
    fin
fin

funcion ejecutar_proyecto()
    variable codigo = generar()
    escribir_archivo(ruta_app, codigo)
    variable ruta_consola = ruta_actual() + "/consola.txt"
    ruta_consola_global = ruta_consola
    lineas_consola = 0
    intentar
        ejecutar_app(ruta_app, ruta_consola)
        si timer_consola != nulo
            qt.temporizador_cancelar(app, timer_consola)
        fin
        timer_consola = qt.temporizador(app, 600, leer_consola, verdadero)
        consola("Aplicacion ejecutada: " + ruta_app)
        consola("La salida del codigo se muestra aqui (consola.txt).")
    atrapar e
        qt.mensaje_error(app, "Error", "No se pudo ejecutar la aplicacion: " + texto(e))
        qt.consola_error(area_consola, "Error al ejecutar la aplicacion: " + texto(e))
    fin
fin

variable ruta_consola_global = nulo
variable lineas_consola = 0
variable timer_consola = nulo

funcion leer_consola(ruta = nulo)
    variable ruta_consola = ruta
    si ruta == nulo
        ruta_consola = ruta_consola_global
    fin
    si ruta_consola == nulo
        ruta_consola = ruta_actual() + "/consola.txt"
    fin
    si existe_archivo(ruta_consola)
        variable contenido = leer_archivo(ruta_consola)
        variable lineas = contenido.separar("\n")
        si longitud(lineas) > lineas_consola
            variable i = lineas_consola
            mientras i < longitud(lineas)
                si lineas[i] != ""
                    consola(lineas[i])
                fin
                i = i + 1
            fin
            lineas_consola = longitud(lineas)
        fin
    fin
fin

funcion _python_con_pyinstaller()
    variable candidatos = ["py", "py -3", "python", "python3"]
    para cada cand en candidatos
        variable p = ejecutar(cand + " -m PyInstaller --version")
        si p["codigo"] == 0 y p["salida"] != ""
            retornar cand
        fin
    fin
    variable local = obtener_variable_entorno("LOCALAPPDATA")
    si local != nulo
        variable base = local + "/Programs/Python"
        si existe_archivo(base)
            para cada carpeta en listar_carpeta(base)
                variable cand = base + "/" + carpeta + "/python.exe"
                si existe_archivo(cand)
                    variable p = ejecutar(texto_comillas(cand) + " -m PyInstaller --version")
                    si p["codigo"] == 0 y p["salida"] != ""
                        retornar cand
                    fin
                fin
            fin
        fin
    fin
    retornar ""
fin

funcion _python_base()
    variable candidatos = ["py", "py -3", "python", "python3"]
    para cada cand en candidatos
        variable p = ejecutar(cand + " --version")
        si p["codigo"] == 0 y p["salida"] != ""
            retornar cand
        fin
    fin
    retornar ""
fin

funcion compilar_proyecto()
    variable nombre = sanitizar(ventana_titulo)
    si nombre == "objeto"
        nombre = "MiApp"
    fin
    variable carpeta = carpeta_proyecto
    si carpeta == ""
        carpeta = ruta_actual() + "/dist_codice"
    fin
    crear_carpeta(carpeta)
    escribir_archivo(carpeta + "/app.codice", generar())
    # Lanzador: el exe ES el interprete con la app dentro (sin exes anidados).
    variable lanzador = [
        "import os, sys, traceback",
        "base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))",
        "try:",
        "    from interprete.nucleo import ejecutar_archivo",
        "    ejecutar_archivo(os.path.join(base, 'app.codice'))",
        "except Exception:",
        "    destino = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))",
        "    f = open(os.path.join(destino, 'error_app.log'), 'w', encoding='utf-8')",
        "    f.write(traceback.format_exc())",
        "    f.close()",
        "    raise",
    ]
    escribir_archivo(carpeta + "/lanzador.py", lanzador.unir("\n"))
    # Python portatil incluido: compilar sin Python del sistema.
    variable portatil = ""
    variable cand1 = carpeta_de(ruta_ejecutable()) + "/python_portatil/python.exe"
    consola("Buscando compilador portatil en: " + cand1)
    si existe_archivo(cand1)
        portatil = cand1
        consola("Compilador portatil encontrado: sin Python del sistema")
    fin
    si portatil == ""
        variable cand2 = qt.ruta_recurso("build/python_portatil/python.exe")
        si existe_archivo(cand2)
            portatil = cand2
        fin
    fin
    variable python_cmd = ""
    si portatil != ""
        python_cmd = texto_comillas(portatil)
    sino
        variable python = _python_con_pyinstaller()
        si python == ""
            variable pybase = _python_base()
            si pybase != ""
                si qt.preguntar(app, "Compilar", "Se encontro Python pero falta PyInstaller. Instalarlo ahora con pip?")
                    consola("Instalando PyInstaller (puede tardar un minuto)...")
                    variable inst = ejecutar(pybase + " -m pip install pyinstaller")
                    consola(inst["salida"])
                    python = _python_con_pyinstaller()
                fin
            fin
        fin
        si python == ""
            consola("No se encontro Python con PyInstaller en el sistema.")
            qt.mensaje_error(app, "Compilar", "Para compilar necesitas Python con PyInstaller instalado en el sistema.\nInstala Python desde python.org y luego ejecuta: pip install pyinstaller")
            retornar nulo
        fin
        python_cmd = python
        si " " en python
            python_cmd = texto_comillas(python)
        fin
    fin
    # Fuentes del interprete para que PyInstaller las analice: carpeta junto
    # al ejecutable (release) o raiz del proyecto (modo fuente).
    variable raiz_fuentes = carpeta_de(ruta_ejecutable())
    si no existe_archivo(raiz_fuentes + "/interprete")
        raiz_fuentes = carpeta_de(qt.ruta_recurso("librerias").reemplazar("\\", "/"))
    fin
    variable sep = ";"
    si plataforma() != "windows"
        sep = ":"
    fin
    variable argumentos = [
        "--noconfirm", "--onefile", "--windowed",
        "--name", nombre,
        "--paths", texto_comillas(raiz_fuentes),
        "--add-data", texto_comillas(carpeta + "/app.codice" + sep + "."),
        "--add-data", texto_comillas(qt.ruta_recurso("librerias") + sep + "librerias"),
        "--add-data", texto_comillas(qt.ruta_recurso("assets") + sep + "assets"),
        "--distpath", texto_comillas(carpeta + "/dist"),
        "--workpath", texto_comillas(carpeta + "/build"),
        "--specpath", texto_comillas(carpeta),
        texto_comillas(carpeta + "/lanzador.py"),
    ]
    # Imports perezosos del interprete: PyInstaller no los ve solo.
    variable ocultos = ["interprete", "interprete.nucleo", "interprete.interprete",
        "interprete.parser", "interprete.lexer", "interprete.entorno",
        "interprete.valores", "interprete.errores", "interprete.sql",
        "interprete.pdf", "interprete.gui"]
    si motor == "Qt6"
        ocultos.agregar("interprete.qt")
        # Solo QtCore/QtGui/QtWidgets: excluir el Qt que no se usa.
        variable excluir = ["PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets",
            "PySide6.Qt3DCore", "PySide6.Qt3DRender", "PySide6.Qt3DInput",
            "PySide6.QtQuick", "PySide6.QtQuickWidgets", "PySide6.QtQml",
            "PySide6.QtCharts", "PySide6.QtDataVisualization", "PySide6.QtMultimedia",
            "PySide6.QtMultimediaWidgets", "PySide6.QtBluetooth", "PySide6.QtNfc",
            "PySide6.QtPositioning", "PySide6.QtLocation", "PySide6.QtSensors",
            "PySide6.QtSerialPort", "PySide6.QtRemoteObjects", "PySide6.QtScxml",
            "PySide6.QtStateMachine", "PySide6.QtTextToSpeech", "PySide6.QtPdf",
            "PySide6.QtPdfWidgets", "PySide6.QtHttpServer", "PySide6.QtWebSockets",
            "PySide6.QtWebChannel", "PySide6.QtNetworkAuth", "PySide6.QtSpatialAudio",
            "PySide6.QtGraphs", "PySide6.QtDesigner", "PySide6.QtHelp",
            "PySide6.QtUiTools", "PySide6.QtTest"]
        para cada m en excluir
            argumentos.agregar("--exclude-module")
            argumentos.agregar(m)
        fin
    sino
        argumentos.agregar("--exclude-module")
        argumentos.agregar("PySide6")
    fin
    para cada m en ocultos
        argumentos.agregar("--hidden-import")
        argumentos.agregar(m)
    fin
    variable partes = [python_cmd, "-m", "PyInstaller"]
    para cada a en argumentos
        partes.agregar(a)
    fin
    variable comando = partes.unir(" ")
    consola("Compilando " + nombre + ".exe (puede tardar unos minutos)...")
    variable salida = ejecutar(comando)
    variable exe = carpeta + "/dist/" + nombre + ".exe"
    si salida["codigo"] == 0 y existe_archivo(exe)
        consola("Compilado: " + exe)
        qt.aviso(app, "Compilar", "Proyecto compilado en:\n" + exe)
    sino
        variable err = salida["error"]
        si longitud(err) > 1500
            err = err.subtexto(longitud(err) - 1500, longitud(err))
        fin
        consola("FALLO al compilar (codigo " + texto(salida["codigo"]) + ")")
        consola(err)
        qt.mensaje_error(app, "Compilar", "No se pudo compilar. Revisa la consola de salida.")
    fin
fin

# ==================================================================
# Archivos
# ==================================================================
funcion nuevo_proyecto()
    ventanas = []
    contador_ventanas = 0
    contador = 0
    archivo_proyecto = nulo
    carpeta_proyecto = ""
    crear_ventana()
    consola("Proyecto nuevo")
fin

funcion carpeta_de(ruta)
    variable ruta = ruta.reemplazar("\\", "/")
    variable partes = ruta.separar("/")
    variable i = longitud(partes) - 1
    variable resultado = ""
    variable j = 0
    mientras j < i
        resultado = resultado + partes[j] + "/"
        j = j + 1
    fin
    retornar resultado
fin

funcion cargar_proyecto(ruta)
    variable datos = datos_json.decodificar(leer_archivo(ruta))
    si "ventanas" en datos
        ventanas = datos["ventanas"]
    sino
        ventanas = [{
            "numero": 1,
            "nombre": "ventana1",
            "titulo": datos["titulo"],
            "ancho": datos["ancho"],
            "alto": datos["alto"],
            "codigo_iniciar": datos["codigo_iniciar"],
            "controles": datos["controles"],
        }]
    fin
    contador_ventanas = longitud(ventanas)
    contador = 0
    variable i = 0
    mientras i < longitud(ventanas)
        variable j = 0
        mientras j < longitud(ventanas[i]["controles"])
            variable n = ventanas[i]["controles"][j]["nombre"]
            variable k = longitud(n) - 1
            variable num = ""
            mientras k >= 0 y coincide(n.subtexto(k, k + 1), "^[0-9]$")
                num = n.subtexto(k, k + 1) + num
                k = k - 1
            fin
            si num != "" y entero(num) > contador
                contador = entero(num)
            fin
            j = j + 1
        fin
        i = i + 1
    fin
    ventana_activa = ventanas[0]["numero"]
    archivo_proyecto = ruta
    carpeta_proyecto = carpeta_de(ruta)
    sincronizar_ventana()
    actualizar_barra_ventanas()
    consola("Proyecto abierto: " + ruta)
fin

funcion usar_plantilla(nombre)
    variable ruta = qt.ruta_recurso("plantillas/" + nombre + ".json")
    si no existe_archivo(ruta)
        qt.aviso(app, "Plantillas", "No se encontro la plantilla: " + nombre)
        retornar nulo
    fin
    cargar_proyecto(ruta)
    archivo_proyecto = nulo
    carpeta_proyecto = ""
    consola("Plantilla cargada: " + nombre)
fin

funcion aplicar_inicio()
    variable nombre = sanitizar(qt.texto_de(ini_nombre))
    si nombre == ""
        nombre = "MiProyecto"
    fin
    variable carpeta = qt.texto_de(ini_carpeta)
    si carpeta == ""
        carpeta = ruta_actual()
    fin
    si app_tipo == "Calculadora"
        nombre = "Calculadora"
    sino si app_tipo == "Contabilidad"
        nombre = "Contabilidad"
    sino si app_tipo == "Clientes SQL"
        nombre = "ClientesSQL"
    fin
    intentar
        crear_carpeta(carpeta)
    atrapar e
        consola("No se pudo crear la carpeta: " + texto(e))
    fin
    variable sel = qt.lista_texto(ini_lista, qt.lista_indice(ini_lista))
    si sel != "Proyecto en blanco"
        usar_plantilla(sel.reemplazar("Plantilla: ", ""))
    fin
    solucion_nombre = nombre
    archivo_proyecto = carpeta + "/" + nombre + ".cdproj"
    carpeta_proyecto = carpeta
    guardar_proyecto()
    eleccion_inicio = sel
    consola("Proyecto " + nombre + " creado en " + carpeta)
fin

funcion solicitar_app_tipo(d)
    variable tipos = ["Blanco", "Calculadora", "Contabilidad", "Clientes SQL"]
    variable sel = qt.desplegable(d, tipos, funcion()
        consola("Tipo seleccionado: " + qt.texto_de(sel))
    fin)
    return sel
fin
funcion elegir_inicio()
    variable d = qt.dialogo("Nuevo Proyecto", 680, 540)
    qt.colocar(d, 60, 40)
    qt.dimensionar(d, 640, 500)
    variable e0 = qt.etiqueta(d, "Nombre del proyecto:")
    qt.colocar(e0, 16, 12)
    variable ini_nombre_w = qt.campo(d, "MiProyecto")
    ini_nombre = ini_nombre_w
    qt.colocar(ini_nombre_w, 180, 8)
    qt.dimensionar(ini_nombre_w, 420, 26)
    variable e1 = qt.etiqueta(d, "Tipo de aplicacion:")
    qt.colocar(e1, 16, 46)
    variable app_tipo_w = qt.desplegable(d, ["Blanco", "Calculadora", "Contabilidad", "Clientes SQL"], funcion()
        consola("Tipo seleccionado: " + qt.texto_de(app_tipo_w))
    fin)
    qt.colocar(app_tipo_w, 180, 42)
    qt.dimensionar(app_tipo_w, 420, 26)
    variable e2 = qt.etiqueta(d, "Carpeta donde crearlo:")
    qt.colocar(e2, 16, 82)
    variable ini_carpeta_w = qt.campo(d, ruta_actual())
    ini_carpeta = ini_carpeta_w
    qt.colocar(ini_carpeta_w, 180, 78)
    qt.dimensionar(ini_carpeta_w, 330, 26)
    variable b_examinar = qt.boton(d, "Examinar...", funcion()
        variable c = qt.pedir_carpeta(d, "Elegir carpeta del proyecto")
        si c != ""
            qt.establecer(ini_carpeta_w, c)
        fin
    fin)
    qt.colocar(b_examinar, 518, 78)
    qt.dimensionar(b_examinar, 100, 26)
    variable e3 = qt.etiqueta(d, "Plantilla:")
    qt.colocar(e3, 16, 120)
    variable ini_lista_w = qt.lista(d)
    ini_lista = ini_lista_w
    qt.colocar(ini_lista_w, 16, 144)
    qt.dimensionar(ini_lista_w, 640, 260)
    qt.lista_agregar(ini_lista_w, "Proyecto en blanco")
    variable carpeta = qt.ruta_recurso("plantillas")
    si existe_archivo(carpeta)
        para cada f en listar_carpeta(carpeta)
            si coincide(f, "\\.json$")
                qt.lista_agregar(ini_lista_w, "Plantilla: " + f.reemplazar(".json", ""))
            fin
        fin
    fin
    qt.lista_seleccionar(ini_lista_w, 0)
    variable b_crear = qt.boton(d, "Crear proyecto", funcion()
        app_tipo = qt.texto_de(app_tipo_w)
        aplicar_inicio()
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_crear, 16, 420)
    qt.dimensionar(b_crear, 150, 34)
    variable b_cancelar = qt.boton(d, "Cancelar", funcion()
        eleccion_inicio = ""
        qt.ventana_cerrar(d)
    fin)
    qt.colocar(b_cancelar, 180, 420)
    qt.dimensionar(b_cancelar, 130, 34)
    qt.ejecutar(d)
fin

funcion abrir_proyecto()
    variable ruta = qt.pedir_archivo(app, "Abrir proyecto")
    si ruta == ""
        retornar nulo
    fin
    intentar
        cargar_proyecto(ruta)
    atrapar e
        qt.mensaje_error(app, "Error", "No se pudo abrir el proyecto: " + texto(e))
    fin
fin

funcion guardar_proyecto()
    guardar_ventana()
    variable ruta = archivo_proyecto
    si ruta == nulo
        ruta = qt.guardar_archivo(app, "Guardar proyecto", "mi_proyecto.cdproj")
        si ruta == ""
            retornar nulo
        fin
    fin
    variable datos = {"ventanas": ventanas}
    escribir_archivo(ruta, json_codificar(datos, verdadero))
    archivo_proyecto = ruta
    carpeta_proyecto = carpeta_de(ruta)
    consola("Proyecto guardado en " + ruta)
fin

funcion guardar_proyecto_como()
    archivo_proyecto = nulo
    guardar_proyecto()
fin

funcion acerca_de()
    qt.mensaje(app, "Acerca de Codice Designer",
                "Codice Designer 1.0\nDisenio visual de aplicaciones de escritorio\n" +
                "con el lenguaje Codice.\n\nDoble clic en un control para escribir su codigo.")
fin

# ==================================================================
# Construccion de la interfaz
# ==================================================================
funcion al_redimensionar()
    # Layout adaptativo: nada de espacio muerto al cambiar el tamanio.
    si barra == nulo o tela_diseno == nulo
        retornar nulo
    fin
    variable geo = qt.geometria(app)
    variable ancho = geo[2]
    variable alto = geo[3]
    si ancho < 900
        ancho = 900
    fin
    si alto < 620
        alto = 620
    fin
    variable central_alto = alto - BARRA_ALTO - CONSOLA_ALTO
    variable central_ancho = ancho - 104 - 380
    qt.dimensionar(barra, ancho, BARRA_ALTO)
    qt.colocar(etiqueta_motor, ancho - 200, 18)
    qt.colocar(selector_motor, ancho - 140, 12)
    qt.dimensionar(paleta, 104, central_alto)
    qt.dimensionar(arbol_herramientas, 96, central_alto - 30)
    qt.colocar(cuaderno_docs, 104, BARRA_ALTO)
    qt.dimensionar(cuaderno_docs, central_ancho, central_alto)
    qt.colocar(tela_diseno, 0, 0)
    qt.dimensionar(tela_diseno, central_ancho - 8, central_alto - 68)
    qt.colocar(barra_ventanas, 0, central_alto - 66)
    qt.dimensionar(barra_ventanas, central_ancho - 8, 34)
    qt.colocar(panel, ancho - 380, BARRA_ALTO)
    qt.dimensionar(panel, 380, central_alto)
    qt.dimensionar(pestanas_panel, 368, central_alto - 30)
    qt.colocar(marco_consola, 0, BARRA_ALTO + central_alto)
    qt.dimensionar(marco_consola, ancho, CONSOLA_ALTO)
    qt.dimensionar(area_consola, ancho - 16, CONSOLA_ALTO - 34)
    qt.colocar(boton_limpiar_consola, ancho - 120, 2)
    dibujar()
fin

app = qt.aplicacion("Codice Designer", 1280, 860)

# ---- barra de opciones (toolbar) ----
barra = qt.marco_plano(app, "#f0f0f0", "#c8c8c8")
qt.colocar(barra, 0, 0)
qt.dimensionar(barra, 1280, BARRA_ALTO)

funcion boton_accion(icono, etiqueta, accion, x)
    variable ruta = qt.ruta_recurso("assets/iconos/" + icono + ".png")
    variable b = qt.boton_icono(barra, ruta, etiqueta, accion)
    qt.colocar(b, x, 6)
    qt.dimensionar(b, 96, 40)
    retornar b
fin

boton_accion("nuevo", "Nuevo", nuevo_proyecto, 8)
boton_accion("abrir", "Abrir", abrir_proyecto, 108)
boton_accion("guardar", "Guardar", guardar_proyecto, 208)
boton_accion("ventana", "Ventana", crear_ventana, 308)
boton_accion("compilar", "Compilar", compilar_proyecto, 408)
boton_accion("ver", "Ver", mostrar_codigo, 508)
boton_accion("ejecutar", "Ejecutar", ejecutar_proyecto, 608)

variable etiqueta_motor = qt.etiqueta(barra, "Motor:")
qt.colocar(etiqueta_motor, 720, 18)
selector_motor = qt.desplegable(barra, ["Qt6", "Tkinter"], funcion()
    intentar
        motor = qt.texto_de(selector_motor)
        consola("Motor seleccionado: " + motor)
    atrapar e
        # el control aun no esta asignado
    fin
fin)
qt.colocar(selector_motor, 780, 12)
qt.dimensionar(selector_motor, 150, 28)

# ---- paleta de controles ----
paleta = qt.caja(app, "Controles")
qt.colocar(paleta, 0, BARRA_ALTO)
qt.dimensionar(paleta, 104, LIENZO_ALTO)

arbol_herramientas = qt.arbol(paleta)
qt.colocar(arbol_herramientas, 4, 22)
qt.dimensionar(arbol_herramientas, 96, LIENZO_ALTO - 30)

funcion nodo_herramienta(texto, padre)
    retornar qt.arbol_agregar_id(arbol_herramientas, padre, texto)
fin

protegido = verdadero
variable cat_general = nodo_herramienta("General", "")
nodo_herramienta("Boton", cat_general)
nodo_herramienta("Etiqueta", cat_general)
nodo_herramienta("Campo", cat_general)
nodo_herramienta("Area de texto", cat_general)
nodo_herramienta("Casilla", cat_general)
nodo_herramienta("Boton de opcion", cat_general)
nodo_herramienta("Desplegable", cat_general)
nodo_herramienta("Escala", cat_general)
nodo_herramienta("Barra de progreso", cat_general)
nodo_herramienta("Separador", cat_general)
nodo_herramienta("Imagen", cat_general)
nodo_herramienta("Lienzo", cat_general)

variable cat_contenedores = nodo_herramienta("Contenedores", "")
nodo_herramienta("Marco", cat_contenedores)
nodo_herramienta("Panel", cat_contenedores)
nodo_herramienta("Pestanas", cat_contenedores)

variable cat_datos = nodo_herramienta("Datos", "")
nodo_herramienta("Lista", cat_datos)
nodo_herramienta("Tabla", cat_datos)
nodo_herramienta("Reporte", cat_datos)
nodo_herramienta("Arbol", cat_datos)
nodo_herramienta("Reporte_Titulo", cat_datos)
nodo_herramienta("Reporte_Subtitulo", cat_datos)
nodo_herramienta("Reporte_Tabla", cat_datos)
nodo_herramienta("Reporte_Pie", cat_datos)
protegido = falso

qt.arbol_expander(arbol_herramientas)
qt.arbol_evento(arbol_herramientas, al_seleccionar_herramienta)

# ---- lienzo de diseño dentro de pestañas de documento ----
cuaderno_docs = qt.pestanas(app)
qt.colocar(cuaderno_docs, 104, BARRA_ALTO)
qt.dimensionar(cuaderno_docs, LIENZO_ANCHO, LIENZO_ALTO)
pagina_diseno = qt.pestana(cuaderno_docs, "Mi aplicación")
tela_diseno = qt.lienzo(pagina_diseno, LIENZO_ANCHO, LIENZO_ALTO, "#fafafa")
qt.colocar(tela_diseno, 0, 0)
qt.dimensionar(tela_diseno, LIENZO_ANCHO, LIENZO_ALTO)
barra_ventanas = qt.marco_plano(pagina_diseno, "#e8e8e8", "#c8c8c8")
qt.colocar(barra_ventanas, 0, LIENZO_ALTO - 36)
qt.dimensionar(barra_ventanas, LIENZO_ANCHO, 34)

# ---- panel derecho con pestanas ----
panel = qt.caja(app, "Propiedades")
qt.colocar(panel, 900, BARRA_ALTO)
qt.dimensionar(panel, 380, LIENZO_ALTO)

pestanas_panel = qt.pestanas(panel)
qt.colocar(pestanas_panel, 6, 22)
qt.dimensionar(pestanas_panel, 368, LIENZO_ALTO - 30)
marco_diseno = qt.pestana(pestanas_panel, "Diseno")
marco_codigo = qt.pestana(pestanas_panel, "Codigo")
marco_explorador = qt.pestana(pestanas_panel, "Explorador")

funcion etiqueta_panel(contenedor, texto_, x, y)
    variable e = qt.etiqueta(contenedor, texto_)
    qt.colocar(e, x, y)
    retornar e
fin

funcion campo_panel(contenedor, x, y, ancho_)
    variable c = qt.campo(contenedor)
    qt.colocar(c, x, y)
    qt.dimensionar(c, ancho_, 24)
    retornar c
fin

funcion boton_panel(contenedor, texto_, accion, x, y, ancho_)
    variable b = qt.boton(contenedor, texto_, accion)
    qt.colocar(b, x, y)
    qt.dimensionar(b, ancho_, 28)
    retornar b
fin

# -- pestana Diseno --
boton_panel(marco_diseno, "Nueva ventana", crear_ventana, 10, 8, 140)
boton_panel(marco_diseno, "Eliminar ventana", eliminar_ventana, 160, 8, 130)

etiqueta_panel(marco_diseno, "Ventana", 10, 50)
etiqueta_panel(marco_diseno, "Titulo:", 10, 72)
w_titulo = campo_panel(marco_diseno, 70, 70, 286)
etiqueta_panel(marco_diseno, "Ancho:", 10, 102)
w_ancho = campo_panel(marco_diseno, 60, 100, 90)
etiqueta_panel(marco_diseno, "Alto:", 160, 102)
w_alto = campo_panel(marco_diseno, 210, 100, 90)
boton_panel(marco_diseno, "Aplicar ventana", aplicar_ventana, 10, 132, 140)

etiqueta_panel(marco_diseno, "Control seleccionado", 10, 168)
etiqueta_panel(marco_diseno, "Nombre:", 10, 190)
p_nombre = campo_panel(marco_diseno, 70, 188, 286)
etiqueta_panel(marco_diseno, "Texto:", 10, 220)
p_texto = campo_panel(marco_diseno, 70, 218, 286)
etiqueta_panel(marco_diseno, "X:", 10, 250)
p_x = campo_panel(marco_diseno, 30, 248, 80)
etiqueta_panel(marco_diseno, "Y:", 120, 250)
p_y = campo_panel(marco_diseno, 150, 248, 80)
etiqueta_panel(marco_diseno, "Ancho:", 240, 250)
p_ancho = campo_panel(marco_diseno, 295, 248, 70)
etiqueta_panel(marco_diseno, "Alto:", 10, 280)
p_alto = campo_panel(marco_diseno, 40, 278, 70)
boton_panel(marco_diseno, "Aplicar", aplicar_propiedades, 140, 278, 100)
boton_panel(marco_diseno, "Eliminar control", borrar_control, 250, 278, 110)

# -- propiedades especificas por tipo de objeto --
p_extra = etiqueta_panel(marco_diseno, "Propiedades del objeto", 10, 320)
e_columnas = etiqueta_panel(marco_diseno, "Columnas:", 10, 348)
p_columnas = qt.campo(marco_diseno, "")
qt.colocar(p_columnas, 90, 344)
qt.dimensionar(p_columnas, 266, 24)
e_elementos = etiqueta_panel(marco_diseno, "Elementos:", 10, 380)
p_elementos = qt.zona_txt(marco_diseno, 3, "", falso)
qt.colocar(p_elementos, 90, 376)
qt.dimensionar(p_elementos, 266, 60)
b_vincular = qt.boton(marco_diseno, "Vincular BD", vincular_objeto_bd)
qt.colocar(b_vincular, 10, 446)
qt.dimensionar(b_vincular, 120, 28)
p_vinculo = qt.etiqueta(marco_diseno, "Sin vinculo")
qt.colocar(p_vinculo, 140, 450)
qt.dimensionar(p_vinculo, 220, 24)
b_editar_tabla = qt.boton(marco_diseno, "Editar tabla (columnas, tipos, filas)", editar_tabla_objeto)
qt.colocar(b_editar_tabla, 10, 482)
qt.dimensionar(b_editar_tabla, 346, 28)
qt.control_visible(p_extra, falso)
qt.control_visible(e_columnas, falso)
qt.control_visible(p_columnas, falso)
qt.control_visible(e_elementos, falso)
qt.control_visible(p_elementos, falso)
qt.control_visible(b_vincular, falso)
qt.control_visible(p_vinculo, falso)
qt.control_visible(b_editar_tabla, falso)

# -- pestana Codigo --
etiqueta_panel(marco_codigo, "Codigo del evento (doble clic en el control)", 10, 8)
boton_panel(marco_codigo, "Guardar evento", guardar_evento, 250, 6, 120)
area_evento = qt.area_texto(marco_codigo, 9)
qt.colocar(area_evento, 10, 34)
qt.dimensionar(area_evento, 356, 280)
qt.menu_contextual(area_evento, [["Insertar funcion de ejemplo...", funcion()
    abrir_catalogo(area_evento)
fin]])

etiqueta_panel(marco_codigo, "Codigo de inicio de la ventana", 10, 322)
boton_panel(marco_codigo, "Guardar inicio", guardar_iniciar, 250, 320, 120)
area_iniciar = qt.area_texto(marco_codigo, 8)
qt.colocar(area_iniciar, 10, 348)
qt.dimensionar(area_iniciar, 356, 280)
qt.menu_contextual(area_iniciar, [["Insertar funcion de ejemplo...", funcion()
    abrir_catalogo(area_iniciar)
fin]])
boton_panel(marco_codigo, "Funciones de ejemplo", funcion()
    abrir_catalogo(area_evento)
fin, 10, 636, 200)

# -- pestana Explorador --
etiqueta_panel(marco_explorador, "Solucion '" + solucion_nombre + "'", 10, 8)
arbol_explorador = qt.arbol(marco_explorador)
qt.colocar(arbol_explorador, 10, 32)
qt.dimensionar(arbol_explorador, 356, LIENZO_ALTO - 140)
qt.arbol_evento(arbol_explorador, al_seleccionar_explorador)

# -- pestana Reporte -------------------------------------------------------
marco_reporte = qt.pestana(pestanas_panel, "Reporte")
etiqueta_panel(marco_reporte, "Diseñador de reportes", 10, 8)
etiqueta_panel(marco_reporte, "Agrega controles desde la paleta y doble clic para programarlos.", 10, 32)

# --- Panel de herramientas (paleta de reportes) ---
etiqueta_panel(marco_reporte, "Paleta de controles", 10, 64)
marco_paleta = qt.marco_plano(marco_reporte, "#e8e8e8", "#c8c8c8")
qt.colocar(marco_paleta, 10, 88)
qt.dimensionar(marco_paleta, 340, 220)

variable paleta_label = qt.etiqueta(marco_paleta, "Controles de Reporte")
qt.colocar(paleta_label, 8, 4)

variable paleta_btn_titulo = boton_panel(marco_paleta, "T\u00edtulo", funcion() anadir_control("reporte_titulo", "T\u00edtulo", 100, 30) fin, 12, 26, 120)
variable paleta_btn_subtitulo = boton_panel(marco_paleta, "Subt\u00edtulo", funcion() anadir_control("reporte_subtitulo", "Subt\u00edtulo", 100, 24) fin, 12, 56, 120)
variable paleta_btn_tabla = boton_panel(marco_paleta, "Tabla de datos", funcion() anadir_control("reporte_tabla", "Tabla", 300, 120) fin, 12, 90, 120)
variable paleta_btn_pie = boton_panel(marco_paleta, "\u00bfPie de p\u00e1gina", funcion() anadir_control("reporte_pie", "Pie de p\u00e1gina", 80, 24) fin, 12, 120, 120)

# --- Canvas de diseno de reporte ---
etiqueta_panel(marco_reporte, "Canvas de dise\u00f1o", 10, 326)
marco_canvas = qt.marco_plano(marco_reporte, "#fafafa", "#d8d8d8")
qt.colocar(marco_canvas, 10, 344)
qt.dimensionar(marco_canvas, 720, 270)
variable tela_reporte = qt.lienzo(marco_canvas, 720, 270, "#ffffff")
qt.colocar(tela_reporte, 0, 0)
qt.dimensionar(tela_reporte, 720, 270)

variable canvas_ancho = 720
variable canvas_alto = 270
variable arrastrando_reporte = falso
variable offset_x_reporte = 0
variable offset_y_reporte = 0

funcion reporte_control_bajo(x, y)
    variable c = control_por_nombre(seleccion)
    si c == nulo o c["tipo"] != "reporte_titulo" y c["tipo"] != "reporte_subtitulo" y c["tipo"] != "reporte_tabla" y c["tipo"] != "reporte_pie"
        retornar nulo
    fin
    retornar c
fin

funcion al_click_reporte(e)
    variable c = reporte_control_bajo(e["x"], e["y"])
    si c != nulo
        seleccionar(c)
        abrir_pestana_reporte(c["nombre"])
    fin
fin

funcion al_dbl_clic_reporte(e)
    variable c = reporte_control_bajo(e["x"], e["y"])
    si c != nulo
        seleccionar(c)
        abrir_pestana_reporte(c["nombre"])
    fin
fin

funcion al_arrastrar_reporte(e)
    variable v = ventana_actual()
    si v == nulo o no arrastrando_reporte
        retornar nulo
    fin
    variable dx = e["x"] - origen_x() - v["ox"] - offset_x_reporte
    variable dy = e["y"] - origen_y() - v["oy"] - offset_y_reporte
    variable c = control_por_nombre(seleccion)
    si c == nulo
        retornar nulo
    fin
    c["x"] = entero(dx / 5) * 5
    c["y"] = entero(dy / 5) * 5
    actualizar_propiedades_reporte()
    dibujar_reporte()
fin

funcion al_soltar_reporte(e)
    arrastrando_reporte = falso
fin

qt.evento(tela_reporte, "clic", al_click_reporte)
qt.evento(tela_reporte, "doble_clic", al_dbl_clic_reporte)
qt.evento(tela_reporte, "arrastrar", al_arrastrar_reporte)
qt.evento(tela_reporte, "soltar", al_soltar_reporte)

# --- Panel de propiedades para reportes ---
etiqueta_panel(marco_reporte, "Propiedades del control seleccionado", 10, 626)
panel_reporte = qt.caja(marco_reporte, "Reporte")
qt.colocar(panel_reporte, 10, 648)
qt.dimensionar(panel_reporte, 380, 120)

# --- Preview de datos del reporte ---
etiqueta_panel(marco_reporte, "Preview de datos", 10, 778)
marco_preview = qt.marco_plano(marco_reporte, "#f0f0f0", "#c8c8c8")
qt.colocar(marco_preview, 10, 796)
qt.dimensionar(marco_preview, 380, 200)

variable et_preview_titulo = qt.etiqueta(marco_preview, "Sin datos vinculados")
qt.colocar(et_preview_titulo, 8, 12)
variable area_preview = qt.zona_txt(marco_preview, 5, "", falso)
qt.colocar(area_preview, 8, 36)
qt.dimensionar(area_preview, 364, 150)

# Variables para el preview
variable filas_preview = []
variable conexion_preview = ""

# ---- consola de salida ----
marco_consola = qt.marco_plano(app, "#f0f0f0", "#c8c8c8")
qt.colocar(marco_consola, 0, BARRA_ALTO + LIENZO_ALTO)
qt.dimensionar(marco_consola, 1280, CONSOLA_ALTO)
variable etiqueta_consola = qt.etiqueta(marco_consola, "Consola de salida")
qt.colocar(etiqueta_consola, 8, 4)
area_consola = qt.zona_txt(marco_consola, 5, "", falso)
qt.colocar(area_consola, 8, 26)
qt.dimensionar(area_consola, 1264, CONSOLA_ALTO - 34)
variable boton_limpiar_consola = qt.boton(marco_consola, "Limpiar", funcion()
    qt.establecer(area_consola, "")
    lineas_consola = 0
fin)
qt.colocar(boton_limpiar_consola, 1160, 2)
qt.dimensionar(boton_limpiar_consola, 100, 20)

qt.evento(app, "redimensionar", al_redimensionar)
al_redimensionar()

# ---- menu ----
qt.menu(app, "Archivo")
qt.opcion_menu(app, "Archivo", "Nuevo", nuevo_proyecto)
qt.opcion_menu(app, "Archivo", "Abrir...", abrir_proyecto)
qt.opcion_menu(app, "Archivo", "Guardar", guardar_proyecto)
qt.opcion_menu(app, "Archivo", "Guardar como...", guardar_proyecto_como)
qt.opcion_menu(app, "Archivo", "Nueva ventana", crear_ventana)
qt.opcion_menu(app, "Archivo", "Ver codigo generado", mostrar_codigo)
qt.opcion_menu(app, "Archivo", "Ejecutar", ejecutar_proyecto)
qt.opcion_menu(app, "Archivo", "Compilar .exe", compilar_proyecto)
qt.menu(app, "Ayuda")
qt.opcion_menu(app, "Ayuda", "Acerca de", acerca_de)

qt.menu(app, "Editar")
qt.opcion_menu(app, "Editar", "Eliminar control", borrar_control)
qt.opcion_menu(app, "Editar", "Eliminar ventana", eliminar_ventana)
qt.opcion_menu(app, "Editar", "Aplicar propiedades", aplicar_propiedades)
qt.opcion_menu(app, "Editar", "Cerrar pestaña", cerrar_pestana_activa)

qt.menu(app, "Ver")
qt.opcion_menu(app, "Ver", "Cerrar pestana de codigo", cerrar_pestana_activa)
qt.opcion_menu(app, "Ver", "Ver codigo generado", mostrar_codigo)

qt.menu(app, "Proyecto")
qt.opcion_menu(app, "Proyecto", "Nueva ventana", crear_ventana)
qt.opcion_menu(app, "Proyecto", "Base de datos SQLite", abrir_bd)
qt.opcion_menu(app, "Proyecto", "Area de trabajo SQL", abrir_sql)
qt.opcion_menu(app, "Proyecto", "Motor Qt6", funcion()
    motor = "Qt6"
    consola("Motor: Qt6")
fin)

qt.menu(app, "Compilar")
qt.opcion_menu(app, "Compilar", "Compilar .exe", compilar_proyecto)

qt.menu(app, "Depurar")
qt.opcion_menu(app, "Depurar", "Ejecutar", ejecutar_proyecto)
qt.opcion_menu(app, "Depurar", "Ejecutar con Qt6", funcion()
    variable anterior = motor
    motor = "Qt6"
    ejecutar_proyecto()
    motor = anterior
fin)

# ---- menu contextual (clic derecho) ----
qt.menu_contextual(app, [
    ["Eliminar", borrar_control],
    ["Editar", editar_objeto],
    ["Ver codigo", mostrar_codigo_objeto],
    ["Ver codigo completo", mostrar_codigo],
])

# ---- eventos del lienio ----
qt.evento(tela_diseno, "clic", al_poner)
qt.evento(tela_diseno, "arrastrar", al_arrastrar)
qt.evento(tela_diseno, "soltar", al_soltar)
qt.doble_clic(tela_diseno, al_doble_clic)
qt.tecla(app, "Delete", funcion()
    si seleccion_es_ventana
        eliminar_ventana()
    sino
        borrar_control()
    fin
fin)

# ---- arranque ----
crear_ventana()
consola("Codice Designer listo.")
consola("Anade controles desde la paleta y haz doble clic para programarlos.")

si "captura" en argumentos
    anadir("boton")
    anadir("etiqueta")
    anadir("campo")
    anadir("lista")
    crear_ventana()
    anadir("boton")
    qt.temporizador(app, 60000, funcion()
        qt.ventana_cerrar(app)
    fin, falso)
fin

si "pestanas" en argumentos
    anadir("boton")
    abrir_pestana_control("boton1")
    qt.temporizador(app, 60000, funcion()
        qt.ventana_cerrar(app)
    fin, falso)
fin

si "bd" en argumentos
    anadir("tabla")
    abrir_bd()
    bd_ruta = ruta_actual() + "/prueba_bd.db"
    bd_conn = bd.conectar(bd_ruta)
    qt.establecer(bd_ruta_campo, bd_ruta)
    bd.ejecutar_sql(bd_conn, "DROP TABLE IF EXISTS clientes")
    bd.crear_tabla(bd_conn, "clientes", {"id": "INTEGER PRIMARY KEY", "nombre": "TEXT"})
    bd.ejecutar_sql(bd_conn, "ALTER TABLE clientes ADD COLUMN ciudad TEXT")
    bd_refrescar_tablas()
    qt.temporizador(app, 60000, funcion()
        qt.ventana_cerrar(app)
    fin, falso)
fin

si "prueba" en argumentos
    anadir("boton")
    anadir("etiqueta")
    anadir("campo")
    variable c = control_por_nombre("boton1")
    c["texto"] = "Saludar"
    c["x"] = 60
    c["y"] = 60
    c["codigo"]["clic"] = "escribir(Hola)"
    variable e = control_por_nombre("etiqueta2")
    e["texto"] = "Nombre:"
    codigo_iniciar = "escribir(Hola)"
    variable codigo = generar()
    variable ruta = ruta_actual() + "/app_generada_prueba.codice"
    escribir_archivo(ruta, codigo)
    imprimir("=== CODIGO GENERADO ===")
    imprimir(codigo)
    crear_ventana()
    anadir("boton")
    imprimir("=== CON DOS VENTANAS ===")
    imprimir(generar())
    motor = "Qt6"
    variable codigo_qt = generar()
    escribir_archivo(ruta_actual() + "/app_qt6_generada.codice", codigo_qt)
    imprimir("=== CODIGO QT6 ===")
    imprimir(codigo_qt)
    motor = "Tkinter"
    imprimir("=== GEOMETRIA ===")
    imprimir("barra:", qt.geometria(barra))
    imprimir("tela:", qt.geometria(tela_diseno))
    imprimir("panel:", qt.geometria(panel))
    imprimir("consola:", qt.geometria(area_consola))
    qt.ventana_cerrar(app)
    salir()
fin

# ---- eleccion inicial: proyecto en blanco o plantilla ----
si no ("captura" en argumentos o "pestanas" en argumentos o "bd" en argumentos o "prueba" en argumentos)
    elegir_inicio()
fin

qt.ejecutar(app)
