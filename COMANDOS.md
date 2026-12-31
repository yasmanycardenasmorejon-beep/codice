# Códice — Lista de comandos y operadores

## Operadores lógicos (español)

| Operador | Significado | Ejemplo | Resultado |
| --- | --- | --- | --- |
| `y` | conjunción | `verdadero y falso` | `falso` |
| `tambien` | conjunción (sinónimo de `y`) | `verdadero tambien verdadero` | `verdadero` |
| `o` | disyunción | `falso o verdadero` | `verdadero` |
| `no` | negación | `no verdadero` | `falso` |
| `entonces` | implicación (si… entonces) | `falso entonces 1 > 2` | `verdadero` |
| `tampoco` | ni… ni (NOR) | `falso tampoco falso` | `verdadero` |
| `todo` | todos los elementos de una lista son verdaderos | `todo [verdadero, verdadero]` | `verdadero` |

Los nombres `este`, `aqui` y `esto` también pueden usarse como variables.

## Operadores aritméticos y de comparación

| Operador | Significado |
| --- | --- |
| `+` `-` `*` `/` `%` `^` | suma, resta, multiplicación, división, módulo, potencia |
| `div` | división entera |
| `mod` | resto |
| `==` `!=` `<` `<=` `>` `>=` | comparaciones |
| `en` | pertenencia (`"a" en ["a", "b"]`) |

## Comandos de la terminal interactiva (REPL)

`ruta` · `donde` · `cambiar` · `listar` · `buscar` · `ver` · `copiar` ·
`mover` · `crear_carpeta` · `eliminar` · `limpiar` · `reiniciar` ·
`ayuda` · `salir`

## Ayuda de Bash (referencia multiplataforma)

En la terminal interactiva de Códice, `ayuda bash` muestra los comandos y
temas internos de Bash. Son una referencia: Codice no ejecuta Bash, pero la
libreria `comandos` permite resolver los equivalentes nativos para Windows,
Linux y macOS.

```
importar "comandos" as t
t.comando_nativo("ls")          # dir en Windows, ls en Linux/macOS
t.ejecutar_bash("echo", ["hola"])
t.comandos_bash()               # 62 originales de Bash
t.comandos_espanol()            # 82 nombres en espanol, incluidos 20 utiles
```

Los comandos avanzados de Bash (`bind`, `compgen`, `mapfile`, etc.) no tienen
equivalente nativo universal; se listan para referencia y `ejecutar_bash`
avisa cuando no hay equivalencia.

## Comandos de la CLI (`codice ...`)

`archivo.codice` · `--ejecutar` · `--analizar` · `--version` · `--ayuda` ·
`instalar` · `publicar` · `paquetes` · `nueva-libreria` · `ejemplos` ·
`docs` · `compilar`

## Comandos del sistema (Windows / Linux / macOS)

| Códice | Windows | Linux | macOS |
| --- | --- | --- | --- |
| `listar` | `dir` | `ls` | `ls` |
| `limpiar` | `cls` | `clear` | `clear` |
| `ver` | `type` | `cat` | `cat` |
| `copiar` | `copy` | `cp` | `cp` |
| `mover` | `move` | `mv` | `mv` |
| `crear_carpeta` | `mkdir` | `mkdir` | `mkdir` |
| `eliminar` | `del` | `rm` | `rm` |
| `ruta` | `cd` | `pwd` | `pwd` |
| `buscar` | `where` | `find` | `find` |

En Códice se usan los nombres en español y el lenguaje los traduce al sistema.

## Compilación multiplataforma

```
codice compilar programa.codice --plataforma windows
codice compilar programa.codice --plataforma linux
codice compilar programa.codice --plataforma macos
```

El ejecutable se genera para el sistema donde se ejecuta el comando.
Android requiere Buildozer (Linux) o Termux.

## Descarga de librerías

```
codice publicar mimodulo.codice mimodulo
codice paquetes
codice instalar mimodulo
codice nueva-libreria nombre
```

## Funciones base principales

`imprimir` · `leer` · `longitud` · `texto` · `numero` · `entero` · `tipo` ·
`rango` · `lista` · `diccionario` · `agregar` · `quitar` · `quitar_en` ·
`combinar` · `ruta_actual` · `cambiar_carpeta` · `listar_carpeta` ·
`buscar_archivos` · `leer_archivo` · `escribir_archivo` · `existe_archivo` ·
`crear_carpeta` · `eliminar_archivo` · `copiar_archivo` · `mover_archivo` ·
`plataforma` · `argumentos` · `red_obtener` · `red_descargar` · `red_json` ·
`comprimir` · `descomprimir` · `listar_zip`
