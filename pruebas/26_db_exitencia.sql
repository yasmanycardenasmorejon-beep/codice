
-- Prueba de conectividad SQL
sql = sql_conectar("prueba_sql.db")
imprimir("Conexion exitosa:", sql)

sql.ejecutar("CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY, nombre TEXT, edad INTEGER)")
imprimir("Tabla creada")

sql.ejecutar("INSERT INTO usuarios VALUES (1, 'Ana', 25)")
sql.ejecutar("INSERT INTO usuarios VALUES (2, 'Luis', 30)")
imprimir("Inserto correctamente")

resultados = sql.consultar("SELECT * FROM usuarios")
imprimir("Usuarios:", resultados)
imprimir("Filas:", sql.filas_afectadas())

sql.cerrar()
imprimir("Conexion cerrada")
