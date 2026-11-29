<div align="center">

# GUI CMD ADVANCE

**La navaja suiza Open Source para Windows 10 y 11: Administración, Diagnóstico de Hardware, Memoria RAM, Almacenamiento, Seguridad, IA y Estudio Multimedia en una sola app portable.**

[![Versión](https://img.shields.io/badge/versión-v2.7.0%20Estable-34B86B?style=for-the-badge)](VERSION)
[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-34B86B?style=for-the-badge)](LICENSE)
[![Plataforma](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=for-the-badge&logo=windows)](https://github.com/GoldenFenix92/gui-cmd-advance/releases)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](requirements.txt)
[![Pruebas](https://img.shields.io/badge/tests-113%20passing-34B86B?style=for-the-badge)](tests/)
[![Portable](https://img.shields.io/badge/formato-Portable%20.EXE-E5A535?style=for-the-badge)](scripts/build_exe.py)
[![Donar vía PayPal](https://img.shields.io/badge/Donar-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white)](https://www.paypal.com/donate/?business=thelionblack92%40gmail.com&no_recurring=0&item_name=Apoyo+a+GUI+CMD+Advance+-+Mejoras+y+proximas+actualizaciones&currency_code=USD)

[TOP 10 Insignias](#-top-10-funciones-insignia) · [Qué Reemplaza](#-una-sola-app-reemplaza-10-utilidades) · [Catálogo (78 Comandos)](#-catálogo-completo-10-categorías--78-comandos) · [Instalación](#-instalación-y-uso-ejecutable-portable) · [Roadmap Estable](#-roadmap-hacia-la-primera-versión-estable) · [Apoyar vía PayPal](https://www.paypal.com/donate/?business=thelionblack92%40gmail.com&no_recurring=0&item_name=Apoyo+a+GUI+CMD+Advance+-+Mejoras+y+proximas+actualizaciones&currency_code=USD) · [Contribuir](CONTRIBUTING.md)

</div>

---

**GUI CMD ADVANCE** es una aplicación de escritorio **Open Source (MIT)** y portable para Windows desarrollada en Python con **`ttkbootstrap`** (temas oficiales **Pulse Dark / Pulse Light** y componentes redondeados 9-slice). Reúne **78 comandos y herramientas avanzadas** en una interfaz gráfica rápida, segura y libre de ventanas negras de consola.

![Interfaz Principal Pulse Dark de GUI CMD Advance](docs/images/01_main_interface.png)

---

## Una Sola App Reemplaza +10 Utilidades

| Herramienta clásica | Equivalente integrado en GUI CMD Advance | Ventaja clave |
|---|---|---|
| **CrystalDiskInfo** | Estado de Salud SMART Avanzado (NVMe + SATA) | NVMe nativo vía `DeviceIoControl` + umbrales SATA + IA + HTML |
| **Mem Reduct / RAMMap** | Auditor y Optimizador Profesional de RAM | Auditoría DIMM + *Kernel Pools* + Standby List + auto-limpieza |
| **LosslessCut** | Recortador Visual de Video (Línea de Tiempo) | Tira de 10 miniaturas, `IN`/`OUT`, MP4 sin pérdida / H.264 / GIF |
| **FFmpeg CLI / HandBrake** | Estudio FFmpeg + Compresor GPU + FFmpeg Skill | 14 operaciones + 42 herramientas avanzadas + `--max-mb` + Drag & Drop |
| **Victoria HDD / HD Tune** | Escáner de Superficie y Sectores | Mapa de latencias Win32 + *Remap* protegido contra SSD/sistema |
| **H2testw** | Auditor de Autenticidad USB / SSD / HDD | VID/PID, firma física y prueba real de capacidad falsa |
| **Rufus (Formateo)** | Formatear Disco Avanzado (GPT/MBR) | Protección `IsSystem`/`IsBoot` + progreso real `Get-StorageJob` |
| **Sysinternals SDelete** | Borrado Seguro Irreversible | Plugin 1-clic, guardia de rutas críticas y detección SSD |
| **7-Zip GUI** | Compresión, Extracción y Análisis 7-Zip | Multi-hilo, cifrado con contraseña y división por volúmenes |
| **ShowKeyPlus / slmgr** | Gestor y Respaldo de Licencias de Windows | Auditoría UEFI/Registro, respaldo pre-formateo, reinstalación y guía oficial |
| **CMD / PowerShell** | 78 comandos + WinUtil + Win11Debloat + Combos | Sin memorizar sintaxis, advertencias previas y cola encadenada |

---

## TOP 10 Funciones Insignia

### 1. Interfaz Pulse Dark / Pulse Light (75 Comandos sin Consola Externa)
Alternancia instantánea entre **Pulse Dark** y **Pulse Light** desde la barra superior, con diseño redondeado 9-slice, barra de progreso con ETA en vivo, favoritos persistentes y cero parpadeos de ventanas CMD.

![Tema Claro Pulse Light](docs/images/10_pulse_light_theme.png)

---

### 2. Analizador de Salud SMART Estilo CrystalDiskInfo (NVMe Nativo + SATA)
Motor híbrido sin dependencias externas: lee el Log Page `0x02` de **SSDs NVMe** directamente vía Win32 `DeviceIoControl` (*% vida restante, TBW escritos, reserva disponible, errores de medios, temperatura*) y combina **atributos + umbrales reales SATA** (80+ IDs), pestañas por unidad, selector `Dec / Hex`, auto-refresco, exportación HTML e interpretación con IA.

![Analizador de Salud SMART Estilo CrystalDiskInfo](docs/images/15_smart_crystaldisk.png)

---

### 3. Auditor y Optimizador Profesional de Memoria RAM (Win32/NT)
Audita módulos físicos DIMM/SODIMM, *Kernel Pools* (`Paged`/`Non-Paged`) y ranking de procesos agrupados por aplicación. Libera RAM medible con APIs nativas (`EmptyWorkingSet`, `NtSetSystemInformation`, `SetSystemFileCacheSize`), perfiles **Seguro / Profundo / Personalizado**, **auto-limpieza por umbral** y reporte HTML.

![Auditor y Optimizador Profesional de Memoria RAM](docs/images/11_ram_auditor.png)

---

### 4. Recortador Visual de Video con Línea de Tiempo Interactiva
Monitor de vista previa en vivo, tira automática de 10 miniaturas (*filmstrip*), doble tirador arrastrable `IN` / `OUT`, ajuste fino (`±0.1s`, `±1s`, `±5s`, atajos `I`/`O`) y exportación a **MP4 sin pérdida (`-c copy`)**, **MP4 preciso (`H.264`)** o **GIF Animado** sin sobrescribir jamás el original.

![Recortador Visual de Video con Línea de Tiempo](docs/images/12_video_trimmer.png)

---

### 5. Estudio de Video y Audio FFmpeg + Complemento FFmpeg Skill (42 Herramientas)
14 operaciones unificadas con campos dinámicos (`visible_when`): inspección `ffprobe` (VFR/HDR), recorte, extracción MP3/M4A/WAV, normalización `-14 LUFS`, mute sin pérdida, reencuadre `9:16` / `16:9` / `1:1`, GIF Lanczos, velocidad sincronizada, **HDR → SDR** y operaciones avanzadas bajo demanda (quitar silencios, estabilizar, quemar subtítulos `.srt` y plantillas TikTok/Reels/Shorts/YouTube).

![Estudio de Video y Audio FFmpeg](docs/images/14_media_studio.png)

---

### 6. Arrastrar y Soltar (Drag & Drop) Nativo Multi-Archivo (Compatible UAC/Admin)
Motor Win32 nativo (`SetWindowSubclass` + `WM_DROPFILES` + `ChangeWindowMessageFilterEx`) que funciona incluso en sesiones elevadas como Administrador. Muestra tabla de archivos detectados, filtra formatos compatibles, advierte si el servicio es exclusivo para video y procesa lotes masivos vía `--input-list`.

![Modal de Arrastrar y Soltar Multi-Archivo](docs/images/13_drag_drop_modal.png)

---

### 7. Escáner de Superficie/Sectores + Auditor de Autenticidad USB/SSD
Acceso raw Win32 para clasificar bloques por latencia en tiempo real (`<50 ms` a sectores dañados) con *Remap* seguro protegido contra SSD/NVMe y discos de sistema, complementado con el **Auditor de Autenticidad USB/SSD** estilo H2testw para detectar capacidades falsas.

![Escáner de Superficie y Sectores](docs/images/08_surface_scanner.png)

---

### 8. Intérprete de Reportes con IA + Bóveda Cifrada (DPAPI)
Traduce cualquier salida técnica (SMART, RAM, red, discos, multimedia) a diagnósticos claros y acciones recomendadas. Soporta **Google Gemini, OpenAI, Anthropic Claude, Deepseek, Groq** y modelos 100% locales (**Ollama / LM Studio**), con **Tren de Modelos** (fallback automático), cifrado local **Windows DPAPI**, respaldo `.aivault` y modo **Offline**.

![Intérprete de Reportes con IA](docs/images/16_ai_interpreter.png)

---

### 9. Combos Inteligentes Encadenados + Borrado Seguro Irreversible (SDelete)
Más de 32 comandos sugieren flujos recomendados **Antes** (*Protocolo Seguro*) y **Después** (*Continuación*) heredando automáticamente disco, unidad, ruta y filtros en una sola cola encadenada. Incluye integración 1-clic de **Sysinternals SDelete** con guardia de rutas críticas y aviso para SSD.

![Modal de Combos Inteligentes](docs/images/07_smart_combos.png)

---

### 10. Reportes HTML Interactivos Autocontenidos por Dominio
Exporta cualquier resultado en un archivo HTML autocontenido con perfil visual automático (`storage`, `multimedia`, `network`, `security`, `system`), tarjetas de métricas, filtros por severidad, buscador instantáneo y modo claro/oscuro.

![Reporte HTML Interactivo por Dominio](docs/images/06_html_report.png)

---

### Bonus en v2.7.0 Estable: Gestor de Licencias de Windows, Chris Titus WinUtil y Win11Debloat
- **Gestor y Respaldo de Licencias de Windows:** audita activación, canal (`Retail`, `OEM:DM` UEFI/MSDM, `Licencia Digital`, `Volume`), respalda tu clave en `.json`/`.txt` antes de formatear, reinstala/activa vía `slmgr.vbs` oficial y enlaza directamente a Microsoft Store y guías de licencias genuinas.
- **Chris Titus Tech WinUtil y Raphire Win11Debloat:** integrados en **Reparación y Mantenimiento** con lanzadores limpios `-File`, selección de canal/modo, creación de Punto de Restauración y soporte de PowerShell 7.

![Gestor y Respaldo de Licencias de Windows](docs/images/17_license_manager.png)

---

## Catálogo Completo (10 Categorías — 78 Comandos)

| # | Categoría | Comandos | Perfil de Reporte |
|---:|---|---:|---|
| 1 | **Redes y Conectividad** | 13 | `network` |
| 2 | **Sistema y Procesos** | 8 | `system` |
| 3 | **Reparación y Mantenimiento** | 7 | `system` |
| 4 | **Seguridad y Permisos** | 8 | `security` |
| 5 | **Archivos y Compresión** | 10 | `system` |
| 6 | **Almacenamiento: Formateo y Gestión** | 12 | `storage` |
| 7 | **Almacenamiento: Diagnóstico y Salud** | 7 | `storage` |
| 8 | **Recuperación de Datos** | 4 | `storage` |
| 9 | **Multimedia** | 6 | `multimedia` |
| 10 | **Instaladores Oficiales (Microsoft)** | 3 | `system` |

<details>
<summary>Desplegar los 78 comandos detallados por categoría</summary>

1. **Redes y Conectividad (13):** `Configuración de Red IP (ipconfig)`, `Probar Conectividad y Latencia (ping)`, `Rastrear Ruta de Red (tracert)`, `Diagnóstico de Ruta y Pérdida de Paquetes (pathping)`, `Estadísticas y Conexiones de Red (netstat)`, `Conexiones TCP en Vivo`, `Tabla de Enrutamiento`, `Ver Direcciones MAC de Red (getmac)`, `Tabla de Direcciones IP a MAC (arp)`, `Consultar DNS (nslookup)`, `Limpiar Caché DNS (Flush DNS)`, `Gestor Adaptador de Red`, `Contraseñas WiFi Guardadas`.
2. **Sistema y Procesos (8):** `Información Detallada del Equipo (systeminfo)`, `Listar Procesos en Ejecución (tasklist)`, `Finalizar / Cerrar Proceso (taskkill)`, `Administrador de Apagado Programado`, `Visor de Eventos del Sistema (Errores/Avisos)`, `Reporte de Batería (Laptops)`, `Auditor y Optimizador de Memoria RAM`, `Gestor y Respaldo de Licencias de Windows`.
3. **Reparación y Mantenimiento (7):** `Reparar Archivos de Sistema Windows (sfc)`, `Reparar Imagen del Sistema Windows (DISM)`, `Reparar Windows Update`, `Reiniciar Explorador de Windows`, `Limpieza Selectiva de Temporales`, `Optimizador y Debloat Windows (Chris Titus WinUtil)`, `Limpiador y Debloat Windows 10/11 (Raphire Win11Debloat)`.
4. **Seguridad y Permisos (8):** `Credenciales de Red (Bóveda)`, `Borrado Seguro Irreversible (SDelete)`, `Gestor de Firewall`, `Verificar Permisos de Archivo/Carpeta (icacls)`, `Conceder Control Total (icacls)`, `Tomar Posesión (takeown)`, `Quitar Solo Lectura (attrib)`, `Forzar Desbloqueo de Archivos`.
5. **Archivos y Compresión (10):** `Sanitizador de Nombres`, `Búsqueda Avanzada de Texto`, `Comprimir Archivos (7-Zip)`, `Descomprimir Archivo (7-Zip)`, `Analizar Integridad de Archivo`, `Clonado/Copia Segura (Robocopy)`, `Copiar Archivos y Carpetas (xcopy)`, `Listar Archivos y Carpetas (dir)`, `Ver Árbol de Directorios (tree)`, `Gestor de Atributos de Archivos (Ocultar/Sistema)`.
6. **Almacenamiento: Formateo y Gestión (12):** `Formatear Disco (Avanzado estilo Rufus)`, `Inicializar Disco Nuevo en GPT (Initialize-Disk)`, `Crear Partición y Formatear NTFS (New-Partition)`, `Borrar Todas las Particiones del Disco (Clear-Disk)`, `Optimizar / TRIM / Desfragmentar Discos`, `Gestor de Atributos de Discos (HDD/SSD/USB)`, `Explorar Disco (Abrir Carpeta)`, `Asignar Letra (Montar)`, `Quitar Letra (Desmontar)`, `Desconectar Disco (Offline)`, `Conectar Disco (Online)`, `Expulsar Unidad Seguramente`.
7. **Almacenamiento: Diagnóstico y Salud (7):** `Auditor de Autenticidad de Unidades (USB / SSD / HDD)`, `Escáner de Superficie y Sectores (HDD / SSD / USB)`, `Estado de Salud SMART Avanzado (CrystalDisk View / CLI)`, `Listar Discos Físicos y Salud (Get-PhysicalDisk)`, `Ver Discos Lógicos y Esquema GPT/MBR (Get-Disk)`, `Listar Volúmenes y Letras de Unidad (Get-Volume)`, `Info Discos Físicos`.
8. **Recuperación de Datos (4):** `Reparar Sistema de Archivos y Sectores (chkdsk)`, `Recuperación de Archivos (WINFR)`, `PhotoRec Código Abierto (Descargar y Abrir)`, `PhotoRec Código Abierto (Desinstalar)`.
9. **Multimedia (6):** `Compresor de Multimedia`, `Recortador Visual de Video (Línea de Tiempo)`, `Estudio de Video y Audio (FFmpeg)`, `Reparador de Multimedia`, `Analizador de Salud Multimedia`, `Buscador de Duplicados`.
10. **Instaladores Oficiales (Microsoft) (3):** `Desplegar Microsoft Office (ODT)`, `Descargar ISO Windows 11`, `Descargar ISO Windows 10`.

</details>

---

## Seguridad y Transparencia Open Source

- **100% código auditable (MIT):** sin telemetría invasiva, sin mineros ni servicios ocultos en segundo plano.
- **Protección de discos del sistema:** todos los comandos de formateo, limpieza, desmontaje y *Remap* verifican `IsSystem` / `IsBoot` antes de ejecutarse.
- **Guardia de rutas críticas:** `SDelete` bloquea raíces de unidad y directorios de Windows (`C:\Windows`, `Program Files`, `Users`).
- **Claves IA cifradas localmente:** protegidas con **Windows DPAPI** y respaldos `.aivault` cifrados con contraseña.
- Consulta nuestra [Política de Seguridad (SECURITY.md)](SECURITY.md) para más detalles.

---

## Instalación y Uso (Ejecutable Portable)

No necesitas instalar Python ni Git para usar la aplicación:

1. Descarga el binario portable desde [**GitHub Releases**](https://github.com/GoldenFenix92/gui-cmd-advance/releases).
2. Ejecuta **`Gui Cmd Advance.exe`** en **Windows 10 / 11**.
3. Los datos de usuario, favoritos, reportes HTML, respaldos de licencia y complementos descargables (`FFmpeg`, `FFmpeg Skill`, `7-Zip`, `SDelete`, `ODT`) se guardan de forma ordenada en `C:\GuiCmdAdvance`.

---

## Entorno de Desarrollo

```powershell
git clone https://github.com/GoldenFenix92/gui-cmd-advance.git
cd gui-cmd-advance

python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Pruebas Automatizadas (**113 pruebas**) y CI

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

La suite (ejecutada automáticamente en **GitHub Actions** sobre `windows-latest`) valida integridad de módulos, `HIDDEN_IMPORTS` de PyInstaller, sintaxis AST de PowerShell, higiene de código y pruebas funcionales de `smart_info`, `license_manager`, `ram_auditor`, `video_trimmer`, `media_studio`, `drag_drop`, `compressor`, `media_repair`, `surface_scanner`, `usb_auditor`, `sdelete_runner`, `combo_engine`, `ai_engine`, `ui_theme` y `versioning`.

### Compilación del Ejecutable Portable (`.exe`)

```powershell
.\.venv\Scripts\python.exe scripts\build_exe.py
```

---

## Roadmap

- [x] Catálogo consolidado de 78 comandos en 10 categorías con combos inteligentes y advertencias
- [x] Interfaz Pulse Dark / Pulse Light redondeada 9-slice (`ttkbootstrap`)
- [x] Suite Multimedia profesional (Compresor GPU, Recortador Visual, Estudio FFmpeg, FFmpeg Skill, Reparador reanudable, Drag & Drop UAC)
- [x] Auditor y Optimizador nativo Win32/NT de Memoria RAM
- [x] Analizador SMART estilo CrystalDiskInfo (NVMe nativo vía IOCTL + umbrales SATA + modo CLI)
- [x] Gestor y Respaldo de Licencias de Windows + Integración Chris Titus WinUtil y Raphire Win11Debloat
- [x] Auditoría completa de funciones, **113 pruebas automatizadas** + GitHub Actions CI
- [x] Kit Open Source completo (`LICENSE` MIT, `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`, plantillas de Issues/PR)
- [x] **Primera Versión Estable publicada (`v2.7.0` — `Gui Cmd Advance.exe` con verificación SHA-256)**
- [ ] Soporte multi-idioma (Español / Inglés) en interfaz y catálogo
- [ ] Instalador opcional Winget / Scoop junto al binario portable

---

## Apoyar el Proyecto, Contribuir y Licencia

Si **GUI CMD Advance** te ahorra tiempo o te ayuda a rescatar equipos y archivos, puedes apoyar su desarrollo continuo y próximas actualizaciones con una donación voluntaria:

[![Donar vía PayPal](https://img.shields.io/badge/Apoyar%20con%20PayPal-Donar-00457C?style=for-the-badge&logo=paypal&logoColor=white)](https://www.paypal.com/donate/?business=thelionblack92%40gmail.com&no_recurring=0&item_name=Apoyo+a+GUI+CMD+Advance+-+Mejoras+y+proximas+actualizaciones&currency_code=USD)

Las contribuciones de código, reportes de bugs y sugerencias también son bienvenidos. Lee [CONTRIBUTING.md](CONTRIBUTING.md) y revisa el historial en [CHANGELOG.md](CHANGELOG.md).

- **Autor Principal:** Golden Fenix
- **Licencia:** Distribuido bajo licencia [MIT](LICENSE).
