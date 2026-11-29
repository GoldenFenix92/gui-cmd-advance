import os
import shutil
import tempfile
import unittest

from functions import license_manager, report_generator


class TestLicenseManager(unittest.TestCase):
    def test_validate_installable_key_valid_and_invalid(self):
        # Clave pública de ejemplo (genérica de instalación Win10/11 Pro)
        key, err = license_manager.validate_installable_key("vk7jg nphtm c97jm 9mpgt 3v66t")
        self.assertIsNone(err)
        self.assertEqual(key, "VK7JG-NPHTM-C97JM-9MPGT-3V66T")

        # Longitud incorrecta
        key2, err2 = license_manager.validate_installable_key("ABCDE-12345")
        self.assertIsNone(key2)
        self.assertIsNotNone(err2)

        # Caracteres prohibidos (0, O, I, L, S, U, Z)
        key3, err3 = license_manager.validate_installable_key("00000-OOOOO-IIIII-LLLLL-ZZZZZ")
        self.assertIsNone(key3)
        self.assertIn("no válidos", err3)

    def test_mask_product_key(self):
        self.assertEqual(
            license_manager.mask_product_key("VK7JG-NPHTM-C97JM-9MPGT-3V66T"),
            "XXXXX-XXXXX-XXXXX-XXXXX-3V66T",
        )
        self.assertEqual(license_manager.mask_product_key(""), "No disponible")

    def test_decode_digital_product_id_returns_25_char_formatted_key(self):
        # Buffer sintético de 164 bytes (formato estándar DigitalProductId)
        raw = bytearray(164)
        for i in range(15):
            raw[52 + i] = (i * 17 + 33) & 0xFF
        raw[66] = 6  # is_win8 = 1
        decoded = license_manager.decode_digital_product_id(bytes(raw))
        self.assertEqual(len(decoded), 29)  # 25 chars + 4 hyphens
        self.assertEqual(decoded.count("-"), 4)
        self.assertIn("N", decoded)

    def test_classify_license_channel_variants(self):
        oem_dm = license_manager.classify_license_channel("OEM:DM", oem_uefi_key="BCDFG-HJKMP-QRTVW-XY234-6789B")
        self.assertIn("UEFI", oem_dm["channel_label"])

        retail_digital = license_manager.classify_license_channel(
            "Retail", reg_key="VK7JG-NPHTM-C97JM-9MPGT-3V66T"
        )
        self.assertTrue(retail_digital["is_generic_digital"])
        self.assertIn("Digital", retail_digital["channel_label"])

        kms = license_manager.classify_license_channel("Volume:GVLK")
        self.assertIn("KMS", kms["channel_label"])

    def test_export_and_load_license_backup_roundtrip(self):
        tmp = tempfile.mkdtemp(prefix="test_lic_")
        try:
            info = {
                "hostname": "TEST-PC",
                "timestamp": "2026-11-29 09:30:00",
                "edition_name": "Windows 11 Pro",
                "edition_id": "Professional",
                "display_version": "24H2",
                "current_build": "26100",
                "status_label": "Activado (Licenciado)",
                "status_style": "success",
                "channel_raw": "OEM:DM",
                "channel_label": "OEM en Placa Base (UEFI / MSDM)",
                "transferable": "No",
                "partial_key": "3V66T",
                "expiration": "Activación Permanente",
                "kms_host": "Ninguno",
                "description": "Windows(R) Operating System, OEM_DM channel",
                "oem_uefi_key": "BCDFG-HJKMP-QRTVW-XY234-6789B",
                "registry_key": "VK7JG-NPHTM-C97JM-9MPGT-3V66T",
                "is_generic_digital": True,
                "advice": "Respaldo de prueba.",
            }
            jpath, tpath = license_manager.export_license_backup(info, tmp)
            self.assertTrue(os.path.isfile(jpath))
            self.assertTrue(os.path.isfile(tpath))

            loaded = license_manager.load_license_backup(jpath)
            self.assertEqual(loaded["preferred_key"], "BCDFG-HJKMP-QRTVW-XY234-6789B")
            self.assertEqual(loaded["data"]["edition_name"], "Windows 11 Pro")

            # Reporte CLI enmascarado no debe filtrar la clave completa
            cli_txt = license_manager.format_license_cli_report(info, show_full_keys=False)
            self.assertIn("XXXXX-XXXXX-XXXXX-XXXXX-6789B", cli_txt)
            self.assertNotIn("BCDFG-HJKMP-QRTVW-XY234-6789B", cli_txt)

            html_doc = report_generator.generate_html_report(
                cli_txt,
                title="Auditoría de Licencia de Windows",
                command="__INTERNAL__ --run-license-manager",
                category="Sistema y Procesos",
            )
            self.assertIn("Windows 11 Pro", html_doc)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_license_manager_gui_smoke(self):
        info = {
            "hostname": "TEST-PC",
            "timestamp": "2026-11-29 09:30:00",
            "edition_name": "Windows 11 Pro",
            "edition_id": "Professional",
            "display_version": "24H2",
            "current_build": "26100",
            "status_label": "Activado (Licenciado)",
            "status_style": "success",
            "channel_raw": "Retail",
            "channel_label": "Retail (Minorista Oficial)",
            "transferable": "Sí",
            "partial_key": "3V66T",
            "expiration": "Activación Permanente",
            "kms_host": "Ninguno",
            "description": "Windows(R) Operating System, RETAIL channel",
            "oem_uefi_key": "BCDFG-HJKMP-QRTVW-XY234-6789B",
            "registry_key": "VK7JG-NPHTM-C97JM-9MPGT-3V66T",
            "is_generic_digital": False,
            "advice": "Respalda tu clave.",
        }
        app = license_manager.LicenseManagerApp(auto_scan=False)
        app.withdraw()
        try:
            app._on_info_loaded(info)
            app.update_idletasks()
            self.assertIn("XXXXX-XXXXX-XXXXX-XXXXX-6789B", app._fields["oem_key"].cget("text"))
            app._show_keys.set(True)
            app._render_info()
            self.assertEqual(app._fields["oem_key"].cget("text"), "BCDFG-HJKMP-QRTVW-XY234-6789B")
            app.fill_uefi_key()
            self.assertEqual(app._key_input_var.get(), "BCDFG-HJKMP-QRTVW-XY234-6789B")
        finally:
            app.destroy()


if __name__ == "__main__":
    unittest.main()
