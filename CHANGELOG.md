# Changelog

Todos los cambios notables de **GUI CMD Advance** se documentan en este archivo siguiendo el formato [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y [Versionado Semántico (SemVer)](https://semver.org/lang/es/).

---

## [2.7.0] — 2026-11-29 (Primera Versión Estable)

### Hito de Lanzamiento Estable
- Promoción oficial del canal Beta a la primera **Versión Estable (`v2.7.0` — `Gui Cmd Advance.exe`)** bajo licencia **MIT**, con **78 comandos**, **113 pruebas automatizadas** y CI en GitHub Actions.
- Consolidación de todas las novedades acumuladas desde `v2.4.1-beta`:
  - **Gestor y Respaldo de Licencias de Windows** (`functions/license_manager.py`, captura `17_license_manager.png`).
  - **Chris Titus Tech Windows Utility (`WinUtil`)** con canales Estable/Dev, PowerShell 7 y lanzador seguro `-File`.
  - **Raphire Win11Debloat** con modos Interactivo/Defaults/Lite, Punto de Restauración y lanzador seguro `-File`.

---

## [2.7.0-beta] — 2026-11-29

### Agregado
- **Limpiador y Debloat Windows 10/11 (Raphire Win11Debloat):** nueva integración en **Reparación y Mantenimiento** (78 comandos totales) que genera un lanzador limpio `-File` (`C:\GuiCmdAdvance\tools\launch_win11debloat.ps1`) para `https://debloat.raphi.re/` (licencia MIT), con modos **Menú Interactivo**, **Defaults (`-RunDefaults`)** y **Lite (`-RunDefaultsLite`)**, creación opcional de **Punto de Restauración (`-CreateRestorePoint`)**, modo silencioso (`-Silent`), soporte de PowerShell 7 (`pwsh.exe`), `Read-Host` al cerrar, advertencia `caution` y combos recomendados.

---

## [2.6.0-beta] — 2026-11-29

### Agregado
- **Gestor y Respaldo de Licencias de Windows (`functions/license_manager.py`, `--run-license-manager`)**:
  - Auditoría completa de estado de activación, edición, canal (`Retail`, `OEM:DM` UEFI/MSDM, `OEM:NONSLP`, `Volume:GVLK/MAK`, `Licencia Digital`), últimos 5 dígitos y claves OEM/Registro con enmascaramiento por defecto.
  - Exportación e importación de respaldo pre-formateo (`.json` + `.txt`), reinstalación y activación oficial vía `slmgr.vbs` (`/ipk`, `/ato`, `/upk` + `/cpky`) con validación estricta base-24 de 25 caracteres y re-aplicación rápida de clave OEM UEFI.
  - Pestaña informativa y accesos directos oficiales a **Configuración de Activación de Windows (`ms-settings:activation`)**, **Microsoft Store** y guía comparativa Retail vs OEM.
  - Modo dual GUI (`--gui`) y CLI (`--cli`), exportación a Reporte HTML e integración con IA (con claves siempre enmascaradas).

---

## [2.5.0-beta] — 2026-11-29

### Agregado
- **Optimizador y Debloat Windows (Chris Titus Tech WinUtil):** nueva integración en **Reparación y Mantenimiento** (76 comandos en total) para lanzar `https://christitus.com/win` (canal **Estable**) o `https://christitus.com/windev` (canal **Desarrollo**) en una sesión elevada de PowerShell con TLS 1.2, soporte opcional de PowerShell 7 (`pwsh.exe`), opción `-NoExit`, advertencia transparente de script remoto MIT y combos inteligentes recomendados.

---

## [2.4.1-beta] — 2026-11-28

### Agregado y Mejorado
- **Apoyo al Proyecto (PayPal):** añadido botón compacto **"Apoyar con PayPal"** con llamado a la acción en el diálogo **Créditos** (`gui_app.py`) y badges oficiales en la cabecera y cierre de `README.md`.
- **Auditoría Profunda de Servicios:** validación cruzada de todos los argumentos CLI de los 75 comandos en `commands_config.json`, verificación de arranque de las ventanas independientes (`AdvancedSearchApp`, `DuplicateFinderApp`, `OfficeDeployApp`, `SmartInfoApp`, `ProcessManagerApp`, `RamAuditorApp`, `VideoTrimmerApp`) y verificación de **107/107 pruebas unitarias**.

---

## [2.4.0-beta] — 2026-11-28

### Agregado
- **Analizador SMART Estilo CrystalDiskInfo (`functions/smart_info.py`)**:
  - Lectura **NVMe nativa** vía `DeviceIoControl` (`IOCTL_STORAGE_QUERY_PROPERTY`, Log Page `0x02` de 512 bytes) sin binarios externos: *Percentage Used*, *Available Spare*, *TBW (Data Units Written)*, *Data Units Read*, *Media Errors*, *Power On Hours*, *Power Cycles*, *Unsafe Shutdowns* y sensores térmicos.
  - Lectura **SATA/ATA con umbrales reales** (`MSStorageDriver_FailurePredictThresholds` + `FailurePredictStatus`), catálogo ampliado a **80+ atributos** y tabla de prioridad multi-controlador (`0xE7`, `0xA9`, `0xCA`, `0xE9`, `0xAD`, `0xB1`, `0xE8`) sin falsos positivos en SSDs SATA.
  - Interfaz Pulse UI rediseñada con pestañas superiores por unidad, badges grandes de **Salud (`Bueno XX% / Riesgo / Malo`)** y **Temperatura**, ficha técnica completa (Firmware, Serie ocultable, Bus, GPT/MBR, TBW, Horas), selector `Raw: Legible (Dec) / Hex (12d)`, auto-refresco (`Off / 30s / 60s`), exportación a **Reporte HTML**, copia al portapapeles e integración con **IA SMART**.
  - Nuevo **modo CLI (`--cli`)** en `Estado de Salud SMART Avanzado` y soporte `--disk <N>`.
- **Suite de pruebas unitarias** ampliada a **107 pruebas** (`tests/test_smart_info.py`).
- **Kit Open Source**: `LICENSE` (MIT), `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`, plantillas de GitHub Issues/PR y CI automatizado en GitHub Actions.

---

## [2.3.1-beta] — 2026-11-27

### Corregido
- **7-Zip (`--run-7z`)**: corregido soporte de contraseñas (`password_double` / `password_single`) en `gui_app.py`, crash de `argparse` con `--level -mx=5`, volumen inválido `--split Sin` y propagación real del código de salida de `7za.exe`.
- **DISM**: corregida concatenación `/Source:"ruta"` sin espacio intermedio.
- **Apagado Programado (`shutdown /l`)**: omitido `/t` cuando se selecciona Cerrar Sesión.
- **Robocopy**: preservado `/W:x` en el desplegable de reintentos.
- **Xcopy**: añadido `/i /y` para evitar bloqueos interactivos en consola no interactiva.
- **icacls**: migrado a SIDs universales (`*S-1-5-32-544:F`, `*S-1-1-0:F`) independientes del idioma de Windows.
- **WINFR**: corregido escape de comillas en PowerShell usando `[char]34` para rutas con espacios.
- **Compresor**: añadido `CREATE_NO_WINDOW` a `subprocess.check_call`.

---

## [2.3.0-beta] — 2026-11-27

### Agregado
- **Recortador Visual de Video (`functions/video_trimmer.py`)**: monitor de vista previa, tira de 10 miniaturas (*filmstrip*), doble tirador `IN`/`OUT` y exportación MP4 sin pérdida, H.264 preciso o GIF.
- **Arrastrar y Soltar (Drag & Drop) Nativo Multi-Archivo (`functions/drag_drop.py`)**: compatible con sesiones elevadas (UIPI), detección de lotes `--input-list` y alertas para servicios exclusivos de video.
- **Complemento descargable FFmpeg Skill**: 42 herramientas avanzadas bajo demanda (quitar silencios, estabilizar, subtítulos SRT, plantillas TikTok/Reels/Shorts/YouTube).
- **Rediseño visual Pulse Dark / Pulse Light** con componentes redondeados 9-slice en `ttkbootstrap 2.2.7`.

---

## [2.2.0-beta] — 2026-11-26

### Agregado
- **Estudio de Video y Audio Unificado (`functions/media_studio.py`)** con campos condicionales `visible_when`.
- **Compresor de Multimedia**: soporte de tamaño máximo objetivo (`--max-mb`).

---

## [2.1.0-beta] — 2026-11-25

### Agregado
- **Auditor y Optimizador Profesional de Memoria RAM (`functions/ram_auditor.py`)**: auditoría DIMM, *Kernel Pools*, liberación nativa Win32/NT (`EmptyWorkingSet`, `NtSetSystemInformation`, `SetSystemFileCacheSize`) y auto-limpieza por umbral.
- **Versionado Canónico SemVer (`functions/versioning.py`)** con fuente única en `VERSION` y notas Markdown en el auto-actualizador.

---

## [2.0.0-beta] — 2026-11-24

### Agregado
- Migración completa a `ttkbootstrap`, **Combos Inteligentes encadenados**, **Escáner de Superficie y Sectores**, **Sysinternals SDelete**, **Auditor de Autenticidad USB/SSD**, **Reportes HTML interactivos por dominio** y **Bóveda IA cifrada con DPAPI**.
