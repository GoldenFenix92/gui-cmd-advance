## Descripción del Cambio

Describe brevemente qué agrega o corrige este Pull Request.

## Tipo de Cambio
- [ ] Corrección de error (`fix`)
- [ ] Nueva funcionalidad (`feat`)
- [ ] Documentación / capturas (`docs`)
- [ ] Pruebas / CI / Refactorización (`test` / `refactor`)

## Checklist de Calidad Obligatoria
- [ ] `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` pasa con **0 errores y 0 fallos**.
- [ ] Sin emojis decorativos en código/UI y sin bloques `except:` desnudos.
- [ ] Todas las llamadas `subprocess` usan `CREATE_NO_WINDOW` o `startupinfo`.
- [ ] Módulos nuevos registrados en `HIDDEN_IMPORTS` (`scripts/build_exe.py`) y en `main.py` si aplica.
- [ ] Pruebas unitarias agregadas/actualizadas para los cambios.
