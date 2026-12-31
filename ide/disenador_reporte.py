# -*- coding: utf-8 -*-
# Diseñador visual de reportes para Codice.
#
# Permite crear reportes organizados con:
#   - Formulario con campos de cualquier clase
#   - Cálculos de campos filtrados
#   - Vista previa del reporte
#   - Exportación a PDF para imprimir
#

importar "qt6" como qt
importar "base_de_datos" como bd
importar "file_utils" como fu

# Estado global del diseñador
reporte_estado = {
    "ruta": "",
    "titulo": "Reporte",
    "pagina": "A4",
    "campos": [],
    "campos_calculados": [],
    "filtros": [],
    "herramienta_sel": nulo,
    "tabla_bd": "",
    "conexion_reporte": "",
}

# Variables de la UI (inicializadas al crear el diseñador)
d = nulo
t_titulo = nulo
t_pagina = nulo
bd_ruta_combo = nulo
bd_tabla_combo = nulo
lienzo = nulo
lista_prop = nulo


funcion diseñar_reporte(ventana_principal)
    # Crear ventana del diseñador
    d = qt.dialogo("Diseñador de Reportes", 900, 620)
    d.set_modo(falso)
    d.setObjectName("disenador_reporte")

    # ---- Panel superior: título y botones ----
    panel_superior = qt.panel(d, "Panel superior")
    qt.colocar(panel_superior, 0, 0)
    qt.dimensionar(panel_superior, 900, 40)

    qt.etiqueta(panel_superior, "Título del reporte:")
    t_titulo = qt.campo_texto(panel_superior, "Reporte")
    qt.colocar(t_titulo, 110, 8)
    qt.dimensionar(t_titulo, 300, 24)

    qt.etiqueta(panel_superior, "Página:")
    t_pagina = qt.lista(panel_superior)
    qt.colocar(t_pagina, 180, 8)
    qt.dimensionar(t_pagina, 120, 24)
    qt.lista_agregar(t_pagina, "A4")
    qt.lista_agregar(t_pagina, "Oficio")
    qt.lista_agregar(t_pagina, "Lógica")
    qt.lista_seleccionar(t_pagina, 0)

    b_guardar = qt.boton(panel_superior, "Guardar reporte", guardar_reporte)
    qt.colocar(b_guardar, 520, 6)
    qt.dimensionar(b_guardar, 130, 28)

    b_cerrar = qt.boton(panel_superior, "Cerrar", cerrar_disenador)
    qt.colocar(b_cerrar, 660, 6)
    qt.dimensionar(b_cerrar, 90, 28)

    b_probar = qt.boton(panel_superior, "Probar reporte", probar_reporte)
    qt.colocar(b_probar, 760, 6)
    qt.dimensionar(b_probar, 130, 28)

    b_pdf = qt.boton(panel_superior, "Exportar a PDF", exportar_pdf)
    qt.colocar(b_pdf, 800, 6)
    qt.dimensionar(b_pdf, 96, 28)

    # ---- Panel central: diseño ----
    panel_diseño = qt.panel(d, "Diseño del reporte")
    qt.colocar(panel_diseño, 0, 40)
    qt.dimensionar(panel_diseño, 900, 400)

    # Crear lienzo de diseño
    lienzo = qt.gl(ventana_principal, panel_diseño, 800, 360)
    qt.establecer(lienzo, "organizar")
    lienzo.setObjectName("lienzo_reporte")

    # Barra de herramientas
    barra_herramientas = qt.panel(lienzo, "Herramientas")
    qt.colocar(barra_herramientas, 0, 0)
    qt.dimensionar(barra_herramientas, 800, 28)

    x_pos = 0
    para cada elemento en herramientas
        nombre = elemento[0]
        tipo = elemento[1]
        b = qt.boton(barra_herramientas, nombre, seleccionar_herramienta)
        qt.establecer(b, "herramienta", tipo)
        qt.colocar(b, x_pos, 2)
        qt.dimensionar(b, 70, 24)
        x_pos = x_pos + 74
    fin
    qt.gl_dibujar(lienzo)

    # Panel lateral: campos y filtros
    panel_lateral = qt.panel(d, "Campos y filtros")
    qt.colocar(panel_lateral, 800, 40)
    qt.dimensionar(panel_lateral, 100, 400)

    # Panel BD
    qt.etiqueta(panel_lateral, "Base de datos:")
    bd_panel = qt.panel(panel_lateral, "BD")
    qt.colocar(bd_panel, 4, 22)
    qt.dimensionar(bd_panel, 92, 200)

    qt.etiqueta(bd_panel, "Conexión:")
    bd_ruta_combo = qt.lista(bd_panel)
    qt.colocar(bd_ruta_combo, 4, 42)
    qt.dimensionar(bd_ruta_combo, 92, 80)

    qt.etiqueta(bd_panel, "Tabla:")
    bd_tabla_combo = qt.lista(bd_panel)
    qt.colocar(bd_tabla_combo, 4, 132)
    qt.dimensionar(bd_tabla_combo, 92, 120)

    bd_refrescar = qt.boton(bd_panel, "Refrescar", refrescar_bd)
    qt.colocar(bd_refrescar, 4, 262)
    qt.dimensionar(bd_refrescar, 88, 24)

    # Botones de acción
    btns_panel = qt.panel(panel_lateral, "Acciones")
    qt.colocar(btns_panel, 4, 292)
    qt.dimensionar(btns_panel, 92, 100)

    b_agregar = qt.boton(btns_panel, "Agregar campo", agregar_campo)
    qt.colocar(b_agregar, 4, 296)
    qt.dimensionar(b_agregar, 88, 24)

    b_calc = qt.boton(btns_panel, "Cálculo", agregar_calculo)
    qt.colocar(b_calc, 4, 324)
    qt.dimensionar(b_calc, 88, 24)

    b_filtro = qt.boton(btns_panel, "Filtro", agregar_filtro)
    qt.colocar(b_filtro, 4, 352)
    qt.dimensionar(b_filtro, 88, 24)

    # ---- Panel inferior: propiedades ----
    panel_propiedades = qt.panel(d, "Propiedades del reporte")
    qt.colocar(panel_propiedades, 0, 440)
    qt.dimensionar(panel_propiedades, 900, 180)

    qt.etiqueta(panel_propiedades, "Selecciona un campo del diseño:")
    lista_prop = qt.lista(panel_propiedades)
    qt.colocar(lista_prop, 12, 22)
    qt.dimensionar(lista_prop, 876, 120)

    b_eliminar = qt.boton(panel_propiedades, "Eliminar", eliminar_seleccionado)
    qt.colocar(b_eliminar, 12, 150)
    qt.dimensionar(b_eliminar, 160, 28)

    b_arriba = qt.boton(panel_propiedades, "Subir", mover_arriba)
    qt.colocar(b_arriba, 180, 150)
    qt.dimensionar(b_arriba, 140, 28)

    b_abajo = qt.boton(panel_propiedades, "Bajar", mover_abajo)
    qt.colocar(b_abajo, 330, 150)
    qt.dimensionar(b_abajo, 140, 28)

    # Comenzar el diseño
    iniciar_disenador(d, bd_ruta_combo, bd_tabla_combo)
    retornar d
fin


funcion iniciar_disenador(d, bd_ruta_combo, bd_tabla_combo)
    # Cargar conexiones de base de datos disponibles
    variable rutas_bd = []
    si bd_conn != nulo
        variable tablas = bd.tablas(bd_conn)
        para cada t en tablas
            agregar_todo(rutas_bd, [t])
        fin
    fin
    qt.lista_vaciar(bd_ruta_combo)
    para cada ruta en rutas_bd
        qt.lista_agregar(bd_ruta_combo, ruta)
    fin
    qt.lista_seleccionar(bd_ruta_combo, 0)
    actualizar_propiedades()
fin


funcion refrescar_bd()
    variable ruta = qt.lista_texto(bd_ruta_combo, qt.lista_indice(bd_ruta_combo))
    si ruta == "" o ruta == nulo
        qt.aviso("Selecciona una base de datos")
        retornar nulo
    fin
    variable conn = bd.conectar(ruta)
    si conn == nulo
        qt.aviso("No se pudo conectar")
        retornar nulo
    fin
    variable tablas = bd.tablas(conn)
    qt.lista_vaciar(bd_tabla_combo)
    para cada t en tablas
        qt.lista_agregar(bd_tabla_combo, t)
    fin
    qt.lista_seleccionar(bd_tabla_combo, 0)
fin


funcion guardar_reporte()
    variable ruta = qt.pedir_archivo("Guardar reporte", "Guardar como")
    si ruta == "" o ruta == nulo
        retornar nulo
    fin
    variable estado = {
        "ruta": ruta,
        "titulo": qt.texto_de(t_titulo),
        "pagina": qt.lista_texto(t_pagina, qt.lista_indice(t_pagina)),
        "campos": reporte_estado["campos"],
        "campos_calculados": reporte_estado["campos_calculados"],
        "filtros": reporte_estado["filtros"],
    }
    variable datos = json_codificar(estado, indent, 2)
    escribir_archivo(ruta, datos)
    consola("Reporte guardado: " + ruta)
    qt.mensaje("Reporte guardado", "Archivo guardado correctamente")
fin


funcion exportar_pdf()
    variable ruta_pdf = qt.pedir_archivo("Guardar reporte PDF", "Guardar como")
    si ruta_pdf == "" o ruta_pdf == nulo
        retornar nulo
    fin
    variable nombre_pdf = ruta_pdf + ".pdf"
    intentar
        variable reporte = ReportePDF(nombre_pdf, qt.texto_de(t_titulo), qt.lista_texto(t_pagina, qt.lista_indice(t_pagina)))
        reporte.titulo(qt.texto_de(t_titulo))
        # Agregar campos
        para cada c en reporte_estado["campos"]
            reporte.parrafo(c["nombre"] + ": " + c["expr"])
        fin
        # Agregar cálculos
        para cada cc en reporte_estado["campos_calculados"]
            reporte.encabezado(cc["nombre"])
            reporte.parrafo(cc["expr"])
        fin
        # Agregar filtros
        para cada f en reporte_estado["filtros"]
            reporte.parrafo("Filtrar: " + f["campo"] + " " + f["operador"] + " " + f["valor"])
        fin
        # Agregar tabla con datos filtrados
        si reporte_estado["tabla_bd"] != ""
            variable conn = reporte_estado["conexion_reporte"]
            si conn == ""
                conn = qt.lista_texto(bd_ruta_combo, qt.lista_indice(bd_ruta_combo))
            fin
            si conn != ""
                variable filas = bd.seleccionar(conn, reporte_estado["tabla_bd"])
                variable filas_filtradas = filtrar_filas(filas, reporte_estado["filtros"])
                reporte.tabla(filas_filtradas)
            fin
        fin
        reporte.guardar()
        consola("PDF generado: " + nombre_pdf)
        qt.mensaje("PDF generado", "Reporte guardado en: " + nombre_pdf)
    catch (e)
        qt.mensaje_error("Error", texto(e))
    fin
fin


funcion agregar_campo()
    variable nombre = qt.pedir_texto("Agregar campo", "Nombre del campo:")
    si nombre == "" o nombre == nulo
        retornar nulo
    fin
    variable tipo = "TEXT"
    variable tipos_validos = ["TEXT", "INTEGER", "REAL", "DATE"]
    si tipo_no_pertenece(tipo, tipos_validos)
        tipo = "TEXT"
    fin
    variable pos = [10 + longitud(reporte_estado["campos"]) * 120, 10]
    variable tam = [140, 24]
    agregar_todo(reporte_estado["campos"], {
        "nombre": nombre,
        "tipo": tipo,
        "pos": pos,
        "tam": tam,
        "expr": "",
    })
    actualizar_lista_campos()
    dibujar_lienzo()
    consola("Campo agregado: " + nombre)
fin


funcion agregar_calculo()
    variable nombre = qt.pedir_texto("Cálculo", "Nombre del cálculo:")
    si nombre == "" o nombre == nulo
        retornar nulo
    fin
    variable expr = qt.pedir_texto("Cálculo", "Expresión (ej: campo1 + campo2):")
    si expr == "" o expr == nulo
        retornar nulo
    fin
    agregar_todo(reporte_estado["campos_calculados"], {
        "nombre": nombre,
        "expr": expr,
    })
    actualizar_lista_campos()
    dibujar_lienzo()
    consola("Cálculo agregado: " + nombre)
fin


funcion agregar_filtro()
    variable campo = qt.pedir_texto("Filtro", "Campo a filtrar:")
    si campo == "" o campo == nulo
        retornar nulo
    fin
    variable operadores = ["==", "!=", ">", "<", ">=", "<="]
    variable operador = "=="
    si longitud(operadores) > 0
        operador = operadores[0]
    fin
    variable valor = qt.pedir_texto("Filtro", "Valor:")
    si valor == "" o valor == nulo
        retornar nulo
    fin
    agregar_todo(reporte_estado["filtros"], {
        "campo": campo,
        "operador": operador,
        "valor": valor,
    })
    actualizar_lista_campos()
    consola("Filtro agregado: " + campo + " " + operador + " " + valor)
fin


funcion seleccionar_herramienta(tipo = "")
    reporte_estado["herramienta_sel"] = tipo
    consola("Herramienta: " + tipo)
fin


funcion eliminar_seleccionado()
    variable sel = qt.lista_seleccion(lista_prop)
    si sel < 0
        qt.aviso("Selecciona un control")
        retornar nulo
    fin
    variable total_campos = longitud(reporte_estado["campos"])
    variable total_calculos = longitud(reporte_estado["campos_calculados"])
    variable total_filtros = longitud(reporte_estado["filtros"])
    si sel < total_campos
        eliminar_en_indice(reporte_estado["campos"], sel)
    sino si sel < total_campos + total_calculos
        eliminar_en_indice(reporte_estado["campos_calculados"], sel - total_campos)
    sino si sel < total_campos + total_calculos + total_filtros
        eliminar_en_indice(reporte_estado["filtros"], sel - total_campos - total_calculos)
    fin
    actualizar_propiedades()
    dibujar_lienzo()
    consola("Control eliminado")
fin


funcion mover_arriba()
    variable sel = qt.lista_seleccion(lista_prop)
    si sel < 0 o sel == 0
        retornar nulo
    fin
    variable total_campos = longitud(reporte_estado["campos"])
    variable total_calculos = longitud(reporte_estado["campos_calculados"])
    si sel < total_campos
        variable idx = sel
        swap(reporte_estado["campos"][idx], reporte_estado["campos"][idx - 1])
    sino si sel < total_campos + total_calculos
        variable idx = sel - total_campos
        swap(reporte_estado["campos_calculados"][idx], reporte_estado["campos_calculados"][idx - 1])
    fin
    actualizar_propiedades()
    dibujar_lienzo()
fin


funcion mover_abajo()
    variable sel = qt.lista_seleccion(lista_prop)
    variable total_campos = longitud(reporte_estado["campos"])
    variable total_calculos = longitud(reporte_estado["campos_calculados"])
    variable total_filtros = longitud(reporte_estado["filtros"])
    variable total = total_campos + total_calculos + total_filtros
    si sel < 0 o sel >= total - 1
        retornar nulo
    fin
    si sel < total_campos
        variable idx = sel
        swap(reporte_estado["campos"][idx], reporte_estado["campos"][idx + 1])
    sino si sel < total_campos + total_calculos
        variable idx = sel - total_campos
        swap(reporte_estado["campos_calculados"][idx], reporte_estado["campos_calculados"][idx + 1])
    fin
    actualizar_propiedades()
    dibujar_lienzo()
fin


funcion filtrar_filas(filas, filtros)
    variable resultado = []
    para cada fila en filas
        variable pasar = verdadero
        para cada f en filtros
            variable valor_fila = fila[f["campo"]]
            si f["operador"] == "=="
                si valor_fila != f["valor"]
                    pasar = falso
                fin
            sino si f["operador"] == "!="
                si valor_fila == f["valor"]
                    pasar = falso
                fin
            sino si f["operador"] == ">"
                si valor_fila <= f["valor"]
                    pasar = falso
                fin
            sino si f["operador"] == "<"
                si valor_fila >= f["valor"]
                    pasar = falso
                fin
            sino si f["operador"] == ">="
                si valor_fila < f["valor"]
                    pasar = falso
                fin
            sino si f["operador"] == "<="
                si valor_fila > f["valor"]
                    pasar = falso
                fin
            fin
        fin
        si pasar
            agregar_todo(resultado, [fila])
        fin
    fin
    retornar resultado
fin


funcion actualizar_propiedades()
    qt.lista_vaciar(lista_prop)
    para cada c en reporte_estado["campos"]
        qt.lista_agregar(lista_prop, c["nombre"])
    fin
    para cada cc en reporte_estado["campos_calculados"]
        qt.lista_agregar(lista_prop, "Calculo: " + cc["nombre"])
    fin
    para cada f en reporte_estado["filtros"]
        qt.lista_agregar(lista_prop, "Filtro: " + f["campo"] + " " + f["operador"] + " " + f["valor"])
    fin
    qt.lista_seleccionar(lista_prop, 0)
fin


funcion actualizar_lista_campos()
    qt.lista_vaciar(lista_prop)
    para cada c en reporte_estado["campos"]
        qt.lista_agregar(lista_prop, c["nombre"])
    fin
    para cada cc en reporte_estado["campos_calculados"]
        qt.lista_agregar(lista_prop, "Calculo: " + cc["nombre"])
    fin
    para cada f en reporte_estado["filtros"]
        qt.lista_agregar(lista_prop, "Filtro: " + f["campo"] + " " + f["operador"] + " " + f["valor"])
    fin
    qt.lista_seleccionar(lista_prop, 0)
fin


funcion dibujar_lienzo()
    lienzo = qt.gl("lienzo_reporte")
    si lienzo == nulo
        retornar nulo
    fin
    qt.gl_limpiar(lienzo)
    # Dibujar controles
    para cada c en reporte_estado["campos"]
        variable x = c["pos"][0]
        variable y = c["pos"][1]
        variable w = c["tam"][0]
        variable h = c["tam"][1]
        qt.gl_relleno(lienzo, 0xFFFFFF)
        qt.gl_rectanglo(lienzo, x, y, w, h)
        qt.gl_lapiz(lienzo, 1, 0x000000)
        qt.gl_rectanglo(lienzo, x, y, w, h)
        qt.gl_fuente(lienzo, 9, 0x000000)
        qt.gl_texto(lienzo, c["nombre"], x + 3, y + h / 2 + 3)
    fin
    para cada cc en reporte_estado["campos_calculados"]
        variable x = 20
        variable y = 40
        variable w = 280
        variable h = 24
        qt.gl_relleno(lienzo, 0xF0FFF0)
        qt.gl_rectanglo(lienzo, x, y, w, h)
        qt.gl_lapiz(lienzo, 1, 0x8B4513)
        qt.gl_rectanglo(lienzo, x, y, w, h)
        qt.gl_fuente(lienzo, 9, 0x000000)
        qt.gl_texto(lienzo, "Cálculo: " + cc["nombre"], x + 3, y + h / 2 + 3)
        y = y + h + 5
    fin
    para cada f en reporte_estado["filtros"]
        variable x = 20
        variable y = 40
        variable w = 300
        variable h = 24
        qt.gl_relleno(lienzo, 0xFFFFFF)
        qt.gl_rectanglo(lienzo, x, y, w, h)
        qt.gl_lapiz(lienzo, 1, 0x8B4513)
        qt.gl_rectanglo(lienzo, x, y, w, h)
        qt.gl_fuente(lienzo, 9, 0x000000)
        qt.gl_texto(lienzo, "Filtrar: " + f["campo"] + " " + f["operador"] + " " + f["valor"], x + 3, y + h / 2 + 3)
        y = y + h + 5
    fin
    qt.gl_actualizar(lienzo)
fin


funcion cerrar_disenador()
    variable v = qt.ventana_seleccionada()
    si v != nulo
        qt.ventana_cerrar(v)
    fin
fin


funcion probar_reporte()
    consola("Probando reporte: " + qt.texto_de(t_titulo))
    qt.mensaje("Probar reporte", "El reporte '" + qt.texto_de(t_titulo) + "' está listo para probar")
fin
