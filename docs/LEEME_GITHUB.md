# Códice — publicación para GitHub

Esta carpeta contiene el código fuente de Códice 1.2.15, la documentación y
los archivos listos para subir a un repositorio de GitHub. Los binarios grandes
(`CodiceIDE`, `codice`, el `.vsix` y el ZIP de compilación) se publican en
**Releases**, no dentro del repositorio, para no llenar el historial de Git.

## 1. Crear el repositorio

En GitHub: **New repository**.

- Nombre: `codice` (o el que quieras).
- Descripción: `Lenguaje de programación en español, con terminal, IDE y librerías.`
- Visibilidad: `Public` si quieres que cualquiera pueda descargarlo.
- No marques “Add a README” si ya vas a subir esta carpeta; o marca y luego haz `git pull --rebase`.

Copia la URL del repositorio, por ejemplo:

```
https://github.com/yasmanycardenasmorejon-beep/codice.git
```

## 2. Inicializar Git y subir

Desde esta carpeta:

```bash
cd codice

git init
git branch -M main

git config user.name "Tu Nombre"
git config user.email "tu-correo@ejemplo.com"

git add .
git commit -m "Publica Códice 1.2.15"

git remote add origin https://github.com/yasmanycardenasmorejon-beep/codice.git
git push -u origin main
```

Si el repositorio ya tiene archivos:

```bash
git pull --rebase origin main
git push
```

Si Git pide usuario/contraseña y no quieres contraseña, usa un **Personal
Access Token** como contraseña, o configura SSH. No subas tu token ni tu
contraseña al código.

## 3. Archivos que NO deben subir

Esta carpeta ya excluye las cachés y las carpetas de compilación. Si copias
otra carpeta, ignora:

```
build_linux/
dist_linux/
extensiones/vscode-codice/runtime/
extensiones/vscode-codice/release/
__pycache__/
*.pyc
.venv/
venv/
proyectos/
*.log
errores.log
```

Los binarios y el `.vsix` pesan cientos de MB; van como **activos de una
Release**, no en el repositorio.

## 4. README y licencia

Revisa `README.md` y `LICENCIA_SEMILIBRE.txt`. El lenguaje es **semi-libre**:
uso personal, educativo y no comercial gratuito; el uso comercial requiere
licencia comercial. Incluye la licencia en el repositorio y menciona la
condición comercial en el README.

## 5. Crear la Release

En GitHub: **Releases → Draft a new release**.

- Tag: `v1.2.15`
- Título: `Códice 1.2.15`
- Adjunta:
  - `Codice-proyecto-completo-1.2.1.zip`
  - `binario/CodiceIDE` (Linux x86_64)
  - `binario/codice` (Linux x86_64)
  - `codice-lenguaje-1.2.16.vsix`
  - `SHA256SUMS.txt` si lo generas para la release
- Escribe qué es, cómo instalar, requisitos y limitaciones (Android requiere
  SDK/Gradle/ADB; el binario Linux x86_64 no es universal).

Luego pulsa **Publish release**.

## 6. Cómo lo descarga otra persona

- Desde la página del repo: botón **Code → Download ZIP**.
- Desde **Releases**: descarga el ZIP o los binarios/`.vsix` que subiste.
- Con Git: `git clone https://github.com/yasmanycardenasmorejon-beep/codice.git`.
- Para el VS Code: descarga el `.vsix` e instálalo con
  `code --install-extension archivo.vsix --force` (o desde la vista de
  extensiones).

Verifica los descargados con:

```bash
sha256sum -c SHA256SUMS.txt
```

## 7. Descarga directa para Linux

Si la release `v1.2.15` existe, un usuario de Linux puede descargar el paquete:

```bash
cd ~/Descargas
curl -L -o CodiceLinux-1.2.15-x86_64.tar.gz \
  https://github.com/yasmanycardenasmorejon-beep/codice/releases/download/v1.2.15/CodiceLinux-1.2.15-x86_64.tar.gz
tar -xzf CodiceLinux-1.2.15-x86_64.tar.gz
cd CodiceLinux-1.2.15-x86_64
./instalar.sh
codice --version
```

Si el archivo aun no existe, la URL dara 404: crea la Release y adjunta el
tar.gz. El nombre del activo debe coincidir exactamente.

## 8. Paquetes por plataforma

| Plataforma | Activo | Como instalar |
| --- | --- | --- |
| Linux x86_64 | `codice_1.2.15_amd64.deb` | `sudo apt install ./codice_1.2.15_amd64.deb` |
| Linux x86_64 | `CodiceLinux-1.2.15-x86_64.tar.gz` | Extraer y ejecutar `./instalar.sh` |
| macOS | `CodiceMacOS-1.2.15-fuente.tar.gz` | Compila con `build_macos.sh` o Actions; luego ejecuta `./instalar.sh` |
| Windows | `CodiceWindows-1.2.15-fuente.zip` | Compila con `construir_todo.py` o usa el workflow de Actions |

## 9. Checklist final

- [ ] El repositorio está público o con los accesos correctos.
- [ ] `README.md` explica qué es, cómo instalar y la licencia.
- [ ] `.gitignore` excluye cachés y builds.
- [ ] No hay tokens, contraseñas ni datos privados.
- [ ] La Release tiene el ZIP y los binarios/`.vsix` que sí se pueden descargar.
- [ ] Las sumas SHA256 coinciden.
- [ ] Probaste clonar en otra carpeta y ejecutar `python3 codice.py`.
