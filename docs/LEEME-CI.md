# Compilacion automatica con GitHub Actions

El workflow `.github/workflows/build.yml` compila:

- Linux x86_64 con `build_linux.sh`.
- macOS con `build_macos.sh`.
- Windows con `construir_todo.py`.

Se dispara al crear un tag `v*` o manualmente con **Run workflow**.
Los resultados quedan como artefactos de la ejecucion; para descargas publicas,
crea una Release y adjunta los artefactos.

Requisitos: los scripts deben estar en la raiz del repo y usar la version
1.2.15. Si cambias la version, actualiza los nombres de los artefactos.
