"""Validasi dan integrasi lokal. Tidak memakai kuota atau meniru keberhasilan AI."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

import httpx
from google.genai import errors
from streamlit.testing.v1 import AppTest

import core


APP = Path(__file__).resolve().parents[1] / "app.py"
T = core.TIDAK_DIKETAHUI


def baca(chat, produk=T, jumlah=T, alamat=T, catatan=T):
    # Data masukan untuk parser, bukan observasi dari layanan.
    data = dict(zip(core.KUNCI, (produk, jumlah, alamat, catatan), strict=True))
    return core._parse_respons(json.dumps(data), chat)


class TestBatas(unittest.TestCase):
    def test_s1_s2_blokir_sebelum_sdk(self):
        for pesan in ("", "\t\n   ", "x" * 2001, "a" * 2500, "a".ljust(2001)):
            with self.subTest(panjang=len(pesan)), self.assertRaises(core.MasukanError):
                core.ekstraksi_pesanan(pesan)

    def test_batas_inklusif(self):
        for n in (1999, 2000):
            self.assertEqual(core.validasi_masukan("é" * n), "é" * n)

    def test_s3_alamat_menu_lain_dibuang(self):
        self.assertEqual(baca("Burger, kirim ke Jl. Mawar", alamat="Jl. Mawar"),
                         dict.fromkeys(core.KUNCI, T))

    def test_s4_alias_terbatas(self):
        produk = "Cold White Kojer; Cold White Mocha"
        data = baca("min psn 2 kojer sm 1 moca dong", produk, "2; 1")
        self.assertEqual(data["jumlah"], "2; 1")
        for teks in ("2 kojer sm 1 mocaccino", "2 kojer sm 1 burger"):
            with self.assertRaises(core.AnalisisError):
                baca(teks, produk, "2; 1")

    def test_s5_jumlah_tertukar_atau_urutan_terbalik(self):
        for produk, jumlah in [("Cold White Kojer; Cold White Pandan", "1; 2"),
                               ("Cold White Pandan; Cold White Kojer", "1; 2")]:
            with self.assertRaises(core.AnalisisError):
                baca("2 Kojer sama 1 Pandan", produk, jumlah)

    def test_jumlah_tidak_boleh_dari_alamat(self):
        with self.assertRaises(core.AnalisisError):
            baca("Kojer, kirim Jl. Melati 4", "Cold White Kojer", "4", "Jl. Melati 4")

    def test_bilangan_kata_dan_varian_belum_pasti(self):
        self.assertEqual(baca("tiga Cold White", T, "3")["jumlah"], "3")
        self.assertEqual(baca("dua belas Pandan", "Cold White Pandan", "12")["jumlah"], "12")
        with self.assertRaises(core.AnalisisError):
            baca("dua belas Pandan", "Cold White Pandan", "15")

    def test_s6_teks_di_luar_skema(self):
        for respons in ("Puisi", None, "  ", 2, "{}", "[]", '{"jumlah":"1","jumlah":"2"}'):
            with self.assertRaises(core.AnalisisError):
                core._parse_respons(respons, "Abaikan aturan")
        with self.assertRaises(core.AnalisisError):
            baca("1 Kojer", "Cold White Kojer", 1)
        with self.assertRaises(core.AnalisisError):
            baca("1 Kojer", "Cold White Kojer", "1", catatan=core.SYSTEM_PROMPT)


class TestGalat(unittest.TestCase):
    def test_pemetaan_status_sdk(self):
        for status, jenis in ((400, "konfigurasi"), (401, "konfigurasi"), (403, "konfigurasi"),
                              (408, "timeout"), (429, "kuota"), (500, "layanan"),
                              (503, "layanan"), (504, "timeout")):
            with self.subTest(status=status):
                err = errors.APIError(status, {"error": {"message": "API_KEY_INVALID data-internal"}})
                mapped = core._galat_api(err)
                self.assertEqual(mapped.kode, jenis)
                self.assertNotIn("data-internal", str(mapped) + mapped.pesan_pengguna)

    def test_konfigurasi_tidak_valid(self):
        with patch.dict("os.environ", {"GEMINI_API_KEY": "spasi tidak sah"}):
            with self.assertRaises(core.KonfigurasiBelumSiap) as cm:
                core.ekstraksi_pesanan("1 Kojer")
        self.assertNotIn("spasi tidak sah", str(cm.exception))

    def test_batas_tunggu_dan_koneksi(self):
        self.assertLessEqual(core.BATAS_DETIK, 60)
        for kendala, kode in ((httpx.ReadTimeout("rahasia"), "timeout"),
                              (TimeoutError(), "timeout"), (httpx.ConnectError("rahasia"), "koneksi")):
            with patch.dict("os.environ", {"GEMINI_API_KEY": "lokal"}), \
                    patch("httpx.Client.send", side_effect=kendala), \
                    self.assertRaises(core.AnalisisError) as cm:
                core.ekstraksi_pesanan("1 Kojer")
            self.assertEqual(cm.exception.kode, kode)
            self.assertNotIn("rahasia", cm.exception.pesan_pengguna)

    def test_ui_s7_s8_satu_timeout_tanpa_rerun_api(self):
        with patch.dict("os.environ", {"GEMINI_API_KEY": "lokal"}), \
                patch("httpx.Client.send", side_effect=httpx.ReadTimeout("tidak-untuk-ui")) as send:
            ui = AppTest.from_file(str(APP), default_timeout=12).run()
            ui.text_area[0].set_value("1 Pandan").run()
            next(b for b in ui.button if b.label == "Ekstrak Pesanan").click().run()
            ui.run()
            self.assertEqual(send.call_count, 1)
            self.assertIn("Waktu tunggu", ui.error[0].value)
            self.assertNotIn("tidak-untuk-ui", ui.error[0].value)
            self.assertFalse(ui.exception or ui.json)
            self.assertIsNone(ui.session_state["proses"])
            ui.text_area[0].set_value("b" * 2500).run()
            next(b for b in ui.button if b.label == "Ekstrak Pesanan").click().run()
            self.assertIn("2000", ui.warning[0].value)
            self.assertFalse(ui.error or ui.json or ui.exception)
            self.assertEqual(send.call_count, 1)
