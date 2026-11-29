import argparse
import ctypes
import datetime
import json
import os
import re
import socket
import subprocess
import sys
import threading
import tkinter as tk
import webbrowser
from tkinter import filedialog, messagebox

import ttkbootstrap as tb
from ttkbootstrap.widgets.scrolled import ScrolledText

from functions import ui_theme
from functions.utils import center_window, get_user_data_path, safe_print

if os.name == "nt":
    import winreg
else:
    winreg = None


# Alfabeto base-24 oficial de claves de producto Microsoft (excluye 0, 1, A, E, I, L, N, O, S, U, Z)
MICROSOFT_KEY_CHARS = "BCDFGHJKMPQRTVWXY2346789"
KEY_PATTERN = re.compile(r"^[BCDFGHJKMPQRTVWXY2346789]{5}(?:-[BCDFGHJKMPQRTVWXY2346789]{5}){4}$")

# Claves genéricas públicas de instalación / Licencia Digital de Windows 10/11 (NO son claves privadas compradas)
GENERIC_DIGITAL_KEYS = {
    "YTMG3-N6DKC-DKB77-7M9GH-8HVX7": "Windows 10/11 Home (Genérica / Licencia Digital)",
    "VK7JG-NPHTM-C97JM-9MPGT-3V66T": "Windows 10/11 Pro (Genérica / Licencia Digital)",
    "2B87N-8KFHP-DKV6R-Y2C8J-PKCKT": "Windows 10/11 Pro N (Genérica / Licencia Digital)",
    "DXG7C-N36C4-C4HTG-X4T3X-2YV77": "Windows 10/11 Pro for Workstations (Genérica / Licencia Digital)",
    "YNMGQ-8RYV3-4PGQ3-C8XTP-7CFBY": "Windows 10/11 Education (Genérica / Licencia Digital)",
    "XGVPP-NMH47-7TTHJ-W3FW7-8HV2C": "Windows 10/11 Enterprise (Genérica / Licencia Digital)",
}

LICENSE_STATUS_MAP = {
    0: ("Sin Licencia", "danger"),
    1: ("Activado (Licenciado)", "success"),
    2: ("Periodo de Gracia Inicial (OOB)", "warning"),
    3: ("Periodo de Gracia Adicional (OOT)", "warning"),
    4: ("Gracia No Genuina", "danger"),
    5: ("Modo Notificación (Sin Activar)", "warning"),
    6: ("Periodo de Gracia Extendido", "warning"),
}

URL_MS_GET_WINDOWS = "https://www.microsoft.com/es-es/windows/get-windows-11"
URL_MS_ACTIVATION_HELP = "https://support.microsoft.com/es-es/windows/activar-windows-c39005d4-95ee-b91e-b399-2820fda32227"
URL_MS_STORE_WIN11_PRO = "ms-windows-store://pdp/?ProductId=9NBLGGH4QGHW"


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def mask_product_key(key_str):
    """Enmascara los primeros 20 caracteres dejando visibles solo los últimos 5 (o 'No disponible')."""
    k = str(key_str or "").strip().upper()
    if not k:
        return "No disponible"
    if len(k) >= 5:
        return f"XXXXX-XXXXX-XXXXX-XXXXX-{k[-5:]}"
    return "XXXXX-XXXXX-XXXXX-XXXXX-XXXXX"


def normalize_and_validate_product_key(raw_key):
    """Normaliza espacios/guiones y valida el formato oficial de 25 caracteres base-24 de Microsoft."""
    cleaned = re.sub(r"[\s\-]+", "", str(raw_key or "").strip().upper())
    if len(cleaned) != 25:
        return None, "La clave debe tener exactamente 25 caracteres alfanuméricos (5 grupos de 5)."
    invalid_chars = sorted({ch for ch in cleaned if ch not in MICROSOFT_KEY_CHARS})
    if invalid_chars:
        return None, (
            f"Caracteres no válidos en clave Microsoft: {', '.join(invalid_chars)}. "
            "(Microsoft nunca usa 0, 1, A, E, I, L, N, O, S, U ni Z; salvo 'N' en claves Windows 8+)."
        )
    formatted = "-".join(cleaned[i:i + 5] for i in range(0, 25, 5))
    return formatted, None


def validate_installable_key(raw_key):
    """Valida clave aceptando 'N' (permitido por el esquema base-24 de Windows 8/10/11)."""
    cleaned = re.sub(r"[\s\-]+", "", str(raw_key or "").strip().upper())
    if len(cleaned) != 25:
        return None, "La clave debe tener exactamente 25 caracteres (XXXXX-XXXXX-XXXXX-XXXXX-XXXXX)."
    allowed = set(MICROSOFT_KEY_CHARS + "N")
    invalid_chars = sorted({ch for ch in cleaned if ch not in allowed})
    if invalid_chars:
        return None, f"Caracteres no válidos en clave de producto: {', '.join(invalid_chars)}."
    formatted = "-".join(cleaned[i:i + 5] for i in range(0, 25, 5))
    return formatted, None


def decode_digital_product_id(raw_bytes):
    """Decodifica el valor binario DigitalProductId del Registro (compatible con Windows 8/10/11)."""
    if not raw_bytes or len(raw_bytes) < 67:
        return ""
    try:
        buf = bytearray(raw_bytes)
        is_win8 = (buf[66] // 6) & 1
        buf[66] = (buf[66] & 0xF7) | ((is_win8 & 2) * 4)
        key_chars = []
        last = 0
        for _ in range(24, -1, -1):
            cur = 0
            for j in range(14, -1, -1):
                cur = (cur << 8) + buf[52 + j]
                buf[52 + j] = cur // 24
                cur = cur % 24
            last = cur
            key_chars.insert(0, MICROSOFT_KEY_CHARS[cur])
        key_str = "".join(key_chars)
        if is_win8 == 1:
            key_str = key_str[1:last + 1] + "N" + key_str[last + 1:]
        if len(key_str) != 25:
            return ""
        return "-".join(key_str[i:i + 5] for i in range(0, 25, 5))
    except Exception:
        return ""


def classify_license_channel(channel_raw, oem_uefi_key="", reg_key="", description=""):
    """Clasifica el tipo de activación y genera una recomendación práctica antes de formatear."""
    ch = str(channel_raw or "").strip().upper()
    desc_u = str(description or "").upper()
    reg_u = str(reg_key or "").strip().upper()
    is_generic = reg_u in GENERIC_DIGITAL_KEYS

    if "OEM:DM" in ch or "OEM_DM" in desc_u:
        return {
            "channel_label": "OEM en Placa Base (UEFI / MSDM)",
            "transferable": "No (vinculada a la placa base)",
            "is_generic_digital": is_generic,
            "advice": (
                "Tu licencia está grabada en el firmware UEFI/BIOS de la placa base. "
                "Al reinstalar la misma edición de Windows se reactivará automáticamente; aun así, guarda un respaldo."
            ),
        }
    if "OEM:NONSLP" in ch or "OEM" in ch or "OEM" in desc_u:
        return {
            "channel_label": "OEM Tradicional (Etiqueta / Distribuidor)",
            "transferable": "No (vinculada a este equipo)",
            "is_generic_digital": is_generic,
            "advice": (
                "Licencia OEM ligada al hardware actual. Respalda tu clave y vincula tu Cuenta Microsoft "
                "en Configuración > Activación antes de formatear."
            ),
        }
    if "GVLK" in ch or "KMS" in desc_u:
        return {
            "channel_label": "Volumen Corporativo (KMS / GVLK)",
            "transferable": "Gestionada por servidor KMS de organización",
            "is_generic_digital": False,
            "advice": (
                "Licencia por volumen corporativo (requiere renovación periódica contra servidor KMS). "
                "Si es un equipo personal, se recomienda adquirir una licencia Retail u OEM oficial."
            ),
        }
    if "MAK" in ch or "VOLUME" in ch:
        return {
            "channel_label": "Volumen Empresarial (MAK)",
            "transferable": "Según contrato de licenciamiento",
            "is_generic_digital": False,
            "advice": "Clave de activación múltiple (MAK). Guarda tu clave antes de formatear.",
        }
    if "RETAIL" in ch or "RETAIL" in desc_u:
        if is_generic:
            return {
                "channel_label": "Licencia Digital (Retail)",
                "transferable": "Sí (vinculada a tu Cuenta Microsoft)",
                "is_generic_digital": True,
                "advice": (
                    "La clave en Registro es una clave genérica de Licencia Digital. "
                    "Antes de formatear, asegúrate de iniciar sesión con tu Cuenta Microsoft en "
                    "Configuración > Sistema > Activación para que se reactive automáticamente."
                ),
            }
        return {
            "channel_label": "Retail (Minorista Oficial)",
            "transferable": "Sí (transferible a otra PC)",
            "is_generic_digital": False,
            "advice": (
                "Licencia Retail oficial transferible. Respalda tu clave de 25 dígitos antes de formatear "
                "y vincúlala también a tu Cuenta Microsoft."
            ),
        }
    if oem_uefi_key:
        return {
            "channel_label": "OEM Detectada en UEFI / BIOS",
            "transferable": "No (vinculada a la placa base)",
            "is_generic_digital": is_generic,
            "advice": "Se encontró una clave OEM grabada en la placa base (OA3x/MSDM). Puedes re-aplicarla tras formatear.",
        }
    return {
        "channel_label": channel_raw or "No determinado",
        "transferable": "Desconocido",
        "is_generic_digital": is_generic,
        "advice": "Verifica el estado en Configuración de Windows > Activación o ejecuta como Administrador.",
    }


def _read_registry_license_data():
    out = {
        "product_name": "",
        "edition_id": "",
        "display_version": "",
        "current_build": "",
        "backup_key_default": "",
        "decoded_dpid_key": "",
    }
    if winreg is None:
        return out
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as k:
            for reg_name, field in (
                ("ProductName", "product_name"),
                ("EditionID", "edition_id"),
                ("DisplayVersion", "display_version"),
                ("CurrentBuild", "current_build"),
            ):
                try:
                    val, _ = winreg.QueryValueEx(k, reg_name)
                    out[field] = str(val or "").strip()
                except Exception:
                    pass
            try:
                dpid, _ = winreg.QueryValueEx(k, "DigitalProductId")
                if isinstance(dpid, (bytes, bytearray)):
                    out["decoded_dpid_key"] = decode_digital_product_id(dpid)
            except Exception:
                pass
    except Exception:
        pass

    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\SoftwareProtectionPlatform",
        ) as k2:
            val, _ = winreg.QueryValueEx(k2, "BackupProductKeyDefault")
            out["backup_key_default"] = str(val or "").strip().upper()
    except Exception:
        pass
    return out


def _run_ps_json(ps_script, timeout=15):
    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        raw = (proc.stdout or "").strip()
        if not raw:
            return {}
        return json.loads(raw)
    except Exception:
        return {}


def collect_windows_license_info():
    """Recolecta estado de activación, canal, clave UEFI/MSDM y clave de respaldo del Registro."""
    reg = _read_registry_license_data()

    ps = (
        "$sls = Get-CimInstance -ClassName SoftwareLicensingService -ErrorAction SilentlyContinue | "
        "Select-Object OA3xOriginalProductKey, OA3xOriginalProductKeyDescription, Version; "
        "$slp = Get-CimInstance -ClassName SoftwareLicensingProduct -Filter \"PartialProductKey IS NOT NULL\" "
        "-ErrorAction SilentlyContinue | Where-Object { $_.Name -like '*Windows*' } | "
        "Select-Object Name, Description, LicenseStatus, PartialProductKey, ProductKeyChannel, "
        "GracePeriodRemaining, KeyManagementServiceMachine; "
        "[PSCustomObject]@{ Service=$sls; Products=@($slp) } | ConvertTo-Json -Depth 4 -Compress"
    )
    cim = _run_ps_json(ps, timeout=18)
    service = cim.get("Service") or {}
    products = cim.get("Products") or []
    if isinstance(products, dict):
        products = [products]

    # Preferir el producto Windows activo (LicenseStatus == 1) si existen varios SKUs
    active = None
    for p in products:
        if int(p.get("LicenseStatus") or 0) == 1:
            active = p
            break
    if active is None and products:
        active = products[0]
    active = active or {}

    lic_code = int(active.get("LicenseStatus") or 0) if active else -1
    status_label, status_style = LICENSE_STATUS_MAP.get(lic_code, ("No determinado", "secondary"))

    oem_key = str(service.get("OA3xOriginalProductKey") or "").strip().upper()
    oem_desc = str(service.get("OA3xOriginalProductKeyDescription") or "").strip()
    reg_key = reg.get("backup_key_default") or reg.get("decoded_dpid_key") or ""
    partial_key = str(active.get("PartialProductKey") or "").strip().upper()
    channel_raw = str(active.get("ProductKeyChannel") or "").strip()
    desc = str(active.get("Description") or "").strip()
    kms_host = str(active.get("KeyManagementServiceMachine") or "").strip()
    grace_min = active.get("GracePeriodRemaining")

    grace_str = "Permanente"
    if lic_code == 1 and (grace_min is None or int(grace_min or 0) == 0):
        grace_str = "Activación Permanente"
    elif grace_min is not None and int(grace_min or 0) > 0:
        days = int(grace_min) // 1440
        grace_str = f"{days:,} días restantes ({int(grace_min):,} min)"

    channel_info = classify_license_channel(channel_raw, oem_uefi_key=oem_key, reg_key=reg_key, description=desc)

    edition_name = str(active.get("Name") or reg.get("product_name") or "Windows").strip()
    build_num = reg.get("current_build", "")
    # Windows 11 suele aparecer como "Windows 10" en ProductName del Registro cuando Build >= 22000
    if build_num.isdigit() and int(build_num) >= 22000 and "Windows 10" in edition_name:
        edition_name = edition_name.replace("Windows 10", "Windows 11")

    return {
        "hostname": socket.gethostname(),
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "edition_name": edition_name,
        "edition_id": reg.get("edition_id") or "N/A",
        "display_version": reg.get("display_version") or "N/A",
        "current_build": build_num or "N/A",
        "license_status_code": lic_code,
        "status_label": status_label,
        "status_style": status_style,
        "partial_key": partial_key or "N/A",
        "channel_raw": channel_raw or "N/A",
        "channel_label": channel_info["channel_label"],
        "transferable": channel_info["transferable"],
        "is_generic_digital": channel_info["is_generic_digital"],
        "advice": channel_info["advice"],
        "description": desc or "N/A",
        "expiration": grace_str,
        "kms_host": kms_host or "Ninguno",
        "oem_uefi_key": oem_key,
        "oem_uefi_desc": oem_desc or "N/A",
        "registry_key": reg_key,
        "decoded_dpid_key": reg.get("decoded_dpid_key") or "",
        "sl_service_version": str(service.get("Version") or "N/A"),
    }


def export_license_backup(info, dest_dir):
    """Guarda respaldo .json (reimportable) y .txt (legible) con metadatos e instrucciones post-formateo."""
    os.makedirs(dest_dir, exist_ok=True)
    host = re.sub(r"[^A-Za-z0-9_-]", "_", info.get("hostname") or "PC")
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"windows_license_backup_{host}_{ts}"
    json_path = os.path.join(dest_dir, f"{base_name}.json")
    txt_path = os.path.join(dest_dir, f"{base_name}.txt")

    payload = {
        "schema": "gui-cmd-advance-license-backup-v1",
        "exported_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "hostname": info.get("hostname"),
        "edition_name": info.get("edition_name"),
        "edition_id": info.get("edition_id"),
        "display_version": info.get("display_version"),
        "current_build": info.get("current_build"),
        "status_label": info.get("status_label"),
        "channel_raw": info.get("channel_raw"),
        "channel_label": info.get("channel_label"),
        "partial_key": info.get("partial_key"),
        "oem_uefi_key": info.get("oem_uefi_key") or "",
        "registry_key": info.get("registry_key") or "",
        "is_generic_digital": bool(info.get("is_generic_digital")),
        "advice": info.get("advice"),
    }
    with open(json_path, "w", encoding="utf-8") as fj:
        json.dump(payload, fj, indent=2, ensure_ascii=False)

    txt_lines = [
        "=" * 74,
        "RESPALDO DE LICENCIA DE WINDOWS — GUI CMD ADVANCE",
        "=" * 74,
        f"Fecha de respaldo : {payload['exported_at']}",
        f"Equipo            : {payload['hostname']}",
        f"Edición Windows   : {payload['edition_name']} ({payload['edition_id']} / {payload['display_version']} Build {payload['current_build']})",
        f"Estado Activación : {payload['status_label']}",
        f"Tipo / Canal      : {payload['channel_label']} ({payload['channel_raw']})",
        f"Últimos 5 dígitos : {payload['partial_key']}",
        f"Clave OEM (UEFI)  : {payload['oem_uefi_key'] or 'No presente en firmware UEFI'}",
        f"Clave Registro    : {payload['registry_key'] or 'No disponible'}",
        "",
        "NOTA IMPORTANTE ANTES Y DESPUÉS DE FORMATEAR:",
        f"  {payload['advice']}",
        "",
        "CÓMO RESTAURAR TU CLAVE DESPUÉS DE FORMATEAR:",
        "  1. Instala la MISMA edición de Windows indicada arriba.",
        "  2. Abre GUI CMD Advance > Sistema y Procesos > Gestor y Respaldo de Licencias.",
        "  3. En la pestaña 'Respaldar y Restaurar', carga este archivo .json y presiona 'Instalar y Activar'.",
        "  4. Si usas Licencia Digital, inicia sesión con tu Cuenta Microsoft en Configuración > Activación.",
        "=" * 74,
    ]
    with open(txt_path, "w", encoding="utf-8") as ft:
        ft.write("\n".join(txt_lines) + "\n")

    return json_path, txt_path


def load_license_backup(json_path):
    """Carga un respaldo .json generado por export_license_backup y selecciona la mejor clave disponible."""
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("El archivo de respaldo no tiene formato JSON válido.")
    preferred_key = (data.get("oem_uefi_key") or "").strip() or (data.get("registry_key") or "").strip()
    return {
        "data": data,
        "preferred_key": preferred_key,
    }


def _run_slmgr(args, timeout=45):
    """Ejecuta slmgr.vbs de forma segura vía cscript //nologo sin ventanas emergentes."""
    slmgr_path = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "slmgr.vbs")
    if not os.path.isfile(slmgr_path):
        return 1, "No se encontró C:\\Windows\\System32\\slmgr.vbs en el sistema."
    cmd = ["cscript.exe", "//nologo", slmgr_path, *args]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="mbcs",
            errors="replace",
            timeout=timeout,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        out = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        return proc.returncode, out or "(Sin salida del servicio de licencias)"
    except subprocess.TimeoutExpired:
        return 1, "Tiempo de espera agotado al comunicarse con slmgr.vbs."
    except Exception as e:
        return 1, f"Error ejecutando slmgr.vbs: {e}"


def install_product_key(raw_key):
    valid_key, err = validate_installable_key(raw_key)
    if err:
        return 1, err
    if not is_admin():
        return 1, "Se requieren privilegios de Administrador para instalar una clave de producto."
    return _run_slmgr(["/ipk", valid_key])


def activate_windows():
    if not is_admin():
        return 1, "Se requieren privilegios de Administrador para activar Windows."
    return _run_slmgr(["/ato"], timeout=60)


def uninstall_product_key():
    if not is_admin():
        return 1, "Se requieren privilegios de Administrador para desinstalar la clave actual."
    rc1, out1 = _run_slmgr(["/upk"])
    rc2, out2 = _run_slmgr(["/cpky"])
    combined = f"[slmgr /upk]\n{out1}\n\n[slmgr /cpky]\n{out2}"
    return (0 if rc1 == 0 and rc2 == 0 else 1), combined


def format_license_cli_report(info, show_full_keys=False):
    """Genera un informe estructurado de licencia (con claves enmascaradas por defecto)."""
    oem_disp = (info.get("oem_uefi_key") if show_full_keys else mask_product_key(info.get("oem_uefi_key"))) if info.get("oem_uefi_key") else "No presente en firmware UEFI"
    reg_disp = (info.get("registry_key") if show_full_keys else mask_product_key(info.get("registry_key"))) if info.get("registry_key") else "No disponible"

    lines = [
        "=" * 76,
        "AUDITORÍA DE LICENCIA Y ACTIVACIÓN DE WINDOWS — GUI CMD ADVANCE",
        f"Fecha: {info.get('timestamp', '')} | Equipo: {info.get('hostname', '')}",
        "=" * 76,
        f"  Edición Windows    : {info.get('edition_name')} ({info.get('edition_id')} | {info.get('display_version')} Build {info.get('current_build')})",
        f"  Estado Activación  : {info.get('status_label')}",
        f"  Tipo / Canal       : {info.get('channel_label')} ({info.get('channel_raw')})",
        f"  Transferibilidad   : {info.get('transferable')}",
        f"  Vigencia           : {info.get('expiration')}",
        f"  Últimos 5 dígitos  : {info.get('partial_key')}",
        f"  Clave OEM (UEFI)   : {oem_disp}",
        f"  Clave en Registro  : {reg_disp}",
        f"  Servidor KMS       : {info.get('kms_host')}",
        f"  Descripción SKU    : {info.get('description')}",
        "",
        "  Recomendación:",
        f"  {info.get('advice')}",
        "=" * 76,
    ]
    return "\n".join(lines)


# =============================================================================
# Interfaz Gráfica Pulse UI (3 Pestañas)
# =============================================================================
class LicenseManagerApp(tb.Window):
    def __init__(self, auto_scan=True):
        theme = ui_theme.get_saved_theme()
        super().__init__(themename=theme)
        self.title("Gestor y Respaldo de Licencias de Windows")
        center_window(self, 980, 700)
        self.minsize(860, 600)
        ui_theme.apply_window_chrome(self, theme)

        self._info = {}
        self._show_keys = tk.BooleanVar(value=False)
        self._key_input_var = tk.StringVar()
        self._key_input_var.trace_add("write", lambda *_a: self._validate_key_live())

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_toolbar()
        self._build_admin_banner()
        self._build_tabs()

        self.bind("<F5>", lambda _e: self.refresh_info())
        if auto_scan:
            self.after(150, self.refresh_info)

    def _build_toolbar(self):
        bar = tb.Frame(self, padding=(14, 10, 14, 6))
        bar.grid(row=0, column=0, sticky="ew")

        self._icon_refresh = ui_theme.get_bootstrap_icon("refresh", size=14, color="#FFFFFF", master=self)
        self.btn_refresh = tb.Button(
            bar, text=" Analizar (F5)", image=self._icon_refresh, compound="left",
            command=self.refresh_info, bootstyle="success",
        )
        self.btn_refresh.pack(side="left", padx=(0, 8))

        self.chk_show_keys = tb.Checkbutton(
            bar, text="Mostrar claves completas", variable=self._show_keys,
            command=self._render_info, bootstyle="round-toggle",
        )
        self.chk_show_keys.pack(side="left", padx=(4, 12))

        self.lbl_status = tb.Label(bar, text="Listo para auditar licencia de Windows...", font=("Segoe UI", 9))
        self.lbl_status.pack(side="left", padx=6)

        self._icon_ai = ui_theme.get_bootstrap_icon("ai", size=14, color="#FFFFFF", master=self)
        self.btn_ai = tb.Button(
            bar, text=" IA Licencia", image=self._icon_ai, compound="left",
            command=self.interpret_with_ai, bootstyle="info", state="disabled",
        )
        self.btn_ai.pack(side="right", padx=(6, 0))

        self._icon_table = ui_theme.get_bootstrap_icon("table", size=14, color="#FFFFFF", master=self)
        self.btn_html = tb.Button(
            bar, text=" Reporte HTML", image=self._icon_table, compound="left",
            command=self.export_html, bootstyle="primary", state="disabled",
        )
        self.btn_html.pack(side="right")

    def _build_admin_banner(self):
        banner = tb.Frame(self, padding=(14, 0, 14, 4))
        banner.grid(row=1, column=0, sticky="ew")
        if not is_admin():
            tb.Label(
                banner,
                text="AVISO: Ejecutando sin privilegios de Administrador. Puedes consultar y respaldar tu licencia, pero instalar o activar claves requiere Administrador.",
                bootstyle="inverse-warning",
                padding=(10, 6),
                font=("Segoe UI", 9, "bold"),
            ).pack(fill="x")

    def _build_tabs(self):
        self.nb = tb.Notebook(self, bootstyle="primary")
        self.nb.grid(row=2, column=0, padx=14, pady=(4, 14), sticky="nsew")

        self.tab_status = tb.Frame(self.nb, padding=12)
        self.tab_backup = tb.Frame(self.nb, padding=12)
        self.tab_acquire = tb.Frame(self.nb, padding=12)

        self.nb.add(self.tab_status, text="  Estado y Diagnóstico  ")
        self.nb.add(self.tab_backup, text="  Respaldar y Restaurar Clave  ")
        self.nb.add(self.tab_acquire, text="  Obtener Licencia Oficial / OEM  ")

        self._build_status_tab()
        self._build_backup_tab()
        self._build_acquire_tab()

    def _build_status_tab(self):
        t = self.tab_status
        t.grid_columnconfigure(0, weight=1)

        # Badges principales
        hero = tb.Labelframe(t, text=" Resumen de Activación ", padding=12, bootstyle="primary")
        hero.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        hero.grid_columnconfigure(2, weight=1)
        self.hero_card = hero

        b1 = tb.Frame(hero, padding=(6, 4))
        b1.grid(row=0, column=0, padx=(0, 12))
        tb.Label(b1, text="Estado de Activación", font=("Segoe UI", 9, "bold")).pack()
        self.lbl_badge_status = tb.Label(
            b1, text="--", font=("Segoe UI", 13, "bold"),
            bootstyle="inverse-secondary", width=22, anchor="center", padding=(10, 10),
        )
        self.lbl_badge_status.pack(pady=(4, 0))

        b2 = tb.Frame(hero, padding=(6, 4))
        b2.grid(row=0, column=1, padx=(0, 14))
        tb.Label(b2, text="Tipo de Licencia", font=("Segoe UI", 9, "bold")).pack()
        self.lbl_badge_channel = tb.Label(
            b2, text="--", font=("Segoe UI", 11, "bold"),
            bootstyle="inverse-info", width=28, anchor="center", justify="center",
            wraplength=240, padding=(10, 10),
        )
        self.lbl_badge_channel.pack(pady=(4, 0))

        self.lbl_advice = tb.Label(hero, text="Analizando...", font=("Segoe UI", 9), wraplength=340, justify="left")
        self.lbl_advice.grid(row=0, column=2, sticky="w", padx=(4, 0))

        # Ficha detallada
        details = tb.Labelframe(t, text=" Detalles Técnicos y Claves Detectadas ", padding=12, bootstyle="secondary")
        details.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        details.grid_columnconfigure(1, weight=1)
        details.grid_columnconfigure(3, weight=1)

        self._fields = {}
        spec = [
            ("edition", "Edición Windows:", 0, 0),
            ("build", "Versión / Build:", 0, 2),
            ("channel", "Canal Técnico:", 1, 0),
            ("transferable", "Transferibilidad:", 1, 2),
            ("partial", "Últimos 5 dígitos:", 2, 0),
            ("expiration", "Vigencia:", 2, 2),
            ("oem_key", "Clave OEM (UEFI/BIOS):", 3, 0),
            ("reg_key", "Clave en Registro:", 3, 2),
            ("kms", "Servidor KMS:", 4, 0),
            ("desc", "Descripción SKU:", 4, 2),
        ]
        for key, label, r, c in spec:
            tb.Label(details, text=label, font=("Segoe UI", 9, "bold")).grid(row=r, column=c, sticky="w", padx=(0, 6), pady=4)
            lbl = tb.Label(details, text="--", font=("Segoe UI", 9), wraplength=280, justify="left")
            lbl.grid(row=r, column=c + 1, sticky="w", padx=(0, 14), pady=4)
            self._fields[key] = lbl

        # Acciones rápidas
        actions = tb.Frame(t)
        actions.grid(row=2, column=0, sticky="ew", pady=(4, 0))

        tb.Button(
            actions, text="Respaldar Licencia Ahora (JSON + TXT)",
            bootstyle="success", command=self.backup_license_dialog,
        ).pack(side="left", padx=(0, 8))

        tb.Button(
            actions, text="Abrir Activación de Windows",
            bootstyle="info-outline", command=self.open_windows_activation_settings,
        ).pack(side="left", padx=(0, 8))

        tb.Button(
            actions, text="Copiar Resumen",
            bootstyle="secondary", command=self.copy_summary,
        ).pack(side="left")

    def _build_backup_tab(self):
        t = self.tab_backup
        t.grid_columnconfigure(0, weight=1)
        t.grid_rowconfigure(2, weight=1)

        # Sección 1: Respaldo
        bk = tb.Labelframe(t, text=" 1. Respaldar antes de formatear ", padding=10, bootstyle="success")
        bk.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        tb.Label(
            bk,
            text=(
                "Guarda tu clave OEM/Registro y la edición exacta de Windows en una USB o carpeta segura. "
                "Si tu equipo usa Licencia Digital, recuerda también iniciar sesión con tu Cuenta Microsoft antes de formatear."
            ),
            wraplength=860, justify="left", font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(0, 8))
        tb.Button(
            bk, text="Exportar Respaldo (.json + .txt)", bootstyle="success", command=self.backup_license_dialog
        ).pack(side="left")

        # Sección 2: Restaurar / Reinstalar clave propia
        rs = tb.Labelframe(t, text=" 2. Restaurar o Instalar tu Clave Genuina (slmgr.vbs oficial) ", padding=10, bootstyle="primary")
        rs.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        row1 = tb.Frame(rs)
        row1.pack(fill="x", pady=(0, 6))
        tb.Label(row1, text="Clave de producto (25 caracteres):", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))
        self.ent_key = tb.Entry(row1, textvariable=self._key_input_var, width=36, font=("Consolas", 11))
        self.ent_key.pack(side="left", padx=(0, 8))
        tb.Button(row1, text="Cargar desde Respaldo (.json)", bootstyle="info-outline", command=self.load_backup_dialog).pack(side="left", padx=(0, 6))
        self.btn_use_uefi = tb.Button(row1, text="Usar Clave OEM UEFI", bootstyle="secondary-outline", command=self.fill_uefi_key, state="disabled")
        self.btn_use_uefi.pack(side="left")

        self.lbl_key_valid = tb.Label(rs, text="Formato esperado: XXXXX-XXXXX-XXXXX-XXXXX-XXXXX", font=("Segoe UI", 9), bootstyle="secondary")
        self.lbl_key_valid.pack(anchor="w", pady=(0, 8))

        row2 = tb.Frame(rs)
        row2.pack(fill="x")
        tb.Button(row2, text="Instalar y Activar (/ipk + /ato)", bootstyle="primary", command=self.action_install_and_activate).pack(side="left", padx=(0, 8))
        tb.Button(row2, text="Solo Instalar Clave (/ipk)", bootstyle="secondary", command=self.action_install_only).pack(side="left", padx=(0, 8))
        tb.Button(row2, text="Solo Activar en Línea (/ato)", bootstyle="info", command=self.action_activate_only).pack(side="left", padx=(0, 14))
        tb.Button(row2, text="Desinstalar Clave Actual (/upk)", bootstyle="danger-outline", command=self.action_uninstall_key).pack(side="right")

        # Consola de resultados slmgr
        log_frame = tb.Labelframe(t, text=" Registro de Operaciones Oficiales (slmgr.vbs) ", padding=8, bootstyle="secondary")
        log_frame.grid(row=2, column=0, sticky="nsew")
        self.txt_log = ScrolledText(log_frame, font=("Consolas", 10), height=9, auto_hide=True)
        self.txt_log.pack(fill="both", expand=True)
        self.txt_log.text.configure(state="disabled")

    def _build_acquire_tab(self):
        t = self.tab_acquire
        t.grid_columnconfigure(0, weight=1)
        t.grid_columnconfigure(1, weight=1)

        c1 = tb.Labelframe(t, text=" Licencia Oficial Microsoft (Retail / Digital) ", padding=12, bootstyle="info")
        c1.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 10))
        tb.Label(
            c1,
            text=(
                "• Transferible a otro equipo si cambias de placa base o PC.\n"
                "• Se vincula directamente a tu Cuenta Microsoft.\n"
                "• Soporte oficial directo de Microsoft.\n"
                "• Ideal si cambias de hardware con frecuencia o actualizas de Home a Pro."
            ),
            justify="left", wraplength=400, font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(0, 12))
        tb.Button(
            c1, text="Comprar / Actualizar en Microsoft Store",
            bootstyle="info", command=lambda: webbrowser.open(URL_MS_STORE_WIN11_PRO),
        ).pack(fill="x", pady=(0, 6))
        tb.Button(
            c1, text="Abrir Página Oficial de Windows 11",
            bootstyle="info-outline", command=lambda: webbrowser.open(URL_MS_GET_WINDOWS),
        ).pack(fill="x")

        c2 = tb.Labelframe(t, text=" Licencia OEM (Distribuidores Autorizados) ", padding=12, bootstyle="warning")
        c2.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 10))
        tb.Label(
            c2,
            text=(
                "• Más económica; diseñada para equipos nuevos o ensamblados.\n"
                "• Queda vinculada permanentemente a la placa base donde se activa.\n"
                "• No se puede transferir a otra computadora distinta.\n"
                "• Checklist anti-fraude: exige factura/distribuidor autorizado y verifica\n"
                "  en esta herramienta que el canal sea OEM o Retail (nunca Volume:GVLK/KMS)."
            ),
            justify="left", wraplength=400, font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(0, 12))
        tb.Button(
            c2, text="Abrir Configuración de Activación de Windows",
            bootstyle="warning", command=self.open_windows_activation_settings,
        ).pack(fill="x", pady=(0, 6))
        tb.Button(
            c2, text="Guía Oficial de Activación Microsoft",
            bootstyle="secondary-outline", command=lambda: webbrowser.open(URL_MS_ACTIVATION_HELP),
        ).pack(fill="x")

        note = tb.Labelframe(t, text=" Recomendación Antes de Comprar ", padding=10, bootstyle="secondary")
        note.grid(row=1, column=0, columnspan=2, sticky="ew")
        tb.Label(
            note,
            text=(
                "1) Verifica en la pestaña 'Estado y Diagnóstico' qué edición exacta tienes instalada (Home, Pro, Workstations) antes de comprar.\n"
                "2) Si tu equipo es una laptop de marca, comprueba si ya incluye una Clave OEM (UEFI/BIOS): en ese caso no necesitas comprar otra licencia.\n"
                "3) Tras activar una licencia nueva, usa 'Respaldar Licencia' para conservar una copia segura antes de futuros formateos."
            ),
            justify="left", wraplength=880, font=("Segoe UI", 9),
        ).pack(anchor="w")

    def _append_log(self, text):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.txt_log.text.configure(state="normal")
        self.txt_log.text.insert("end", f"[{ts}] {text}\n")
        self.txt_log.text.see("end")
        self.txt_log.text.configure(state="disabled")

    def _validate_key_live(self):
        raw = self._key_input_var.get().strip()
        if not raw:
            self.lbl_key_valid.configure(text="Formato esperado: XXXXX-XXXXX-XXXXX-XXXXX-XXXXX", bootstyle="secondary")
            return
        formatted, err = validate_installable_key(raw)
        if err:
            self.lbl_key_valid.configure(text=err, bootstyle="danger")
        else:
            self.lbl_key_valid.configure(text=f"Formato válido: {formatted}", bootstyle="success")

    def refresh_info(self):
        self.lbl_status.configure(text="Consultando servicio de licencias de Windows...")
        self.btn_refresh.configure(state="disabled")

        def _worker():
            info = collect_windows_license_info()
            try:
                self.after(0, self._on_info_loaded, info)
            except Exception:
                pass

        threading.Thread(target=_worker, daemon=True).start()

    def _on_info_loaded(self, info):
        self._info = info or {}
        self.btn_refresh.configure(state="normal")
        self.btn_ai.configure(state="normal")
        self.btn_html.configure(state="normal")
        self.lbl_status.configure(text=f"Auditoría completada ({self._info.get('timestamp', '')}).")
        self._render_info()

    def _render_info(self):
        info = self._info
        if not info:
            return
        s_style = info.get("status_style", "secondary")
        self.hero_card.configure(bootstyle=s_style)
        self.lbl_badge_status.configure(text=info.get("status_label", "--"), bootstyle=f"inverse-{s_style}")
        self.lbl_badge_channel.configure(text=info.get("channel_label", "--"), bootstyle="inverse-info")
        self.lbl_advice.configure(text=info.get("advice", ""))

        show_full = self._show_keys.get()
        oem_raw = info.get("oem_uefi_key") or ""
        reg_raw = info.get("registry_key") or ""
        oem_disp = (oem_raw if show_full else mask_product_key(oem_raw)) if oem_raw else "No presente en firmware UEFI"
        reg_disp = (reg_raw if show_full else mask_product_key(reg_raw)) if reg_raw else "No disponible"

        self._fields["edition"].configure(text=f"{info.get('edition_name', 'N/A')} ({info.get('edition_id', 'N/A')})")
        self._fields["build"].configure(text=f"{info.get('display_version', 'N/A')} (Build {info.get('current_build', 'N/A')})")
        self._fields["channel"].configure(text=info.get("channel_raw", "N/A"))
        self._fields["transferable"].configure(text=info.get("transferable", "N/A"))
        self._fields["partial"].configure(text=info.get("partial_key", "N/A"))
        self._fields["expiration"].configure(text=info.get("expiration", "N/A"))
        self._fields["oem_key"].configure(text=oem_disp)
        self._fields["reg_key"].configure(text=reg_disp)
        self._fields["kms"].configure(text=info.get("kms_host", "Ninguno"))
        self._fields["desc"].configure(text=info.get("description", "N/A"))

        self.btn_use_uefi.configure(state="normal" if oem_raw else "disabled")

    def backup_license_dialog(self):
        if not self._info:
            return
        default_dir = get_user_data_path("backups")
        os.makedirs(default_dir, exist_ok=True)
        dest = filedialog.askdirectory(parent=self, initialdir=default_dir, title="Elige carpeta para guardar el respaldo de licencia")
        if not dest:
            return
        try:
            jpath, tpath = export_license_backup(self._info, dest)
            self._append_log(f"Respaldo guardado:\n  JSON: {jpath}\n  TXT : {tpath}")
            messagebox.showinfo(
                "Respaldo Creado",
                f"Respaldo de licencia guardado correctamente en:\n\n{jpath}\n{tpath}\n\nGuarda estos archivos en una USB o nube privada antes de formatear.",
                parent=self,
            )
        except Exception as e:
            messagebox.showerror("Error al Respaldar", str(e), parent=self)

    def load_backup_dialog(self):
        default_dir = get_user_data_path("backups")
        path = filedialog.askopenfilename(
            parent=self,
            initialdir=default_dir if os.path.isdir(default_dir) else None,
            filetypes=[("Respaldo de Licencia JSON", "*.json"), ("Todos los archivos", "*.*")],
        )
        if not path:
            return
        try:
            loaded = load_license_backup(path)
            key = loaded.get("preferred_key") or ""
            if key:
                self._key_input_var.set(key)
                self._append_log(f"Clave cargada desde respaldo ({os.path.basename(path)}): {mask_product_key(key)}")
            else:
                messagebox.showwarning("Sin clave", "El archivo de respaldo no contiene una clave OEM ni de Registro.", parent=self)
        except Exception as e:
            messagebox.showerror("Error al Cargar Respaldo", str(e), parent=self)

    def fill_uefi_key(self):
        oem = (self._info or {}).get("oem_uefi_key") or ""
        if oem:
            self._key_input_var.set(oem)
            self._append_log(f"Clave OEM UEFI pre-cargada: {mask_product_key(oem)}")

    def _run_slmgr_async(self, label, fn):
        self._append_log(f"Iniciando: {label}...")

        def _work():
            rc, out = fn()
            try:
                self.after(0, lambda: self._on_slmgr_done(label, rc, out))
            except Exception:
                pass

        threading.Thread(target=_work, daemon=True).start()

    def _on_slmgr_done(self, label, rc, out):
        prefix = "[OK]" if rc == 0 else f"[ERROR RC={rc}]"
        self._append_log(f"{prefix} {label}:\n{out}")
        self.refresh_info()

    def action_install_only(self):
        key, err = validate_installable_key(self._key_input_var.get())
        if err:
            messagebox.showerror("Clave Inválida", err, parent=self)
            return
        if not messagebox.askyesno("Confirmar Instalación", f"¿Instalar la clave de producto {mask_product_key(key)} mediante slmgr.vbs /ipk?", parent=self):
            return
        self._run_slmgr_async("Instalar clave (/ipk)", lambda: install_product_key(key))

    def action_activate_only(self):
        if not messagebox.askyesno("Confirmar Activación", "¿Intentar activar Windows en línea con los servidores oficiales de Microsoft (slmgr.vbs /ato)?", parent=self):
            return
        self._run_slmgr_async("Activar Windows (/ato)", activate_windows)

    def action_install_and_activate(self):
        key, err = validate_installable_key(self._key_input_var.get())
        if err:
            messagebox.showerror("Clave Inválida", err, parent=self)
            return
        if not messagebox.askyesno(
            "Confirmar Instalación y Activación",
            f"¿Instalar la clave {mask_product_key(key)} y activar Windows en línea mediante slmgr.vbs?",
            parent=self,
        ):
            return

        def _both():
            rc1, out1 = install_product_key(key)
            if rc1 != 0:
                return rc1, out1
            rc2, out2 = activate_windows()
            return rc2, f"[slmgr /ipk]\n{out1}\n\n[slmgr /ato]\n{out2}"

        self._run_slmgr_async("Instalar y Activar (/ipk + /ato)", _both)

    def action_uninstall_key(self):
        if not messagebox.askyesno(
            "ADVERTENCIA — Desinstalar Clave Actual",
            "Esto eliminará la clave de producto actual de Windows (slmgr /upk y /cpky), dejando el equipo SIN ACTIVAR.\n\n"
            "Úsalo solo si vas a transferir una licencia Retail a otra PC y ya hiciste respaldo.\n¿Deseas continuar?",
            parent=self,
        ):
            return
        self._run_slmgr_async("Desinstalar clave (/upk + /cpky)", uninstall_product_key)

    def open_windows_activation_settings(self):
        try:
            if os.name == "nt":
                os.startfile("ms-settings:activation")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir Configuración de Windows: {e}", parent=self)

    def copy_summary(self):
        if not self._info:
            return
        txt = format_license_cli_report(self._info, show_full_keys=self._show_keys.get())
        try:
            self.clipboard_clear()
            self.clipboard_append(txt)
            self.lbl_status.configure(text="Resumen de licencia copiado al portapapeles.")
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)

    def export_html(self):
        if not self._info:
            return
        try:
            from functions.report_generator import generate_html_report
            txt = format_license_cli_report(self._info, show_full_keys=self._show_keys.get())
            html_doc = generate_html_report(
                txt,
                title="Auditoría de Licencia de Windows",
                command="__INTERNAL__ --run-license-manager",
                category="Sistema y Procesos",
            )
            rep_dir = get_user_data_path("reports")
            os.makedirs(rep_dir, exist_ok=True)
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            out_path = os.path.join(rep_dir, f"license_report_{ts}.html")
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(html_doc)
            self.lbl_status.configure(text=f"Reporte exportado: {out_path}")
            if os.name == "nt":
                os.startfile(out_path)
        except Exception as e:
            messagebox.showerror("Error al Exportar", str(e), parent=self)

    def interpret_with_ai(self):
        if not self._info:
            return
        # Por privacidad, siempre enviamos claves enmascaradas a la IA
        txt = format_license_cli_report(self._info, show_full_keys=False)
        from functions.interpreter_addon import InterpreterApp
        InterpreterApp(self, initial_text=txt, domain="system")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Gestor y Respaldo de Licencias de Windows")
    parser.add_argument("--gui", action="store_true", help="Abrir panel gráfico de licencias (por defecto)")
    parser.add_argument("--cli", action="store_true", help="Ejecutar auditoría de licencia en consola (solo lectura)")
    parser.add_argument("--show-keys", action="store_true", help="Mostrar claves completas en modo --cli (por defecto enmascaradas)")
    args, _ = parser.parse_known_args(argv)

    if args.cli:
        info = collect_windows_license_info()
        safe_print(format_license_cli_report(info, show_full_keys=args.show_keys))
        return 0

    app = LicenseManagerApp(auto_scan=True)
    app.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
