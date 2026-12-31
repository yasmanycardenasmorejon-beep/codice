# Contribuir a Códice

Gracias por querer mejorar Códice. Este documento explica cómo reportar errores, proponer mejoras y enviar un pull request (PR). La idea es que tus cambios sean fáciles de revisar y no rompan el proyecto.

## Antes de empezar

- Revisa los issues abiertos y cerrados para no duplicar una propuesta.
- Si el cambio es grande o altera la sintaxis, el comportamiento del lenguaje o una librería, abre un issue para discutirlo antes de programar.
- No incluyas tokens, contraseñas, claves privadas, datos personales ni archivos privados.
- No añadas binarios grandes, instaladores, `.vsix`, bases de datos de prueba ni proyectos personales al repositorio. Los binarios van en **Releases**.
- El núcleo de Códice está pensado para no depender de paquetes externos obligatorios. Si tu cambio necesita una librería de terceros, pregunta antes e indica por qué es necesario.

## Plantillas

GitHub trae plantillas para error, propuesta y documentación en `.github/ISSUE_TEMPLATE/`. Úsalas para no perder datos y acelerar la revisión.

## Reportar un error

Abre un issue usando la plantilla **Informe de error**:

- Versión: `codice --version` (o la build/commit que estés usando).
- Sistema operativo y arquitectura, por ejemplo Linux x86_64, Windows 11 x64 o macOS Apple Silicon.
- Comando o archivo mínimo que reproduzca el problema.
- Qué esperabas que pasara.
- Qué pasó realmente.
- El error completo, no solo un resumen.
- Pasos para reproducir.
- Si es visual, una captura de pantalla. Si es de PDF o de un archivo, indica el formato y no adjuntes datos privados.

Si el problema es de seguridad, no publiques un exploit o datos sensibles en un issue público. Usa el canal privado que indique el mantenedor o abre un issue mínimo sin información sensible.

## Proponer una mejora

Usa la plantilla **Propuesta o mejora**. Explica el problema o la necesidad.
- Propón la solución y por qué es mejor que la actual.
- Menciona alternativas y el alcance: qué incluye y qué queda fuera.
- Si cambia la sintaxis, el comportamiento o una librería, explica el impacto y cómo se migraría.
- Incluye un ejemplo de código antes/después si aplica.

## Preparar el entorno

Necesitas Python 3. El núcleo y muchas pruebas no requieren instalación extra; para IDE, PDF, gráficas o interfaz gráfica pueden hacer dependencias opcionales (por ejemplo PySide6, reportlab o Pillow). Instala lo que necesite tu cambio y dilo en el PR.

Desde la raíz del repositorio:

```bash
git clone https://github.com/yasmanycardenasmorejon-beep/codice.git
cd codice
python3 codice.py --version
python3 codice.py ejemplos/01_hola_mundo.codice
```

Pruebas:

```bash
python3 pruebas/pruebas_codice.py
python3 pruebas/regresion_codice.py
python3 pruebas/auditoria_codice.py
```

Algunas pruebas dependen del entorno: PDF puede fallar por rutas de Windows o por permisos, y la prueba de escritorio necesita una pantalla/display. Si un fallo es ambiental, dilo y no lo presentes como fallo de tu cambio. Si puedes, ejecuta la suite en un entorno limpio y adjunta el resultado.

## Estilo y criterios

- Comentarios, mensajes de error y documentación en español, salvo identificadores o términos técnicos necesarios.
- Código claro, funciones pequeñas y nombres descriptivos; sigue el estilo existente.
- No dejes archivos generados, `__pycache__`, `.pyc`, `dist/`, `build/`, bases de datos de prueba ni archivos basura.
- Añade pruebas para correcciones de errores y para nuevas funcionalidades cuando aplique.
- Actualiza la documentación afectada (`manual/`, `docs/`, `COMANDOS.md`, `README.md`) y `CHANGELOG.md` si cambia el comportamiento visible.
- No cambies la licencia ni renombres el proyecto o sus marcas sin acuerdo.
- No añadas dependencias obligatorias de terceros sin hablarlo antes.

## Enviar un pull request

GitHub cargará automáticamente `.github/PULL_REQUEST_TEMPLATE.md`; compílalo con tus respuestas.

1. Haz fork del repositorio y crea una rama corta y descriptiva (`fix/...`, `docs/...`, `feat/...`).
2. Haz cambios pequeños y concretos; un PR por problema o mejora.
3. Usa un mensaje de commit claro y específico (español o inglés, pero consistente).
4. Prueba tu cambio localmente y ejecuta las pruebas relevantes.
5. En el PR explica:
   - qué problema resuelve o qué mejora;
   - cómo lo probaste, con comandos y resultado;
   - capturas o GIF si cambias la interfaz;
   - impacto y posibles cambios de comportamiento;
   - alternativas o decisiones pendientes.
6. Revisa que no incluyas secretos, binarios grandes, archivos generados ni conflictos innecesarios.
7. Si trabajas en tu fork, tus cambios no aparecerán en el repositorio principal hasta que abras un PR.
8. Respeta los comentarios de revisión. Puede tardar una respuesta; no todo PR se acepta, porque la decisión depende del mantenimiento del proyecto.

## Licencia y condiciones

Códice usa una licencia semi-libre: uso personal, educativo y no comercial gratuito; el uso comercial requiere una licencia comercial. Las obras derivadas conservan esa licencia; no se puede relicenciar el núcleo como código cerrado ni como licencia OSI.

Al enviar un PR, confirmas que tu aporte puedes hacerlo y que puede distribuirse bajo la licencia del proyecto. Si incluyes código de terceros, indica su licencia y fuente. Si tu contribución es para un uso comercial o un producto comercial, abre un issue antes para hablarlo.

Esta sección es una guía práctica, no asesoría legal.

## Código de conducta

Sé respetuoso y concreto. Discute el código, no a las personas. No toleres acoso, discriminación ni ataques personales. Los mantenedores pueden retirar comentarios o PRs que no cumplan estas normas.

## Reconocimiento

Gracias. Tu aporte se revisa y se documenta según el flujo del proyecto; si se acepta, aparecerá en el historial y en el changelog según corresponda.