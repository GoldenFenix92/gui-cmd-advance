# Guía de Contribución — GUI CMD Advance

¡Gracias por tu interés en contribuir a **GUI CMD Advance**! Este proyecto es Open Source bajo licencia **MIT** y busca reunir en una sola herramienta portable lo mejor de la administración, diagnóstico y multimedia para Windows.

---

## 1. Preparar el Entorno Local

Requisitos: **Windows 10 / 11** y **Python 3.12+**.

```powershell
git clone https://github.com/GoldenFenix92/gui-cmd-advance.git
cd gui-cmd-advance

python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

## 2. Ejecutar la Suite de Pruebas (Obligatorio antes de cada PR)

El proyecto valida automáticamente integridad, sintaxis PowerShell AST, higiene de código y compatibilidad con PyInstaller (`--onefile --windowed`):

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Todo Pull Request debe pasar con **0 errores y 0 fallos**.

---

## 3. Estándares Técnicos del Proyecto

Para mantener la estabilidad del ejecutable portable `.exe` y la coherencia visual, sigue estas reglas:

1. **Sin emojis decorativos en código ni UI:** usa texto limpio e iconos vectoriales de `functions/ui_theme.py` (`get_bootstrap_icon`).
2. **Sin ventanas negras emergentes:** toda llamada `subprocess.run`, `Popen`, `call`, `check_call` o `check_output` debe incluir `creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)` o `startupinfo`.
3. **Sin bloques `except:` desnudos:** usa `except Exception:` o excepciones específicas.
4. **Salida segura en `--windowed`:** en módulos de `functions/`, usa `safe_print()` de `functions.utils` (nunca `sys.stdout.flush()` sin verificar `sys.stdout is not None`).
5. **Rutas portables:**
   - Recursos empaquetados (solo lectura): `get_resource_path(...)`
   - Datos persistentes, reportes y herramientas descargables: `get_user_data_path(...)` (`C:\GuiCmdAdvance\...`)
6. **Registro en PyInstaller:** si agregas un módulo nuevo en `functions/`, añádelo a `HIDDEN_IMPORTS` en `scripts/build_exe.py` y, si usa `__INTERNAL__ --run-*`, regístralo en `main.py`.
7. **Pruebas unitarias:** toda nueva función o corrección de bug debe incluir pruebas en `tests/`.

---

## 4. Cómo Agregar un Nuevo Comando

1. Declara el comando en `resources/commands_config.json` dentro de la categoría adecuada (con `description`, `args`, `warning` si modifica el sistema y `combos` recomendados si aplica).
2. Si requiere lógica en Python, crea un módulo CLI-friendly en `functions/` y expón su flag `--run-mi-herramienta` en `main.py`.
3. Ejecuta `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` para verificar la sintaxis AST de PowerShell, el catálogo y `HIDDEN_IMPORTS`.

---

## 5. Convención de Commits

Usamos [Conventional Commits](https://www.conventionalcommits.org/es/):
- `feat(modulo): nueva funcionalidad`
- `fix(modulo): corrección de error`
- `docs(readme): documentación o capturas`
- `test(modulo): pruebas unitarias`
- `refactor(modulo): refactorización interna`
