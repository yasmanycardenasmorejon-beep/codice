# Códice para Visual Studio Code

Extensión de lenguaje para archivos `.codice`. El paquete instalable incluye el
intérprete de Códice para Linux y Windows, todas las librerías `.codice`, ejemplos,
plantillas, recursos y manual. No depende de que `codice` esté en el `PATH` ni
de que Python esté instalado.

## Funciones

- Resaltado de sintaxis, comentarios, pares de delimitadores y sangría.
- Snippets para variables, funciones, condicionales y bucles.
- **Ctrl+F5** o **F5** ejecuta el archivo abierto en la terminal integrada.
- `Códice: Analizar archivo Códice` comprueba la sintaxis.
- `Códice: Abrir ejemplo incluido` abre un ejemplo del lenguaje.
- `Códice: Ayuda de Bash` / `ayuda bash` muestra 82 comandos y temas en español.
- Acceso a todas las librerías Códice desde `importar`, incluidas SQLite,
  Qt6, reportes, gráficos, redes, compresión y utilidades.

La extensión guarda el runtime dentro de su propia carpeta; no modifica el
`PATH`, no instala programas globales y no altera los archivos del usuario.

## Generar el paquete para distribuirlo

Con Python 3, en Linux o Windows, ejecuta desde esta carpeta:

```powershell
python .\scripts\package_vsix.py --runtime-source "D:\actualizacion"
```

La carpeta fuente debe contener `codice.exe`, `interprete` y `librerias`.
Cuando no incluya `ejemplos`, `manual`, `assets` o `plantillas`, se conservan
los recursos que ya están en `runtime`. El paquete generado incorpora el
intérprete y las bibliotecas de la carpeta de actualización, no requiere Python
en los equipos de quienes instalen la extensión, e incluye la licencia MIT.

Esta entrega usa la versión de paquete `1.2.16`; el ejecutable incluido
este paquete incluye el ejecutable `1.2.15` que informa `1.2.15` al ejecutar `codice --version`.

Para elegir otra instalación o usar un Publisher ID propio:

```powershell
python .\scripts\package_vsix.py --runtime-source "D:\Codice" --publisher-id "mi-publisher"
```

El archivo resultante es `release/codice-lenguaje-1.2.16.vsix`. Instálalo con
**Extensions: Install from VSIX...** en VS Code, o con:

```powershell
code --install-extension .\release\codice-lenguaje-1.2.16.vsix --force
```

## Marketplace

El manifiesto VSIX usa `codice` como ID de extensión y declara por separado el
Publisher ID `YasmanyCrdenasMorejn`. Para publicarlo en Marketplace, el ID debe
pertenecer a un publisher verificado y la carga debe hacerse desde su cuenta.
Generar el VSIX no lo publica automáticamente.

## Intérprete alternativo

Por defecto se usa el intérprete incluido. Si quieres usar otra instalación,
configura `codice.executablePath` con la ruta completa a `codice.exe`.
