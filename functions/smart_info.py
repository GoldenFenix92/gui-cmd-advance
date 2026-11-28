import argparse
import ctypes
import datetime
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as tb

from functions import ui_theme
from functions.utils import center_window, get_user_data_path, safe_print


# =============================================================================
# Catálogo ampliado de atributos SMART (ATA/SATA HDD & SSD — 80+ IDs)
# =============================================================================
KNOWN_ATTRIBUTES = {
    1: "Tasa de Errores de Lectura",
    2: "Rendimiento (Throughput)",
    3: "Tiempo de Arranque (Spin-Up)",
    4: "Ciclos de Arranque/Parada",
    5: "Sectores Reasignados",
    6: "Margen de Canal de Lectura",
    7: "Tasa de Errores de Búsqueda",
    8: "Rendimiento de Tiempo de Búsqueda",
    9: "Horas de Encendido",
    10: "Reintentos de Giro (Spin Retry)",
    11: "Reintentos de Recalibración",
    12: "Ciclos de Encendido (Power Cycles)",
    13: "Errores de Lectura por Software",
    22: "Nivel de Helio Actual",
    100: "Bloques Borrados (SSD)",
    103: "Tabla de Traducción Reconstruida",
    169: "Porcentaje de Vida Restante (SSD)",
    170: "Bloques de Reserva Disponibles",
    171: "Fallos de Programación SSD",
    172: "Fallos de Borrado SSD",
    173: "Conteo de Nivelación de Desgaste (Wear Leveling)",
    174: "Pérdidas Inesperadas de Energía",
    175: "Fallo de Protección de Energía",
    176: "Fallos de Borrado (Chip)",
    177: "Rango de Nivelación de Desgaste",
    178: "Bloques Reservados Usados (Chip)",
    179: "Bloques Reservados Usados (Total)",
    180: "Bloques Reservados Sin Usar (Total)",
    181: "Fallos de Programación (Total)",
    182: "Fallos de Borrado (Total)",
    183: "Degradación de Interfaz SATA",
    184: "Errores End-to-End (Caché)",
    187: "Errores Incorregibles Reportados",
    188: "Tiempo de Espera de Comandos (Timeout)",
    189: "Escrituras de Vuelo Alto (High Fly)",
    190: "Temperatura del Flujo de Aire (°C)",
    191: "Errores por Impacto / Sensor G",
    192: "Apagados Inseguros / Retracciones",
    193: "Ciclos de Carga/Descarga de Cabezal",
    194: "Temperatura (°C)",
    195: "Errores ECC Recuperados por Hardware",
    196: "Eventos de Reasignación de Sectores",
    197: "Sectores Pendientes de Reasignación",
    198: "Sectores Incorregibles (Offline)",
    199: "Errores CRC UltraDMA (Cable/Interfaz)",
    200: "Tasa de Errores de Escritura",
    201: "Errores de Lectura Fuera de Pista",
    202: "Porcentaje de Vida Usada / Errores DAM",
    204: "Correcciones ECC por Software",
    206: "Altura de Vuelo del Cabezal",
    210: "Recuperaciones Exitosas",
    220: "Desplazamiento del Disco",
    222: "Horas de Carga del Cabezal",
    223: "Reintentos de Carga/Descarga",
    225: "Ciclos de Carga (HDD)",
    226: "Tiempo de Carga del Cabezal",
    230: "Amplitud de Cabeza / Estado de Vida SSD",
    231: "Vida Restante del SSD (%)",
    232: "Espacio Reservado Disponible / Desgaste (%)",
    233: "Indicador de Desgaste de Medios (Media Wearout)",
    234: "Borrado Promedio / Máximo (SSD)",
    235: "Conteo de Bloques Buenos / Recuperación Energía",
    240: "Horas de Vuelo del Cabezal",
    241: "Total LBAs Escritos (Host Writes)",
    242: "Total LBAs Leídos (Host Reads)",
    243: "Total LBAs Escritos Expandido",
    244: "Total LBAs Leídos Expandido",
    245: "Vida Restante NAND / Escrituras Flash",
    246: "Sectores Escritos Totales",
    247: "Páginas Escritas por Host",
    248: "Páginas Escritas en Segundo Plano",
    249: "Escrituras NAND Totales (GiB)",
    250: "Tasa de Reintentos de Lectura",
    251: "Bloques Borrados Mínimos",
    252: "Bloques Malos Recién Añadidos",
    254: "Protección contra Caída Libre",
}

ATTRIBUTE_DESCRIPTIONS = {
    1: "Frecuencia de errores de hardware al leer datos de la superficie del disco.",
    5: "Número de sectores defectuosos reubicados al área de reserva. Un valor > 0 indica desgaste físico.",
    7: "Tasa de errores de posicionamiento del cabezal magnético (en Seagate el valor crudo suele ser alto por diseño).",
    9: "Tiempo acumulado que la unidad ha estado encendida.",
    10: "Número de reintentos para que los platos alcancen la velocidad nominal de giro.",
    12: "Cantidad total de ciclos completos de encendido y apagado del disco.",
    169: "Porcentaje de vida útil restante estimado por el controlador del SSD (Realtek/Maxio/ADATA/Kingston).",
    170: "Bloques NAND de reserva disponibles para reemplazar celdas desgastadas.",
    173: "Promedio de ciclos de borrado/escritura en celdas NAND del SSD.",
    174: "Apagados repentinos sin señal de cierre limpio al SSD.",
    184: "Errores de paridad en la ruta de datos entre la caché y el controlador.",
    187: "Errores de lectura que no pudieron recuperarse mediante corrección ECC.",
    188: "Operaciones abortadas por falta de respuesta del disco (posible fallo de cable o alimentación).",
    190: "Temperatura interna del aire o carcasa del disco.",
    191: "Impactos o vibraciones fuertes detectados por el acelerómetro del disco.",
    192: "Retracciones de emergencia del cabezal o apagados inseguros.",
    193: "Veces que el cabezal se estacionó en la rampa de carga.",
    194: "Temperatura actual del sensor principal de la unidad.",
    196: "Intentos de mover datos desde sectores dañados hacia sectores de reserva.",
    197: "Sectores inestables esperando ser reasignados en la próxima escritura. Riesgo de pérdida de datos.",
    198: "Sectores que fallaron permanentemente en pruebas offline sin posibilidad de corrección.",
    199: "Errores de comunicación en el bus SATA. Suele indicar cable SATA flojo o dañado, no fallo del disco.",
    231: "Porcentaje estimado de vida útil restante de las celdas NAND del SSD.",
    232: "Porcentaje de bloques de reserva o desgaste del SSD.",
    233: "Indicador de vida restante de los medios flash (100 = nuevo, baja conforme se escribe).",
    241: "Volumen total de datos escritos por el sistema operativo hacia la unidad.",
    242: "Volumen total de datos leídos por el sistema operativo desde la unidad.",
}

# Atributos críticos de precaución (estilo CrystalDiskInfo)
CAUTION_RAW_ATTR_IDS = {5, 196, 197, 198}
CRITICAL_RAW_ATTR_IDS = {184, 187}
SSD_LIFE_LEFT_ATTR_IDS = {231, 233}


# =============================================================================
# Constantes Win32 para lectura NVMe SMART/Health nativa (sin binarios externos)
# =============================================================================
IOCTL_STORAGE_QUERY_PROPERTY = 0x002D1400
GENERIC_READ = 0x80000000
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
OPEN_EXISTING = 3
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

STORAGE_ADAPTER_PROTOCOL_SPECIFIC_PROPERTY = 49
STORAGE_DEVICE_PROTOCOL_SPECIFIC_PROPERTY = 50
PROPERTY_STANDARD_QUERY = 0
PROTOCOL_TYPE_NVME = 3
NVME_DATA_TYPE_LOG_PAGE = 2
NVME_LOG_PAGE_HEALTH_INFO = 0x02


class _StorageProtocolSpecificData(ctypes.Structure):
    _fields_ = [
        ("ProtocolType", ctypes.c_uint32),
        ("DataType", ctypes.c_uint32),
        ("ProtocolDataRequestValue", ctypes.c_uint32),
        ("ProtocolDataRequestSubValue", ctypes.c_uint32),
        ("ProtocolDataOffset", ctypes.c_uint32),
        ("ProtocolDataLength", ctypes.c_uint32),
        ("FixedProtocolReturnData", ctypes.c_uint32),
        ("ProtocolDataRequestSubValue2", ctypes.c_uint32),
        ("ProtocolDataRequestSubValue3", ctypes.c_uint32),
        ("ProtocolDataRequestSubValue4", ctypes.c_uint32),
    ]


class _StoragePropertyQueryNvme(ctypes.Structure):
    _fields_ = [
        ("PropertyId", ctypes.c_uint32),
        ("QueryType", ctypes.c_uint32),
        ("ProtocolSpecificData", _StorageProtocolSpecificData),
        ("DataBuffer", ctypes.c_ubyte * 512),
    ]


class _StorageProtocolDataDescriptor(ctypes.Structure):
    _fields_ = [
        ("Version", ctypes.c_uint32),
        ("Size", ctypes.c_uint32),
        ("ProtocolSpecificData", _StorageProtocolSpecificData),
    ]


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def format_bytes_human(num_bytes):
    try:
        val = float(num_bytes or 0)
    except Exception:
        return "N/A"
    if val <= 0:
        return "0 B"
    for unit in ("B", "KB", "MB", "GB", "TB", "PB"):
        if val < 1024.0 or unit == "PB":
            return f"{val:.1f} {unit}" if unit in ("GB", "TB", "PB") else f"{val:.0f} {unit}"
        val /= 1024.0
    return f"{val:.1f} PB"


def format_hours_human(hours):
    if hours is None:
        return "N/A"
    try:
        h = int(hours)
    except Exception:
        return "N/A"
    if h < 0:
        return "N/A"
    days = h // 24
    if days >= 1:
        return f"{h:,} h ({days:,} días)"
    return f"{h:,} h"


def _le_uint128(buf, offset):
    lo, hi = struct.unpack_from("<QQ", buf, offset)
    return (hi << 64) | lo


# =============================================================================
# Parseo NVMe SMART / Health Information Log Page (0x02, 512 bytes)
# =============================================================================
def parse_nvme_smart_log(raw_bytes):
    """Parsea los 512 bytes oficiales de la página de log SMART/Health (0x02) NVMe."""
    if not raw_bytes or len(raw_bytes) < 216:
        return None
    buf = bytes(raw_bytes[:512])

    critical_warning = buf[0]
    comp_temp_k = struct.unpack_from("<H", buf, 1)[0]
    temp_c = (comp_temp_k - 273) if comp_temp_k >= 200 else None
    avail_spare = buf[3]
    avail_spare_thresh = buf[4]
    pct_used = buf[5]

    data_units_read = _le_uint128(buf, 32)
    data_units_written = _le_uint128(buf, 48)
    host_read_cmds = _le_uint128(buf, 64)
    host_write_cmds = _le_uint128(buf, 80)
    controller_busy_min = _le_uint128(buf, 96)
    power_cycles = _le_uint128(buf, 112)
    power_on_hours = _le_uint128(buf, 128)
    unsafe_shutdowns = _le_uint128(buf, 144)
    media_errors = _le_uint128(buf, 160)
    err_log_entries = _le_uint128(buf, 176)
    warn_temp_time = struct.unpack_from("<I", buf, 192)[0]
    crit_temp_time = struct.unpack_from("<I", buf, 196)[0]

    extra_temps = []
    for idx in range(8):
        tk_val = struct.unpack_from("<H", buf, 200 + idx * 2)[0]
        if tk_val >= 200:
            extra_temps.append(tk_val - 273)

    # En NVMe, 1 Data Unit = 1000 * 512 bytes = 512,000 bytes
    bytes_read = data_units_read * 512000
    bytes_written = data_units_written * 512000

    def _nvme_attr(code, name, raw_val, display_str, status="ok", desc=""):
        hex_val = f"{int(raw_val) & ((1 << 48) - 1):012X}"
        return {
            "id": code,
            "id_hex": f"{code:02X}",
            "name": name,
            "current": None,
            "worst": None,
            "threshold": None,
            "raw": int(raw_val),
            "raw_hex": hex_val,
            "raw_display": display_str,
            "status": status,
            "description": desc,
        }

    attrs = [
        _nvme_attr(
            0x01,
            "Advertencia Crítica (Critical Warning)",
            critical_warning,
            f"0x{critical_warning:02X}" if critical_warning else "0 (Normal)",
            "danger" if critical_warning > 0 else "ok",
            "Máscara de bits NVMe que indica fallos de reserva, temperatura crítica, degradación o modo solo lectura.",
        ),
        _nvme_attr(
            0x02,
            "Temperatura Compuesta",
            temp_c if temp_c is not None else 0,
            f"{temp_c} °C" if temp_c is not None else "N/A",
            "danger" if (temp_c is not None and temp_c >= 70) else ("warning" if (temp_c is not None and temp_c >= 55) else "ok"),
            "Temperatura principal reportada por el controlador NVMe.",
        ),
        _nvme_attr(
            0x03,
            "Reserva Disponible (Available Spare)",
            avail_spare,
            f"{avail_spare} %",
            "danger" if (avail_spare_thresh > 0 and avail_spare <= avail_spare_thresh) else ("warning" if avail_spare < 20 else "ok"),
            "Porcentaje normalizado de capacidad de bloques de reserva aún disponible.",
        ),
        _nvme_attr(
            0x04,
            "Umbral de Reserva Disponible",
            avail_spare_thresh,
            f"{avail_spare_thresh} %",
            "ok",
            "Umbral mínimo de reserva; si la Reserva Disponible cae por debajo se dispara alerta crítica.",
        ),
        _nvme_attr(
            0x05,
            "Porcentaje de Vida Usada (Percentage Used)",
            pct_used,
            f"{pct_used} % usado ({max(0, 100 - pct_used)} % restante)",
            "danger" if pct_used >= 100 else ("warning" if pct_used >= 90 else "ok"),
            "Estimación del fabricante del porcentaje de vida útil de la memoria NAND consumida.",
        ),
        _nvme_attr(
            0x06,
            "Unidades de Datos Leídas",
            data_units_read,
            f"{data_units_read:,} ({format_bytes_human(bytes_read)})",
            "ok",
            "Cantidad total de datos leídos por el sistema (cada unidad equivale a 512,000 bytes).",
        ),
        _nvme_attr(
            0x07,
            "Unidades de Datos Escritas (TBW)",
            data_units_written,
            f"{data_units_written:,} ({format_bytes_human(bytes_written)})",
            "ok",
            "Cantidad total de datos escritos por el sistema (TBW acumulado de la unidad).",
        ),
        _nvme_attr(
            0x08,
            "Comandos de Lectura del Host",
            host_read_cmds,
            f"{host_read_cmds:,}",
            "ok",
            "Número total de comandos de lectura completados por el controlador NVMe.",
        ),
        _nvme_attr(
            0x09,
            "Comandos de Escritura del Host",
            host_write_cmds,
            f"{host_write_cmds:,}",
            "ok",
            "Número total de comandos de escritura completados por el controlador NVMe.",
        ),
        _nvme_attr(
            0x0A,
            "Tiempo Ocupado del Controlador",
            controller_busy_min,
            f"{controller_busy_min:,} min",
            "ok",
            "Minutos acumulados con el controlador ocupado procesando comandos de E/S.",
        ),
        _nvme_attr(
            0x0B,
            "Ciclos de Encendido (Power Cycles)",
            power_cycles,
            f"{power_cycles:,}",
            "ok",
            "Número total de encendidos de la unidad NVMe.",
        ),
        _nvme_attr(
            0x0C,
            "Horas de Encendido (Power On Hours)",
            power_on_hours,
            format_hours_human(power_on_hours),
            "ok",
            "Horas totales acumuladas con la unidad encendida.",
        ),
        _nvme_attr(
            0x0D,
            "Apagados Inseguros (Unsafe Shutdowns)",
            unsafe_shutdowns,
            f"{unsafe_shutdowns:,}",
            "ok",
            "Número de cortes de energía sin notificación previa de apagado al controlador.",
        ),
        _nvme_attr(
            0x0E,
            "Errores de Integridad de Medios y Datos",
            media_errors,
            f"{media_errors:,}",
            "danger" if media_errors > 0 else "ok",
            "Errores irrecuperables de integridad de datos detectados por el controlador NVMe.",
        ),
        _nvme_attr(
            0x0F,
            "Entradas en Registro de Errores",
            err_log_entries,
            f"{err_log_entries:,}",
            "ok",
            "Número de entradas históricas en el log interno de errores NVMe.",
        ),
    ]

    if warn_temp_time > 0 or crit_temp_time > 0:
        attrs.append(_nvme_attr(
            0x10,
            "Tiempo en Temperatura de Alerta / Crítica",
            warn_temp_time + crit_temp_time,
            f"Alerta: {warn_temp_time} min | Crítica: {crit_temp_time} min",
            "danger" if crit_temp_time > 0 else "warning",
            "Minutos acumulados operando por encima de los límites térmicos del fabricante.",
        ))

    for i, t_extra in enumerate(extra_temps, 1):
        attrs.append(_nvme_attr(
            0x10 + i,
            f"Sensor de Temperatura {i}",
            t_extra,
            f"{t_extra} °C",
            "danger" if t_extra >= 75 else ("warning" if t_extra >= 60 else "ok"),
            f"Lectura del sensor térmico secundario #{i} del SSD NVMe.",
        ))

    return {
        "critical_warning": critical_warning,
        "temperature_c": temp_c,
        "available_spare": avail_spare,
        "available_spare_threshold": avail_spare_thresh,
        "percentage_used": pct_used,
        "health_percent": max(0, min(100, 100 - pct_used)),
        "bytes_read": bytes_read,
        "bytes_written": bytes_written,
        "power_cycles": power_cycles,
        "power_on_hours": power_on_hours,
        "unsafe_shutdowns": unsafe_shutdowns,
        "media_errors": media_errors,
        "error_log_entries": err_log_entries,
        "attributes": attrs,
    }


def read_nvme_smart_log(disk_number):
    """Consulta el Log Page SMART/Health (0x02) de un NVMe vía DeviceIoControl nativo."""
    if os.name != "nt":
        return None
    kernel32 = ctypes.windll.kernel32
    path = f"\\\\.\\PhysicalDrive{int(disk_number)}"
    handle = kernel32.CreateFileW(
        path,
        GENERIC_READ,
        FILE_SHARE_READ | FILE_SHARE_WRITE,
        None,
        OPEN_EXISTING,
        0,
        None,
    )
    if handle == INVALID_HANDLE_VALUE or handle == 0:
        return None

    try:
        for prop_id in (STORAGE_ADAPTER_PROTOCOL_SPECIFIC_PROPERTY, STORAGE_DEVICE_PROTOCOL_SPECIFIC_PROPERTY):
            query = _StoragePropertyQueryNvme()
            query.PropertyId = prop_id
            query.QueryType = PROPERTY_STANDARD_QUERY
            query.ProtocolSpecificData.ProtocolType = PROTOCOL_TYPE_NVME
            query.ProtocolSpecificData.DataType = NVME_DATA_TYPE_LOG_PAGE
            query.ProtocolSpecificData.ProtocolDataRequestValue = NVME_LOG_PAGE_HEALTH_INFO
            query.ProtocolSpecificData.ProtocolDataRequestSubValue = 0
            query.ProtocolSpecificData.ProtocolDataOffset = ctypes.sizeof(_StorageProtocolSpecificData)
            query.ProtocolSpecificData.ProtocolDataLength = 512

            out_size = ctypes.sizeof(_StorageProtocolDataDescriptor) + 512
            out_buf = (ctypes.c_ubyte * out_size)()
            bytes_returned = ctypes.c_uint32(0)

            ok = kernel32.DeviceIoControl(
                handle,
                IOCTL_STORAGE_QUERY_PROPERTY,
                ctypes.byref(query),
                ctypes.sizeof(query),
                ctypes.byref(out_buf),
                out_size,
                ctypes.byref(bytes_returned),
                None,
            )
            if ok and bytes_returned.value >= ctypes.sizeof(_StorageProtocolDataDescriptor) + 216:
                desc = _StorageProtocolDataDescriptor.from_buffer_copy(out_buf)
                data_offset = 8 + desc.ProtocolSpecificData.ProtocolDataOffset
                data_len = desc.ProtocolSpecificData.ProtocolDataLength
                if data_len >= 216 and data_offset + data_len <= out_size:
                    raw_log = bytes(out_buf[data_offset:data_offset + data_len])
                    parsed = parse_nvme_smart_log(raw_log)
                    if parsed is not None:
                        return parsed
    except Exception:
        return None
    finally:
        try:
            kernel32.CloseHandle(handle)
        except Exception:
            pass
    return None


# =============================================================================
# Parseo ATA/SATA SMART Data + Thresholds (WMI)
# =============================================================================
def parse_smart_thresholds(vendor_thresholds):
    """Parsea MSStorageDriver_FailurePredictThresholds.VendorSpecific -> {attr_id: threshold}."""
    thresholds = {}
    if not vendor_thresholds or len(vendor_thresholds) < 362:
        return thresholds
    for i in range(30):
        offset = 2 + (i * 12)
        attr_id = int(vendor_thresholds[offset])
        if attr_id == 0:
            continue
        thresholds[attr_id] = int(vendor_thresholds[offset + 1])
    return thresholds


def _format_ata_raw_display(attr_id, raw_val):
    if attr_id in (190, 194):
        temp = raw_val & 0xFF
        if 0 < temp < 120:
            lo = (raw_val >> 16) & 0xFF
            hi = (raw_val >> 24) & 0xFF
            if 0 < lo < hi < 120:
                return f"{temp} °C (Min {lo} / Max {hi})"
            return f"{temp} °C"
    if attr_id == 9:
        hrs = raw_val & 0xFFFFFFFF
        return format_hours_human(hrs)
    return f"{raw_val:,}"


def parse_smart_data(vendor_specific, thresholds_specific=None):
    """Parsea el buffer ATA SMART (362+ bytes) y opcionalmente sus umbrales."""
    attributes = []
    if not vendor_specific or len(vendor_specific) < 362:
        return attributes

    thresh_map = parse_smart_thresholds(thresholds_specific) if thresholds_specific else {}

    for i in range(30):
        offset = 2 + (i * 12)
        attr_id = int(vendor_specific[offset])
        if attr_id == 0:
            continue

        current_val = int(vendor_specific[offset + 3])
        worst_val = int(vendor_specific[offset + 4])
        threshold_val = thresh_map.get(attr_id)

        raw_val = 0
        for j in range(6):
            raw_val |= int(vendor_specific[offset + 5 + j]) << (8 * j)

        status = "ok"
        if threshold_val is not None and threshold_val > 0 and current_val <= threshold_val:
            status = "danger"
        elif attr_id in CRITICAL_RAW_ATTR_IDS and raw_val > 0:
            status = "danger"
        elif attr_id in CAUTION_RAW_ATTR_IDS and raw_val > 0:
            status = "warning"
        elif attr_id in (190, 194):
            t_c = raw_val & 0xFF
            if 0 < t_c < 120:
                if t_c >= 60:
                    status = "danger"
                elif t_c >= 50:
                    status = "warning"

        attributes.append({
            "id": attr_id,
            "id_hex": f"{attr_id:02X}",
            "name": KNOWN_ATTRIBUTES.get(attr_id, f"Atributo Desconocido (0x{attr_id:02X})"),
            "current": current_val,
            "worst": worst_val,
            "threshold": threshold_val,
            "raw": raw_val,
            "raw_hex": f"{raw_val:012X}",
            "raw_display": _format_ata_raw_display(attr_id, raw_val),
            "status": status,
            "description": ATTRIBUTE_DESCRIPTIONS.get(attr_id, "Atributo SMART específico del fabricante."),
        })
    return attributes


# =============================================================================
# Respaldo opcional con smartctl (si existe en PATH o tools/)
# =============================================================================
def _find_smartctl():
    local = get_user_data_path(os.path.join("tools", "smartctl.exe"))
    if os.path.isfile(local):
        return local
    return shutil.which("smartctl")


def read_smartctl_json(disk_number):
    exe = _find_smartctl()
    if not exe:
        return None
    dev = f"/dev/pd{int(disk_number)}"
    for extra in ([], ["-d", "sat"]):
        try:
            proc = subprocess.run(
                [exe, "-a", "-j", *extra, dev],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=8,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if proc.stdout and proc.stdout.strip().startswith("{"):
                data = json.loads(proc.stdout)
                if data.get("ata_smart_attributes") or data.get("nvme_smart_health_information_log"):
                    return data
        except Exception:
            continue
    return None


# =============================================================================
# Motor de evaluación de salud estilo CrystalDiskInfo
# =============================================================================
def infer_ssd_health_percent(disk):
    """Infiere el porcentaje de vida útil restante (0-100%) siguiendo prioridad estilo CrystalDiskInfo."""
    if disk.get("health_percent") is not None:
        return disk["health_percent"]

    protocol = disk.get("smart_protocol", "none")
    attrs = disk.get("smart") or []
    is_ssd = str(disk.get("media") or "").upper() == "SSD"

    if protocol in ("ata", "smartctl_ata") and attrs:
        by_id = {a.get("id"): a for a in attrs}

        # 1. 0xE7 (231) SSD Life Left — ADATA, Kingston, Phison, SanDisk, Corsair, Intel
        if 231 in by_id:
            cur = by_id[231].get("current")
            if isinstance(cur, int) and 0 <= cur <= 100:
                return cur

        # 2. 0xA9 (169) Remain Life Percentage — Realtek, Maxio, ADATA SU630/SU650, Kingston A400
        if 169 in by_id:
            cur = by_id[169].get("current")
            if isinstance(cur, int) and 0 <= cur <= 100:
                return cur

        # 3. 0xCA (202) Percent Lifetime Used — Crucial / Micron (current = restante, raw = usado)
        if 202 in by_id and is_ssd:
            cur = by_id[202].get("current")
            if isinstance(cur, int) and 0 <= cur <= 100:
                return cur

        # 4. 0xE9 (233) Media Wearout Indicator — Intel, Samsung, Kingston (evitando NAND GB Written)
        if 233 in by_id and is_ssd:
            cur = by_id[233].get("current")
            raw = int(by_id[233].get("raw") or 0)
            if isinstance(cur, int) and 0 <= cur <= 100 and raw < 1000:
                return cur

        # 5. 0xAD (173) / 0xB1 (177) Wear Leveling Count — Samsung, WD, SanDisk
        for aid in (173, 177):
            if aid in by_id and is_ssd:
                cur = by_id[aid].get("current")
                if isinstance(cur, int) and 1 <= cur <= 100:
                    return cur

        # 6. 0xE8 (232) Available Reserved Space — current ES % de reserva disponible (100 = sano, NO invertir)
        if 232 in by_id and is_ssd:
            cur = by_id[232].get("current")
            if isinstance(cur, int) and 0 <= cur <= 100:
                return cur

    # Respaldo Windows StorageReliabilityCounter.Wear (solo cuando NO hubo tabla ATA detallada
    # o cuando el valor no contradice una tabla ATA 100% saludable)
    wear = disk.get("wear_percent")
    if wear is not None and protocol not in ("ata", "smartctl_ata"):
        try:
            w = int(wear)
            if 0 <= w <= 100:
                return max(0, min(100, 100 - w))
        except Exception:
            pass
    return None


def evaluate_disk_health(disk):
    """Calcula estado CrystalDiskInfo ('Bueno', 'Riesgo', 'Malo', 'Desconocido'), % salud y hallazgos."""
    attrs = disk.get("smart") or []
    protocol = disk.get("smart_protocol", "none")
    win_status = str(disk.get("status") or "Unknown")
    temp = disk.get("temp")
    predict_failure = bool(disk.get("predict_failure", False))
    findings = []

    health_pct = infer_ssd_health_percent(disk)

    state = "Bueno"
    bootstyle = "success"

    if not attrs and win_status in ("Unknown", "") and temp is None:
        return {
            "health_label": "Desconocido",
            "health_percent": health_pct,
            "bootstyle": "secondary",
            "findings": ["No hay telemetría SMART accesible para esta unidad."],
        }

    # Reglas de estado MALO (Crítico)
    if predict_failure:
        state = "Malo"
        bootstyle = "danger"
        findings.append("El disco reporta predicción inminente de fallo SMART (PredictFailure=True).")

    if win_status.lower() in ("unhealthy", "failed"):
        state = "Malo"
        bootstyle = "danger"
        findings.append(f"Windows reporta estado de salud crítico: {win_status}.")

    if protocol == "nvme":
        cw = int(disk.get("nvme_critical_warning") or 0)
        if cw > 0:
            state = "Malo"
            bootstyle = "danger"
            findings.append(f"Bandera Critical Warning NVMe activa (0x{cw:02X}).")
        me = int(disk.get("nvme_media_errors") or 0)
        if me > 0:
            state = "Malo"
            bootstyle = "danger"
            findings.append(f"Errores de integridad de medios NVMe detectados: {me:,}.")

    for attr in attrs:
        aid = attr.get("id")
        cur = attr.get("current")
        thr = attr.get("threshold")
        raw = int(attr.get("raw") or 0)
        aname = attr.get("name", f"ID {aid}")

        if thr is not None and thr > 0 and cur is not None and cur <= thr:
            state = "Malo"
            bootstyle = "danger"
            findings.append(f"Atributo {attr.get('id_hex', aid)} ({aname}) alcanzó o cayó bajo el umbral ({cur} <= {thr}).")
        elif protocol == "ata" and aid in CRITICAL_RAW_ATTR_IDS and raw > 0:
            state = "Malo"
            bootstyle = "danger"
            findings.append(f"{aname} ({attr.get('id_hex', aid)}): {raw:,} errores críticos.")
        elif protocol == "ata" and aid in CAUTION_RAW_ATTR_IDS and raw > 0:
            if state != "Malo":
                state = "Riesgo"
                bootstyle = "warning"
            findings.append(f"{aname} ({attr.get('id_hex', aid)}): {raw:,}.")

    if health_pct is not None:
        if health_pct <= 0:
            state = "Malo"
            bootstyle = "danger"
            findings.append("Vida útil estimada del SSD agotada (0% restante).")
        elif health_pct <= 10:
            if state != "Malo":
                state = "Riesgo"
                bootstyle = "warning"
            findings.append(f"Desgaste elevado del SSD ({health_pct}% de vida restante).")

    if temp is not None:
        if temp >= 65:
            if state != "Malo":
                state = "Riesgo"
                bootstyle = "warning"
            findings.append(f"Temperatura muy elevada: {temp} °C (riesgo de estrangulamiento térmico o daño).")
        elif temp >= 55:
            if state == "Bueno":
                state = "Riesgo"
                bootstyle = "warning"
            findings.append(f"Temperatura alta: {temp} °C (revisa ventilación).")

    if not attrs:
        if win_status == "Healthy":
            findings.append("Windows reporta unidad saludable, pero el controlador no expuso tabla SMART detallada.")
        else:
            state = "Desconocido"
            bootstyle = "secondary"
            findings.append("No se pudieron leer atributos SMART (verifica privilegios de Administrador).")

    if not findings and state == "Bueno":
        if health_pct is not None:
            findings.append(f"Unidad en buen estado físico ({health_pct}% vida restante, sin sectores críticos).")
        else:
            findings.append("Unidad en buen estado físico (sin errores críticos ni sectores reasignados).")

    return {
        "health_label": state,
        "health_percent": health_pct,
        "bootstyle": bootstyle,
        "findings": findings,
    }


# =============================================================================
# Recolección integral de discos (PowerShell + NVMe Nativo + WMI ATA)
# =============================================================================
def _run_ps_json(ps_script, timeout=12):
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
            return []
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return [parsed]
        return parsed if isinstance(parsed, list) else []
    except Exception:
        return []


def _match_wmi_entry(name, entries):
    clean_name = re.sub(r"[^A-Z0-9]", "", (name or "").upper())
    n_parts = (name or "").upper().replace("-", " ").split()
    for entry in entries:
        inst = str(entry.get("InstanceName") or "")
        clean_inst = re.sub(r"[^A-Z0-9]", "", inst.upper())
        if len(clean_name) > 5 and clean_name[:max(5, int(len(clean_name) / 1.5))] in clean_inst:
            return entry
        matches = sum(1 for p in n_parts if len(p) > 3 and p in inst.upper())
        if (len(n_parts) == 1 and matches == 1) or (len(n_parts) > 1 and matches >= 2):
            return entry
    return None


def collect_all_disks_smart(disk_filter=None):
    """Recolecta metadatos completos + SMART NVMe/ATA/ReliabilityCounter de todos los discos físicos."""
    ps_phys = (
        "$disks = Get-PhysicalDisk | Select-Object DeviceId, FriendlyName, MediaType, BusType, "
        "HealthStatus, OperationalStatus, Size, FirmwareVersion, SerialNumber, SpindleSpeed; "
        "$parts = Get-Partition -ErrorAction SilentlyContinue | Where-Object { $_.DriveLetter } | "
        "Select-Object DiskNumber, DriveLetter; "
        "$gd = Get-Disk -ErrorAction SilentlyContinue | Select-Object Number, PartitionStyle; "
        "$res = foreach($d in $disks){ "
        "  $num = [string]$d.DeviceId; "
        "  $lets = @($parts | Where-Object { [string]$_.DiskNumber -eq $num } | ForEach-Object { ([string]$_.DriveLetter) + ':' }); "
        "  $style = ($gd | Where-Object { [string]$_.Number -eq $num } | Select-Object -First 1).PartitionStyle; "
        "  [PSCustomObject]@{ "
        "    DeviceId=$num; FriendlyName=$d.FriendlyName; MediaType=[string]$d.MediaType; "
        "    BusType=[string]$d.BusType; HealthStatus=[string]$d.HealthStatus; "
        "    OperationalStatus=[string]$d.OperationalStatus; Size=$d.Size; "
        "    FirmwareVersion=$d.FirmwareVersion; SerialNumber=$d.SerialNumber; "
        "    SpindleSpeed=$d.SpindleSpeed; PartitionStyle=[string]$style; Letters=$lets "
        "  } "
        "}; "
        "$res | ConvertTo-Json -Depth 4 -Compress"
    )
    phys_data = _run_ps_json(ps_phys, timeout=15)

    ps_rel = (
        "Get-PhysicalDisk | ForEach-Object { "
        "  $r = $_ | Get-StorageReliabilityCounter -ErrorAction SilentlyContinue; "
        "  if($r){ [PSCustomObject]@{ "
        "    DeviceId=[string]$_.DeviceId; Temperature=$r.Temperature; TemperatureMax=$r.TemperatureMax; "
        "    PowerOnHours=$r.PowerOnHours; ReadErrorsTotal=$r.ReadErrorsTotal; "
        "    ReadErrorsUncorrected=$r.ReadErrorsUncorrected; WriteErrorsTotal=$r.WriteErrorsTotal; "
        "    Wear=$r.Wear; StartStopCycleCount=$r.StartStopCycleCount "
        "  } } "
        "} | ConvertTo-Json -Depth 3 -Compress"
    )
    rel_data = _run_ps_json(ps_rel, timeout=15)

    ps_ata = (
        "Get-CimInstance -Namespace root\\wmi -ClassName MSStorageDriver_ATAPISmartData -ErrorAction SilentlyContinue | "
        "Select-Object InstanceName, VendorSpecific | ConvertTo-Json -Depth 3 -Compress"
    )
    ata_raw = _run_ps_json(ps_ata, timeout=12)

    ps_thr = (
        "Get-CimInstance -Namespace root\\wmi -ClassName MSStorageDriver_FailurePredictThresholds -ErrorAction SilentlyContinue | "
        "Select-Object InstanceName, VendorSpecific | ConvertTo-Json -Depth 3 -Compress"
    )
    thr_raw = _run_ps_json(ps_thr, timeout=12)

    ps_stat = (
        "Get-CimInstance -Namespace root\\wmi -ClassName MSStorageDriver_FailurePredictStatus -ErrorAction SilentlyContinue | "
        "Select-Object InstanceName, PredictFailure | ConvertTo-Json -Depth 3 -Compress"
    )
    stat_raw = _run_ps_json(ps_stat, timeout=12)

    disks_info = []
    for phys in phys_data:
        dev_id = str(phys.get("DeviceId", "")).strip()
        if disk_filter is not None and dev_id != str(disk_filter):
            continue

        name = str(phys.get("FriendlyName") or "Disco Desconocido").strip()
        media = str(phys.get("MediaType") or "Unspecified").strip()
        bus = str(phys.get("BusType") or "Unknown").strip()
        status = str(phys.get("HealthStatus") or "Unknown").strip()
        op_status = str(phys.get("OperationalStatus") or "OK").strip()
        size_bytes = int(phys.get("Size") or 0)
        firmware = str(phys.get("FirmwareVersion") or "N/A").strip()
        serial = str(phys.get("SerialNumber") or "N/A").strip()
        spindle = phys.get("SpindleSpeed")
        part_style = str(phys.get("PartitionStyle") or "N/A").strip()
        letters = phys.get("Letters") or []
        if isinstance(letters, str):
            letters = [letters]
        letters = sorted(set(str(x).strip() for x in letters if x))

        disk_rel = next((r for r in rel_data if str(r.get("DeviceId", "")).strip() == dev_id), None)

        parsed_attrs = []
        smart_protocol = "none"
        temp = None
        power_on_hours = None
        power_cycles = None
        bytes_read = None
        bytes_written = None
        health_percent = None
        nvme_cw = 0
        nvme_me = 0
        predict_failure = False

        # 1) Intento NVMe nativo vía Win32 IOCTL (prioritario para bus NVMe)
        nvme_parsed = None
        if dev_id.isdigit() and (bus.upper() == "NVME" or "NVME" in name.upper()):
            nvme_parsed = read_nvme_smart_log(int(dev_id))

        if nvme_parsed:
            smart_protocol = "nvme"
            parsed_attrs = nvme_parsed["attributes"]
            temp = nvme_parsed["temperature_c"]
            power_on_hours = nvme_parsed["power_on_hours"]
            power_cycles = nvme_parsed["power_cycles"]
            bytes_read = nvme_parsed["bytes_read"]
            bytes_written = nvme_parsed["bytes_written"]
            health_percent = nvme_parsed["health_percent"]
            nvme_cw = nvme_parsed["critical_warning"]
            nvme_me = nvme_parsed["media_errors"]
        else:
            # 2) Intento ATA/SATA WMI + Thresholds + PredictFailure
            matching_ata = _match_wmi_entry(name, ata_raw)
            matching_thr = _match_wmi_entry(name, thr_raw)
            matching_stat = _match_wmi_entry(name, stat_raw)
            if matching_stat and matching_stat.get("PredictFailure"):
                predict_failure = True

            if matching_ata and matching_ata.get("VendorSpecific"):
                smart_protocol = "ata"
                thr_vec = matching_thr.get("VendorSpecific") if matching_thr else None
                parsed_attrs = parse_smart_data(matching_ata["VendorSpecific"], thr_vec)
                for a in parsed_attrs:
                    if a["id"] in (194, 190) and temp is None:
                        t_val = a["raw"] & 0xFF
                        if 0 < t_val < 120:
                            temp = t_val
                    elif a["id"] == 9 and power_on_hours is None:
                        power_on_hours = a["raw"] & 0xFFFFFFFF
                    elif a["id"] == 12 and power_cycles is None:
                        power_cycles = a["raw"] & 0xFFFFFFFF

        # 3) Respaldo / complemento con Get-StorageReliabilityCounter
        wear_pct = None
        if disk_rel:
            wear_pct = disk_rel.get("Wear")
            if temp is None and disk_rel.get("Temperature") is not None:
                t_r = int(disk_rel["Temperature"])
                if 0 < t_r < 120:
                    temp = t_r
            if power_on_hours is None and disk_rel.get("PowerOnHours") is not None:
                power_on_hours = int(disk_rel["PowerOnHours"])
            if power_cycles is None and disk_rel.get("StartStopCycleCount") is not None:
                power_cycles = int(disk_rel["StartStopCycleCount"])

            if not parsed_attrs:
                smart_protocol = "reliability"
                fallback_specs = [
                    (9, "Horas de Encendido", disk_rel.get("PowerOnHours"), format_hours_human(disk_rel.get("PowerOnHours"))),
                    (194, "Temperatura (°C)", disk_rel.get("Temperature"), f"{disk_rel.get('Temperature')} °C"),
                    (232, "Desgaste del Disco (Wear %)", disk_rel.get("Wear"), f"{disk_rel.get('Wear')} %"),
                    (1, "Errores de Lectura Totales", disk_rel.get("ReadErrorsTotal"), f"{disk_rel.get('ReadErrorsTotal')}"),
                    (187, "Errores de Lectura Incorregibles", disk_rel.get("ReadErrorsUncorrected"), f"{disk_rel.get('ReadErrorsUncorrected')}"),
                    (200, "Errores de Escritura Totales", disk_rel.get("WriteErrorsTotal"), f"{disk_rel.get('WriteErrorsTotal')}"),
                ]
                for fid, fname, fval, fdisp in fallback_specs:
                    if fval is not None:
                        ival = int(fval)
                        parsed_attrs.append({
                            "id": fid,
                            "id_hex": f"{fid:02X}",
                            "name": fname,
                            "current": max(0, 100 - ival) if fid == 232 else 100,
                            "worst": 100,
                            "threshold": None,
                            "raw": ival,
                            "raw_hex": f"{ival:012X}",
                            "raw_display": fdisp,
                            "status": "danger" if (fid == 187 and ival > 0) else "ok",
                            "description": ATTRIBUTE_DESCRIPTIONS.get(fid, "Contador de fiabilidad reportado por Windows Storage."),
                        })

        # 4) Respaldo opcional con smartctl.exe (p. ej. discos USB con puente SAT)
        if not parsed_attrs and dev_id.isdigit():
            sc_data = read_smartctl_json(int(dev_id))
            if sc_data:
                ata_tbl = (sc_data.get("ata_smart_attributes") or {}).get("table") or []
                if ata_tbl:
                    smart_protocol = "smartctl_ata"
                    for item in ata_tbl:
                        aid = int(item.get("id", 0))
                        cur = item.get("value")
                        wor = item.get("worst")
                        thr = item.get("thresh")
                        rval = int((item.get("raw") or {}).get("value") or 0)
                        st = "danger" if (thr and cur is not None and cur <= thr) else ("warning" if aid in CAUTION_RAW_ATTR_IDS and rval > 0 else "ok")
                        parsed_attrs.append({
                            "id": aid,
                            "id_hex": f"{aid:02X}",
                            "name": KNOWN_ATTRIBUTES.get(aid, item.get("name", f"ID {aid}")),
                            "current": cur,
                            "worst": wor,
                            "threshold": thr,
                            "raw": rval,
                            "raw_hex": f"{rval & ((1 << 48) - 1):012X}",
                            "raw_display": _format_ata_raw_display(aid, rval),
                            "status": st,
                            "description": ATTRIBUTE_DESCRIPTIONS.get(aid, "Atributo leído vía smartctl."),
                        })
                    if temp is None:
                        t_sc = (sc_data.get("temperature") or {}).get("current")
                        if isinstance(t_sc, int):
                            temp = t_sc

        parsed_attrs.sort(key=lambda x: x["id"])

        disk_record = {
            "device_id": dev_id,
            "name": name,
            "media": media,
            "bus": bus,
            "status": status,
            "operational_status": op_status,
            "size_bytes": size_bytes,
            "size_human": format_bytes_human(size_bytes),
            "firmware": firmware,
            "serial": serial,
            "spindle_speed": spindle,
            "partition_style": part_style,
            "letters": letters,
            "temp": temp,
            "power_on_hours": power_on_hours,
            "power_cycles": power_cycles,
            "bytes_read": bytes_read,
            "bytes_written": bytes_written,
            "wear_percent": wear_pct,
            "health_percent": health_percent,
            "predict_failure": predict_failure,
            "nvme_critical_warning": nvme_cw,
            "nvme_media_errors": nvme_me,
            "smart_protocol": smart_protocol,
            "smart": parsed_attrs,
        }
        health_eval = evaluate_disk_health(disk_record)
        disk_record.update(health_eval)
        disks_info.append(disk_record)

    disks_info.sort(key=lambda d: int(d["device_id"]) if str(d["device_id"]).isdigit() else 999)
    return disks_info


def _format_media_type(media, spindle_speed):
    media_str = str(media or "N/A").strip()
    if media_str.upper() == "SSD":
        return "SSD"
    try:
        rpm = int(spindle_speed)
        if 1000 <= rpm <= 25000:
            return f"{media_str} ({rpm} RPM)" if media_str and media_str != "Unspecified" else f"{rpm} RPM"
    except Exception:
        pass
    return media_str or "N/A"


def format_smart_text_report(disks_info, mask_serial=False):
    """Genera un reporte estructurado en texto plano (ideal para consola, portapapeles, HTML e IA)."""
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "=" * 78,
        "ESTADO DE SALUD SMART AVANZADO (ESTILO CRYSTALDISKINFO) - GUI CMD ADVANCE",
        f"Fecha: {now_str} | Unidades detectadas: {len(disks_info)}",
        "=" * 78,
        "",
    ]
    if not disks_info:
        lines.append("[AVISO] No se detectaron discos o no hay permisos suficientes (ejecuta como Administrador).")
        return "\n".join(lines)

    for d in disks_info:
        pct_str = f" {d['health_percent']}%" if d.get("health_percent") is not None else ""
        letters_str = ", ".join(d.get("letters") or []) or "Sin letra"
        temp_str = f"{d['temp']} °C" if d.get("temp") is not None else "N/A"
        serial_str = "****-OCULTO-****" if mask_serial else d.get("serial", "N/A")
        rpm_str = _format_media_type(d.get("media"), d.get("spindle_speed"))

        lines.append(f"[DISCO {d['device_id']}] {d['name']}  ({d['size_human']} | {d['bus']} | {letters_str})")
        lines.append("-" * 78)
        lines.append(f"  Salud       : {d['health_label']}{pct_str} (Windows: {d['status']})")
        lines.append(f"  Temperatura : {temp_str} | Motor SMART: {d['smart_protocol'].upper()}")
        lines.append(f"  Firmware    : {d['firmware']} | Serie: {serial_str}")
        lines.append(f"  Tipo / Bus  : {rpm_str} / {d['bus']} | Esquema: {d['partition_style']}")
        lines.append(f"  Uso         : Encendido {format_hours_human(d.get('power_on_hours'))} | Ciclos: {d.get('power_cycles') if d.get('power_cycles') is not None else 'N/A'}")
        if d.get("bytes_read") is not None or d.get("bytes_written") is not None:
            lines.append(
                f"  Transferido : Lecturas {format_bytes_human(d.get('bytes_read'))} | "
                f"Escrituras (TBW) {format_bytes_human(d.get('bytes_written'))}"
            )
        for finding in d.get("findings") or []:
            lines.append(f"  Diagnóstico : {finding}")

        attrs = d.get("smart") or []
        if attrs:
            lines.append("")
            lines.append(f"  {'EST':<8} {'ID':<4} {'ATRIBUTO':<38} {'ACT':>4} {'PEOR':>4} {'UMB':>4} {'VALOR CRUDO':>16}")
            lines.append("  " + "-" * 82)
            for a in attrs:
                st_map = {"ok": "[OK]", "warning": "[AVISO]", "danger": "[PELIG]"}
                st = st_map.get(a.get("status", "ok"), "[OK]")
                cur = "--" if a.get("current") is None else str(a["current"])
                wor = "--" if a.get("worst") is None else str(a["worst"])
                thr = "--" if a.get("threshold") is None else str(a["threshold"])
                lines.append(
                    f"  {st:<8} {a['id_hex']:<4} {a['name'][:38]:<38} {cur:>4} {wor:>4} {thr:>4} {a['raw_display'][:16]:>16}"
                )
        else:
            lines.append("  [AVISO] Tabla de atributos SMART no disponible para esta unidad.")
        lines.append("")

    return "\n".join(lines)


# =============================================================================
# Interfaz Gráfica Estilo CrystalDiskInfo (Pulse UI / ttkbootstrap)
# =============================================================================
class SmartInfoApp(tb.Window):
    def __init__(self, auto_scan=True):
        theme = ui_theme.get_saved_theme()
        super().__init__(themename=theme)
        self.title("Estado de Salud SMART Avanzado — CrystalDisk View")
        center_window(self, 1080, 740)
        self.minsize(920, 620)
        ui_theme.apply_window_chrome(self, theme)

        self._disks_info = []
        self._selected_index = 0
        self._raw_format = tk.StringVar(value="dec")  # "dec" o "hex"
        self._hide_serial = tk.BooleanVar(value=False)
        self._auto_refresh_var = tk.StringVar(value="Off")
        self._auto_refresh_job = None
        self._drive_buttons = []

        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_toolbar()
        self._build_admin_banner()
        self._build_drive_strip()
        self._build_main_panel()
        self._build_footer()

        self.bind("<F5>", lambda _e: self.analyze())
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        if auto_scan:
            self.after(150, self.analyze)

    def _build_toolbar(self):
        bar = tb.Frame(self, padding=(14, 10, 14, 6))
        bar.grid(row=0, column=0, sticky="ew")

        self._icon_refresh = ui_theme.get_bootstrap_icon("refresh", size=14, color="#FFFFFF", master=self)
        self.btn_refresh = tb.Button(
            bar, text=" Analizar (F5)", image=self._icon_refresh, compound="left",
            command=self.analyze, bootstyle="success",
        )
        self.btn_refresh.pack(side="left", padx=(0, 8))

        tb.Label(bar, text="Auto-refresco:", font=("Segoe UI", 9)).pack(side="left", padx=(4, 4))
        cb_ref = tb.Combobox(
            bar, textvariable=self._auto_refresh_var, values=["Off", "30s", "60s"],
            width=6, state="readonly",
        )
        cb_ref.pack(side="left", padx=(0, 10))
        cb_ref.bind("<<ComboboxSelected>>", lambda _e: self._schedule_auto_refresh())

        self.btn_raw_fmt = tb.Button(
            bar, text="Raw: Legible (Dec)", command=self._toggle_raw_format, bootstyle="secondary-outline",
        )
        self.btn_raw_fmt.pack(side="left", padx=(0, 8))

        self.lbl_status = tb.Label(bar, text="Listo para analizar discos...", font=("Segoe UI", 9))
        self.lbl_status.pack(side="left", padx=8)

        # Acciones derechas
        self._icon_ai = ui_theme.get_bootstrap_icon("ai", size=14, color="#FFFFFF", master=self)
        self.btn_ai_smart = tb.Button(
            bar, text=" IA SMART", image=self._icon_ai, compound="left",
            command=self.interpret_with_ai, bootstyle="info", state="disabled",
        )
        self.btn_ai_smart.pack(side="right", padx=(6, 0))

        self._icon_table = ui_theme.get_bootstrap_icon("table", size=14, color="#FFFFFF", master=self)
        self.btn_export = tb.Button(
            bar, text=" Exportar HTML", image=self._icon_table, compound="left",
            command=self.export_html_report, bootstyle="primary", state="disabled",
        )
        self.btn_export.pack(side="right", padx=(6, 0))

        self._icon_copy = ui_theme.get_bootstrap_icon("copy", size=14, color="#FFFFFF", master=self)
        self.btn_copy = tb.Button(
            bar, text=" Copiar", image=self._icon_copy, compound="left",
            command=self.copy_summary, bootstyle="secondary", state="disabled",
        )
        self.btn_copy.pack(side="right")

    def _build_admin_banner(self):
        self.admin_banner = tb.Frame(self, padding=(14, 0, 14, 4))
        self.admin_banner.grid(row=1, column=0, sticky="ew")
        if not is_admin():
            lbl = tb.Label(
                self.admin_banner,
                text="AVISO: Ejecutando sin privilegios de Administrador. La lectura NVMe/ATA SMART detallada requiere ejecutar la app como Administrador.",
                bootstyle="inverse-warning",
                padding=(10, 6),
                font=("Segoe UI", 9, "bold"),
            )
            lbl.pack(fill="x")

    def _build_drive_strip(self):
        self.drive_strip = tb.Frame(self, padding=(14, 4, 14, 6))
        self.drive_strip.grid(row=2, column=0, sticky="ew")

    def _build_main_panel(self):
        container = tb.Frame(self, padding=(14, 4, 14, 6))
        container.grid(row=3, column=0, sticky="nsew")
        container.grid_rowconfigure(1, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # Cabecera CrystalDiskInfo: badges izquierda + ficha técnica derecha
        hero = tb.Labelframe(container, text=" Información de la Unidad ", padding=10, bootstyle="primary")
        hero.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        hero.grid_columnconfigure(2, weight=1)
        self.hero_frame = hero

        # Badge 1: Estado de Salud
        health_box = tb.Frame(hero, padding=(8, 4))
        health_box.grid(row=0, column=0, sticky="ns", padx=(0, 10))
        tb.Label(health_box, text="Estado de Salud", font=("Segoe UI", 9, "bold")).pack(anchor="center")
        self.lbl_health_badge = tb.Label(
            health_box, text="--", font=("Segoe UI", 16, "bold"),
            bootstyle="inverse-secondary", width=13, anchor="center", padding=(10, 8),
        )
        self.lbl_health_badge.pack(pady=(4, 4))
        self.pb_health = tb.Progressbar(health_box, maximum=100, value=0, length=150, bootstyle="success")
        self.pb_health.pack(fill="x")

        # Badge 2: Temperatura
        temp_box = tb.Frame(hero, padding=(8, 4))
        temp_box.grid(row=0, column=1, sticky="ns", padx=(0, 14))
        tb.Label(temp_box, text="Temperatura", font=("Segoe UI", 9, "bold")).pack(anchor="center")
        self.lbl_temp_badge = tb.Label(
            temp_box, text="-- °C", font=("Segoe UI", 16, "bold"),
            bootstyle="inverse-secondary", width=9, anchor="center", padding=(10, 8),
        )
        self.lbl_temp_badge.pack(pady=(4, 4))
        self.lbl_protocol = tb.Label(temp_box, text="Motor: --", font=("Segoe UI", 8), bootstyle="secondary")
        self.lbl_protocol.pack()

        # Ficha técnica (2 columnas)
        specs = tb.Frame(hero)
        specs.grid(row=0, column=2, sticky="nsew")
        specs.grid_columnconfigure(1, weight=1)
        specs.grid_columnconfigure(3, weight=1)

        self._spec_labels = {}
        spec_fields = [
            ("model", "Modelo:", 0, 0),
            ("letters", "Unidades:", 0, 2),
            ("firmware", "Firmware:", 1, 0),
            ("capacity", "Capacidad:", 1, 2),
            ("serial", "N.º Serie:", 2, 0),
            ("interface", "Interfaz / Tipo:", 2, 2),
            ("hours", "Horas Encendido:", 3, 0),
            ("cycles", "Veces Encendido:", 3, 2),
            ("reads", "Total Lecturas:", 4, 0),
            ("writes", "Total Escrituras:", 4, 2),
        ]
        for key, caption, r, c in spec_fields:
            tb.Label(specs, text=caption, font=("Segoe UI", 9, "bold")).grid(row=r, column=c, sticky="w", padx=(0, 6), pady=2)
            val_lbl = tb.Label(specs, text="--", font=("Segoe UI", 9))
            val_lbl.grid(row=r, column=c + 1, sticky="w", padx=(0, 14), pady=2)
            self._spec_labels[key] = val_lbl

        self.btn_mask_serial = tb.Checkbutton(
            specs, text="Ocultar Serie", variable=self._hide_serial,
            command=self._refresh_selected_disk_view, bootstyle="round-toggle",
        )
        self.btn_mask_serial.grid(row=5, column=0, columnspan=2, sticky="w", pady=(4, 0))

        self.lbl_finding = tb.Label(specs, text="", font=("Segoe UI", 9, "italic"), bootstyle="info")
        self.lbl_finding.grid(row=5, column=2, columnspan=2, sticky="w", pady=(4, 0))

        # Tabla SMART
        table_frame = tb.Frame(container)
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        cols = ("estado", "id", "atributo", "actual", "peor", "umbral", "crudo")
        self.tree = tb.Treeview(table_frame, columns=cols, show="headings", bootstyle="primary")
        self.tree.heading("estado", text="Estado")
        self.tree.heading("id", text="ID")
        self.tree.heading("atributo", text="Nombre del Atributo SMART")
        self.tree.heading("actual", text="Actual")
        self.tree.heading("peor", text="Peor")
        self.tree.heading("umbral", text="Umbral")
        self.tree.heading("crudo", text="Valor Crudo")

        self.tree.column("estado", width=78, anchor="center")
        self.tree.column("id", width=54, anchor="center")
        self.tree.column("atributo", width=360, anchor="w")
        self.tree.column("actual", width=74, anchor="center")
        self.tree.column("peor", width=74, anchor="center")
        self.tree.column("umbral", width=74, anchor="center")
        self.tree.column("crudo", width=210, anchor="e")

        self.tree.tag_configure("ok", foreground="#34B86B" if ui_theme.is_dark_theme() else "#148F47")
        self.tree.tag_configure("warning", foreground="#FBBF24" if ui_theme.is_dark_theme() else "#B45309")
        self.tree.tag_configure("danger", foreground="#F87171" if ui_theme.is_dark_theme() else "#C93030")

        yscroll = tb.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=yscroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        self.tree.bind("<<TreeviewSelect>>", self._on_attr_select)

    def _build_footer(self):
        foot = tb.Frame(self, padding=(14, 4, 14, 10))
        foot.grid(row=4, column=0, sticky="ew")
        self.lbl_attr_hint = tb.Label(
            foot,
            text="Selecciona cualquier atributo SMART de la tabla para ver su explicación técnica.",
            font=("Segoe UI", 9),
            bootstyle="secondary",
        )
        self.lbl_attr_hint.pack(side="left", fill="x", expand=True)

    def _toggle_raw_format(self):
        if self._raw_format.get() == "dec":
            self._raw_format.set("hex")
            self.btn_raw_fmt.configure(text="Raw: Hex (12d)")
        else:
            self._raw_format.set("dec")
            self.btn_raw_fmt.configure(text="Raw: Legible (Dec)")
        self._refresh_selected_disk_view()

    def _schedule_auto_refresh(self):
        if self._auto_refresh_job is not None:
            try:
                self.after_cancel(self._auto_refresh_job)
            except Exception:
                pass
            self._auto_refresh_job = None
        val = self._auto_refresh_var.get()
        if val == "30s":
            self._auto_refresh_job = self.after(30000, self._auto_refresh_tick)
        elif val == "60s":
            self._auto_refresh_job = self.after(60000, self._auto_refresh_tick)

    def _auto_refresh_tick(self):
        self._auto_refresh_job = None
        self.analyze()
        self._schedule_auto_refresh()

    def analyze(self):
        self.lbl_status.configure(text="Leyendo telemetría NVMe / SATA / WMI...")
        self.btn_refresh.configure(state="disabled")

        def _worker():
            disks = collect_all_disks_smart()
            try:
                self.after(0, self.done, disks)
            except Exception:
                pass

        threading.Thread(target=_worker, daemon=True).start()

    def done(self, disks_info):
        self.btn_refresh.configure(state="normal")
        self._disks_info = disks_info or []
        if not self._disks_info:
            self.btn_ai_smart.configure(state="disabled")
            self.btn_export.configure(state="disabled")
            self.btn_copy.configure(state="disabled")
            self.lbl_status.configure(text="No se detectaron discos. Ejecuta como Administrador.")
            return

        self.btn_ai_smart.configure(state="normal")
        self.btn_export.configure(state="normal")
        self.btn_copy.configure(state="normal")
        now_t = datetime.datetime.now().strftime("%H:%M:%S")
        self.lbl_status.configure(text=f"{len(self._disks_info)} unidades analizadas ({now_t}).")

        if self._selected_index >= len(self._disks_info):
            self._selected_index = 0

        self._rebuild_drive_strip()
        self._refresh_selected_disk_view()

    def _rebuild_drive_strip(self):
        for w in self.drive_strip.winfo_children():
            w.destroy()
        self._drive_buttons.clear()

        for idx, d in enumerate(self._disks_info):
            pct = f" {d['health_percent']}%" if d.get("health_percent") is not None else ""
            temp_s = f"{d['temp']}°C" if d.get("temp") is not None else "--°C"
            let_s = "/".join(d.get("letters") or []) or f"Disco {d['device_id']}"
            short_name = d["name"][:20]
            label = f"{d['health_label']}{pct} | {temp_s}\n{let_s} — {short_name}"
            style = d.get("bootstyle", "secondary")
            if idx != self._selected_index:
                style = f"{style}-outline"
            btn = tb.Button(
                self.drive_strip,
                text=label,
                bootstyle=style,
                command=lambda i=idx: self._select_disk(i),
                padding=(10, 6),
            )
            btn.pack(side="left", padx=(0, 8))
            self._drive_buttons.append(btn)

    def _select_disk(self, idx):
        self._selected_index = idx
        self._rebuild_drive_strip()
        self._refresh_selected_disk_view()

    def _refresh_selected_disk_view(self):
        if not self._disks_info:
            return
        d = self._disks_info[self._selected_index]

        # Badges
        pct = d.get("health_percent")
        health_txt = f"{d['health_label']}\n{pct}%" if pct is not None else d["health_label"]
        bstyle = d.get("bootstyle", "secondary")
        self.hero_frame.configure(bootstyle=bstyle)
        self.lbl_health_badge.configure(text=health_txt, bootstyle=f"inverse-{bstyle}")
        self.pb_health.configure(value=pct if pct is not None else (100 if d["health_label"] == "Bueno" else 0), bootstyle=bstyle)

        temp = d.get("temp")
        if temp is not None:
            t_style = "danger" if temp >= 60 else ("warning" if temp >= 48 else "info")
            self.lbl_temp_badge.configure(text=f"{temp} °C", bootstyle=f"inverse-{t_style}")
        else:
            self.lbl_temp_badge.configure(text="N/A", bootstyle="inverse-secondary")

        proto_map = {
            "nvme": "NVMe Nativo (IOCTL)",
            "ata": "ATA/SATA (WMI)",
            "reliability": "Windows Storage",
            "smartctl_ata": "smartctl (SAT)",
            "none": "Sin acceso SMART",
        }
        self.lbl_protocol.configure(text=f"Motor: {proto_map.get(d.get('smart_protocol'), 'N/A')}")

        # Ficha técnica
        letters_str = ", ".join(d.get("letters") or []) or "Sin letra asignada"
        serial_str = "****-OCULTO-****" if self._hide_serial.get() else d.get("serial", "N/A")
        rpm_str = _format_media_type(d.get("media"), d.get("spindle_speed"))

        self._spec_labels["model"].configure(text=d["name"])
        self._spec_labels["letters"].configure(text=f"{letters_str} (Disco {d['device_id']})")
        self._spec_labels["firmware"].configure(text=d.get("firmware", "N/A"))
        self._spec_labels["capacity"].configure(text=f"{d['size_human']} ({d.get('partition_style', 'N/A')})")
        self._spec_labels["serial"].configure(text=serial_str)
        self._spec_labels["interface"].configure(text=f"{d.get('bus', 'N/A')} / {rpm_str}")
        self._spec_labels["hours"].configure(text=format_hours_human(d.get("power_on_hours")))
        self._spec_labels["cycles"].configure(text=f"{d['power_cycles']:,}" if d.get("power_cycles") is not None else "N/A")
        self._spec_labels["reads"].configure(text=format_bytes_human(d["bytes_read"]) if d.get("bytes_read") is not None else "N/A")
        self._spec_labels["writes"].configure(text=format_bytes_human(d["bytes_written"]) if d.get("bytes_written") is not None else "N/A")

        findings = d.get("findings") or []
        self.lbl_finding.configure(text=findings[0] if findings else "", bootstyle=bstyle)

        # Tabla de atributos
        for item in self.tree.get_children():
            self.tree.delete(item)

        use_hex = self._raw_format.get() == "hex"
        st_labels = {"ok": "[OK]", "warning": "[AVISO]", "danger": "[PELIGRO]"}
        for idx, a in enumerate(d.get("smart") or []):
            st = a.get("status", "ok")
            cur = "--" if a.get("current") is None else str(a["current"])
            wor = "--" if a.get("worst") is None else str(a["worst"])
            thr = "--" if a.get("threshold") is None else str(a["threshold"])
            raw_txt = a.get("raw_hex", str(a.get("raw", ""))) if use_hex else a.get("raw_display", str(a.get("raw", "")))
            self.tree.insert(
                "", "end", iid=str(idx),
                values=(st_labels.get(st, "[OK]"), a["id_hex"], a["name"], cur, wor, thr, raw_txt),
                tags=(st,),
            )

        if not d.get("smart"):
            self.lbl_attr_hint.configure(
                text="Esta unidad no expuso tabla SMART detallada. Verifica privilegios de Administrador o puente USB."
            )
        else:
            self.lbl_attr_hint.configure(
                text="Selecciona cualquier atributo SMART de la tabla para ver su explicación técnica."
            )

    def _on_attr_select(self, _event=None):
        sel = self.tree.selection()
        if not sel or not self._disks_info:
            return
        try:
            attr_idx = int(sel[0])
            attrs = self._disks_info[self._selected_index].get("smart") or []
            if 0 <= attr_idx < len(attrs):
                a = attrs[attr_idx]
                self.lbl_attr_hint.configure(
                    text=f"ID {a['id_hex']} ({a['name']}): {a.get('description', '')} | Hex: {a.get('raw_hex', '')}"
                )
        except Exception:
            pass

    def copy_summary(self):
        if not self._disks_info:
            return
        report = format_smart_text_report(self._disks_info, mask_serial=self._hide_serial.get())
        try:
            self.clipboard_clear()
            self.clipboard_append(report)
            self.lbl_status.configure(text="Resumen SMART copiado al portapapeles.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo copiar al portapapeles: {e}", parent=self)

    def export_html_report(self):
        if not self._disks_info:
            return
        try:
            from functions.report_generator import generate_html_report
            text_report = format_smart_text_report(self._disks_info, mask_serial=self._hide_serial.get())
            html_doc = generate_html_report(
                text_report,
                title="Estado de Salud SMART Avanzado",
                command="__INTERNAL__ --run-smart-info",
                category="Almacenamiento: Diagnóstico y Salud",
            )
            reports_dir = get_user_data_path("reports")
            os.makedirs(reports_dir, exist_ok=True)
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            out_path = os.path.join(reports_dir, f"smart_report_{ts}.html")
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(html_doc)
            self.lbl_status.configure(text=f"Reporte exportado: {out_path}")
            if os.name == "nt":
                os.startfile(out_path)
        except Exception as e:
            messagebox.showerror("Error al Exportar", str(e), parent=self)

    def interpret_with_ai(self):
        if not self._disks_info:
            return
        report = format_smart_text_report(self._disks_info, mask_serial=self._hide_serial.get())
        from functions.interpreter_addon import InterpreterApp
        InterpreterApp(self, initial_text=report, domain="storage")

    def _on_close(self):
        if self._auto_refresh_job is not None:
            try:
                self.after_cancel(self._auto_refresh_job)
            except Exception:
                pass
        self.destroy()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Estado de Salud SMART Avanzado (estilo CrystalDiskInfo)")
    parser.add_argument("--gui", action="store_true", help="Abrir visor visual estilo CrystalDiskInfo (por defecto)")
    parser.add_argument("--cli", action="store_true", help="Ejecutar auditoría SMART en consola (solo lectura)")
    parser.add_argument("--disk", default=None, help="Filtrar por número de disco físico (ej. 0)")
    args, _ = parser.parse_known_args(argv)

    if args.cli:
        if not is_admin():
            safe_print("[AVISO] Ejecutando sin privilegios de Administrador; los atributos SMART NVMe/ATA pueden estar restringidos.")
        disks = collect_all_disks_smart(disk_filter=args.disk)
        safe_print(format_smart_text_report(disks))
        return 0

    app = SmartInfoApp(auto_scan=True)
    app.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
