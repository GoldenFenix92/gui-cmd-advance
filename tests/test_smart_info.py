import struct
import unittest

from functions import report_generator, smart_info


def _build_nvme_log(
    critical_warning=0,
    temp_c=38,
    avail_spare=100,
    avail_spare_thresh=10,
    pct_used=2,
    units_read=2000000,
    units_written=4000000,
    power_cycles=145,
    power_on_hours=1234,
    unsafe_shutdowns=5,
    media_errors=0,
    err_log_entries=0,
):
    buf = bytearray(512)
    buf[0] = critical_warning
    struct.pack_into("<H", buf, 1, temp_c + 273)
    buf[3] = avail_spare
    buf[4] = avail_spare_thresh
    buf[5] = pct_used
    struct.pack_into("<QQ", buf, 32, units_read, 0)
    struct.pack_into("<QQ", buf, 48, units_written, 0)
    struct.pack_into("<QQ", buf, 112, power_cycles, 0)
    struct.pack_into("<QQ", buf, 128, power_on_hours, 0)
    struct.pack_into("<QQ", buf, 144, unsafe_shutdowns, 0)
    struct.pack_into("<QQ", buf, 160, media_errors, 0)
    struct.pack_into("<QQ", buf, 176, err_log_entries, 0)
    return bytes(buf)


def _build_ata_buffers(entries):
    """entries: list of (attr_id, current, worst, threshold, raw_48bit)"""
    vendor = bytearray(362)
    thresh = bytearray(362)
    for idx, (aid, cur, wor, thr, raw) in enumerate(entries):
        off = 2 + idx * 12
        vendor[off] = aid
        vendor[off + 3] = cur
        vendor[off + 4] = wor
        for j in range(6):
            vendor[off + 5 + j] = (raw >> (8 * j)) & 0xFF
        thresh[off] = aid
        thresh[off + 1] = thr
    return list(vendor), list(thresh)


class TestSmartInfo(unittest.TestCase):
    def test_parse_nvme_smart_log_healthy(self):
        raw = _build_nvme_log(temp_c=41, pct_used=4, units_written=10_000_000, power_on_hours=900, power_cycles=80)
        parsed = smart_info.parse_nvme_smart_log(raw)
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["temperature_c"], 41)
        self.assertEqual(parsed["percentage_used"], 4)
        self.assertEqual(parsed["health_percent"], 96)
        self.assertEqual(parsed["power_on_hours"], 900)
        self.assertEqual(parsed["power_cycles"], 80)
        self.assertEqual(parsed["bytes_written"], 10_000_000 * 512000)
        self.assertGreaterEqual(len(parsed["attributes"]), 15)

    def test_parse_ata_smart_data_with_thresholds_and_temp_unpacking(self):
        # 0xC2 temperature raw packs current=36, min=22, max=49
        packed_temp = 36 | (22 << 16) | (49 << 24)
        v_buf, t_buf = _build_ata_buffers([
            (5, 100, 100, 36, 0),
            (9, 98, 98, 0, 2400),
            (194, 64, 51, 0, packed_temp),
            (197, 100, 100, 0, 3),  # Pending sectors -> warning
        ])
        attrs = smart_info.parse_smart_data(v_buf, t_buf)
        by_id = {a["id"]: a for a in attrs}
        self.assertEqual(by_id[5]["threshold"], 36)
        self.assertEqual(by_id[5]["status"], "ok")
        self.assertEqual(by_id[197]["status"], "warning")
        self.assertIn("36 °C", by_id[194]["raw_display"])
        self.assertEqual(len(by_id[194]["raw_hex"]), 12)

    def test_evaluate_disk_health_states(self):
        # 1. Bueno 98% (NVMe)
        nvme = smart_info.parse_nvme_smart_log(_build_nvme_log(temp_c=37, pct_used=2))
        d_good = {
            "status": "Healthy",
            "media": "SSD",
            "smart_protocol": "nvme",
            "temp": nvme["temperature_c"],
            "health_percent": nvme["health_percent"],
            "nvme_critical_warning": 0,
            "nvme_media_errors": 0,
            "smart": nvme["attributes"],
        }
        ev_good = smart_info.evaluate_disk_health(d_good)
        self.assertEqual(ev_good["health_label"], "Bueno")
        self.assertEqual(ev_good["health_percent"], 98)

        # 2. Riesgo (SATA con sectores pendientes C5 > 0)
        v_buf, t_buf = _build_ata_buffers([(197, 100, 100, 0, 4)])
        d_warn = {
            "status": "Healthy",
            "media": "HDD",
            "smart_protocol": "ata",
            "temp": 39,
            "smart": smart_info.parse_smart_data(v_buf, t_buf),
        }
        ev_warn = smart_info.evaluate_disk_health(d_warn)
        self.assertEqual(ev_warn["health_label"], "Riesgo")

        # 3. Malo (Atributo por debajo del umbral o NVMe Media Errors > 0)
        v_bad, t_bad = _build_ata_buffers([(5, 20, 20, 36, 500)])
        d_bad = {
            "status": "Healthy",
            "media": "HDD",
            "smart_protocol": "ata",
            "temp": 42,
            "smart": smart_info.parse_smart_data(v_bad, t_bad),
        }
        ev_bad = smart_info.evaluate_disk_health(d_bad)
        self.assertEqual(ev_bad["health_label"], "Malo")

        # 4. Desconocido (sin datos)
        ev_unk = smart_info.evaluate_disk_health({"status": "Unknown", "smart": [], "temp": None})
        self.assertEqual(ev_unk["health_label"], "Desconocido")

        # 5. Regresión ADATA SU630: 0xE8 (232) Available Reserved Space con raw=100 y current=100 NO debe dar Malo 0%
        v_adata, t_adata = _build_ata_buffers([
            (5, 100, 100, 0, 0),
            (194, 68, 60, 0, 32),
            (232, 100, 100, 10, 100),  # 100% reserva disponible = sano
        ])
        d_adata = {
            "status": "Healthy",
            "media": "SSD",
            "smart_protocol": "ata",
            "temp": 32,
            "wear_percent": 100,  # Simula driver Windows que reporta Wear=100 erróneamente en SATA
            "smart": smart_info.parse_smart_data(v_adata, t_adata),
        }
        ev_adata = smart_info.evaluate_disk_health(d_adata)
        self.assertEqual(ev_adata["health_label"], "Bueno")
        self.assertEqual(ev_adata["health_percent"], 100)

        # 6. SSD con atributo 0xA9 (169) Remain Life Percentage = 94%
        v_a9, t_a9 = _build_ata_buffers([(169, 94, 94, 10, 94), (232, 100, 100, 10, 100)])
        ev_a9 = smart_info.evaluate_disk_health({
            "status": "Healthy", "media": "SSD", "smart_protocol": "ata", "temp": 35,
            "smart": smart_info.parse_smart_data(v_a9, t_a9),
        })
        self.assertEqual(ev_a9["health_label"], "Bueno")
        self.assertEqual(ev_a9["health_percent"], 94)

    def test_text_and_html_report_generation(self):
        nvme = smart_info.parse_nvme_smart_log(_build_nvme_log(temp_c=39, pct_used=3))
        disk = {
            "device_id": "0",
            "name": "ADATA LEGEND 710",
            "media": "SSD",
            "bus": "NVMe",
            "status": "Healthy",
            "size_human": "953.9 GB",
            "firmware": "V1.0",
            "serial": "SN-TEST-1234",
            "spindle_speed": 0,
            "partition_style": "GPT",
            "letters": ["C:"],
            "temp": 39,
            "power_on_hours": 1234,
            "power_cycles": 145,
            "bytes_read": nvme["bytes_read"],
            "bytes_written": nvme["bytes_written"],
            "health_percent": 97,
            "smart_protocol": "nvme",
            "smart": nvme["attributes"],
        }
        disk.update(smart_info.evaluate_disk_health(disk))

        txt = smart_info.format_smart_text_report([disk], mask_serial=True)
        self.assertIn("ADATA LEGEND 710", txt)
        self.assertIn("Bueno 97%", txt)
        self.assertIn("****-OCULTO-****", txt)
        self.assertNotIn("SN-TEST-1234", txt)

        html_out = report_generator.generate_html_report(
            txt,
            title="Estado de Salud SMART Avanzado",
            command="__INTERNAL__ --run-smart-info",
            category="Almacenamiento: Diagnóstico y Salud",
        )
        self.assertIn('data-profile="storage"', html_out)
        self.assertIn("ADATA LEGEND 710", html_out)

    def test_smart_info_gui_smoke_with_simulated_drives(self):
        nvme = smart_info.parse_nvme_smart_log(_build_nvme_log(temp_c=38, pct_used=1))
        v_buf, t_buf = _build_ata_buffers([(5, 100, 100, 36, 0), (194, 66, 55, 0, 34)])
        disks = [
            {
                "device_id": "0",
                "name": "NVMe Test SSD",
                "media": "SSD",
                "bus": "NVMe",
                "status": "Healthy",
                "size_human": "1.0 TB",
                "firmware": "FW1",
                "serial": "SER-NVME",
                "spindle_speed": 0,
                "partition_style": "GPT",
                "letters": ["C:"],
                "temp": 38,
                "power_on_hours": 500,
                "power_cycles": 50,
                "bytes_read": nvme["bytes_read"],
                "bytes_written": nvme["bytes_written"],
                "health_percent": 99,
                "smart_protocol": "nvme",
                "smart": nvme["attributes"],
            },
            {
                "device_id": "1",
                "name": "SATA Test HDD",
                "media": "HDD",
                "bus": "SATA",
                "status": "Healthy",
                "size_human": "2.0 TB",
                "firmware": "0001",
                "serial": "SER-HDD",
                "spindle_speed": 7200,
                "partition_style": "GPT",
                "letters": ["D:"],
                "temp": 34,
                "power_on_hours": 2400,
                "power_cycles": 120,
                "bytes_read": None,
                "bytes_written": None,
                "health_percent": None,
                "smart_protocol": "ata",
                "smart": smart_info.parse_smart_data(v_buf, t_buf),
            },
        ]
        for d in disks:
            d.update(smart_info.evaluate_disk_health(d))

        app = smart_info.SmartInfoApp(auto_scan=False)
        app.withdraw()
        try:
            app.done(disks)
            app.update_idletasks()
            self.assertEqual(len(app._drive_buttons), 2)
            self.assertEqual(app._spec_labels["model"].cget("text"), "NVMe Test SSD")
            # Cambiar al segundo disco (SATA) y alternar formato Hex
            app._select_disk(1)
            app._toggle_raw_format()
            app.update_idletasks()
            self.assertEqual(app._spec_labels["model"].cget("text"), "SATA Test HDD")
            self.assertEqual(len(app.tree.get_children()), 2)
        finally:
            app.destroy()


if __name__ == "__main__":
    unittest.main()
