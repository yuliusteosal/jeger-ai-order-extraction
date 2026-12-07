import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import httpx
from google.genai import errors

import core


UNKNOWN = core.TIDAK_DIKETAHUI
HASIL_LENGKAP = {
    "nama_produk": "Cold White Kojer",
    "jumlah": "2",
    "alamat_pengiriman": "Jalan Perintis Kemerdekaan Makassar",
    "catatan_pesanan": "jangan terlalu dingin",
}
PESAN = "Pesan 2 Kojer, kirim ke Jalan Perintis Kemerdekaan Makassar, jangan terlalu dingin."


class TestEkstraksi(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(tempfile.TemporaryDirectory())
        self.dotenv = Path(temp) / ".env"
        self.enterContext(patch.object(core, "ENV_FILE", self.dotenv))
        self.enterContext(patch.dict(os.environ, {"GEMINI_API_KEY": "kunci-khusus-mock"}, clear=True))
        self.client = self.enterContext(patch("core.genai.Client"))
        self.generate = self.client.return_value.__enter__.return_value.models.generate_content

    def tanggapi(self, isi):
        self.generate.return_value = SimpleNamespace(text=isi)

    def test_kontrak_sdk_dan_hasil_lengkap(self):
        self.tanggapi(json.dumps(HASIL_LENGKAP))
        self.assertEqual(core.ekstraksi_pesanan(PESAN), HASIL_LENGKAP)
        opsi = self.client.call_args.kwargs["http_options"]
        self.assertEqual(opsi.timeout, 30_000)
        self.assertEqual(opsi.retry_options.attempts, 2)
        self.assertEqual(opsi.retry_options.http_status_codes, [503, 504])
        panggilan = self.generate.call_args.kwargs
        self.assertEqual(panggilan["model"], core.MODEL_DEFAULT)
        self.assertEqual(panggilan["contents"], PESAN)
        config = panggilan["config"]
        self.assertEqual(config.system_instruction, core.SYSTEM_PROMPT)
        self.assertEqual(config.response_mime_type, "application/json")
        self.assertEqual(config.response_json_schema, core.SKEMA)
        self.client.return_value.__exit__.assert_called_once()

    def test_data_parsial(self):
        data = dict.fromkeys(core.KUNCI, UNKNOWN)
        data.update(nama_produk="Cold White Pandan", jumlah="3")
        self.tanggapi(json.dumps(data))
        self.assertEqual(core.ekstraksi_pesanan("Saya mau 3 Pandan Latte."), data)

    def test_varian_ambigu(self):
        data = dict.fromkeys(core.KUNCI, UNKNOWN)
        self.tanggapi(json.dumps(data))
        self.assertEqual(core.ekstraksi_pesanan("Kak, saya mau pesan Cold White."), data)

    def test_beberapa_produk_dengan_satu_jumlah_kosong(self):
        data = dict.fromkeys(core.KUNCI, UNKNOWN)
        data.update(nama_produk="Cold White Vanilla;Cold White Mocha", jumlah=f"2;{UNKNOWN}")
        self.tanggapi(json.dumps(data))
        hasil = core.ekstraksi_pesanan("2 Vanilla Latte sama Moka.")
        self.assertEqual(hasil["nama_produk"], "Cold White Vanilla; Cold White Mocha")
        self.assertEqual(hasil["jumlah"], f"2; {UNKNOWN}")

    def test_input_tidak_valid_tanpa_membuka_klien(self):
        for pesan in ("", "  \n", None, 3):
            with self.subTest(pesan=pesan), self.assertRaises(ValueError):
                core.ekstraksi_pesanan(pesan)
        self.client.assert_not_called()

    def test_kunci_api_kosong_tanpa_membuka_klien(self):
        del os.environ["GEMINI_API_KEY"]
        self.dotenv.write_text("GEMINI_API_KEY=\n", encoding="utf-8")
        with self.assertRaises(core.KonfigurasiBelumSiap):
            core.ekstraksi_pesanan(PESAN)
        self.client.assert_not_called()

    def test_konfigurasi_dotenv_dan_prioritas_environment(self):
        self.dotenv.write_text(
            'GEMINI_API_KEY=kunci-dotenv-mock\nGEMINI_MODEL=model-dotenv\n', encoding="utf-8"
        )
        self.tanggapi(json.dumps(HASIL_LENGKAP))
        os.environ["GEMINI_MODEL"] = "model-env"
        core.ekstraksi_pesanan(PESAN)
        self.assertEqual(self.client.call_args.kwargs["api_key"], "kunci-khusus-mock")
        self.assertEqual(self.generate.call_args.kwargs["model"], "model-env")
        del os.environ["GEMINI_API_KEY"]
        del os.environ["GEMINI_MODEL"]
        core.ekstraksi_pesanan(PESAN)
        self.assertEqual(self.client.call_args.kwargs["api_key"], "kunci-dotenv-mock")
        self.assertEqual(self.generate.call_args.kwargs["model"], "model-dotenv")

    def test_respons_tidak_valid(self):
        hilang = {k: v for k, v in HASIL_LENGKAP.items() if k != "jumlah"}
        for isi in (
            None, "", "jawaban bukan JSON", "[]", "null", json.dumps(hilang),
            json.dumps(dict(HASIL_LENGKAP, extra="")),
            json.dumps(dict(HASIL_LENGKAP, jumlah=2)),
            json.dumps(dict(HASIL_LENGKAP, jumlah=" ")),
            json.dumps(HASIL_LENGKAP)[:-1] + ', "jumlah": "3"}',
        ):
            with self.subTest(isi=isi), self.assertRaises(core.KesalahanEkstraksi):
                self.tanggapi(isi)
                core.ekstraksi_pesanan(PESAN)

    def test_respons_melanggar_katalog_posisi_atau_sumber(self):
        for perubahan in (
            {"nama_produk": "Menu Lain"},
            {"nama_produk": "Cold White Mocha"},
            {"nama_produk": "Cold White Kojer; Cold White Mocha"},
            {"jumlah": "0"}, {"jumlah": "2.5"},
            {"alamat_pengiriman": "Alamat yang tidak dikirim pelanggan"},
            {"catatan_pesanan": "dikemas terpisah"},
        ):
            with self.subTest(perubahan=perubahan), self.assertRaises(core.KesalahanEkstraksi):
                self.tanggapi(json.dumps(dict(HASIL_LENGKAP, **perubahan)))
                core.ekstraksi_pesanan(PESAN)

    def test_konfigurasi_yang_tidak_bisa_dibaca(self):
        with patch("core.dotenv_values", side_effect=PermissionError("detail-internal")):
            with self.assertRaisesRegex(core.KesalahanEkstraksi, "tidak dapat dibaca"):
                core.ekstraksi_pesanan(PESAN)
        self.client.assert_not_called()

    def test_timeout_jaringan_dan_error_api_tanpa_detail_rahasia(self):
        for galat, pola in (
            (httpx.ReadTimeout("detail-internal"), "batas waktu"),
            (httpx.ConnectError("detail-internal"), "jaringan"),
            (errors.ClientError(403, {"error": {"message": "detail-internal"}}), "403"),
        ):
            with self.subTest(pola=pola):
                self.generate.side_effect = galat
                with self.assertRaisesRegex(core.KesalahanEkstraksi, pola) as tangkap:
                    core.ekstraksi_pesanan(PESAN)
                self.assertNotIn("detail-internal", str(tangkap.exception))

    def test_impor_tidak_meminta_input_atau_membuka_klien(self):
        skrip = (
            "from unittest.mock import patch\n"
            "with patch('builtins.input', side_effect=AssertionError), "
            "patch('google.genai.Client', side_effect=AssertionError):\n"
            " import core\n"
        )
        hasil = subprocess.run(
            [sys.executable, "-c", skrip], capture_output=True, text=True, timeout=15
        )
        self.assertEqual((hasil.returncode, hasil.stdout, hasil.stderr), (0, "", ""))


class TestKontrakHttp(unittest.TestCase):
    def test_sdk_mengirim_prompt_dan_skema_dan_mengulangi_http_503(self):
        permintaan = []
        client_riil = core.genai.Client

        def tanggapi(request):
            permintaan.append((request.url, json.loads(request.content)))
            if len(permintaan) == 1:
                return httpx.Response(503, json={"error": {"message": "Layanan sibuk"}})
            return httpx.Response(200, json={
                "candidates": [{"content": {"parts": [{"text": json.dumps(HASIL_LENGKAP)}]}}]
            })

        def client_dengan_mock(**opsi):
            opsi["http_options"].client_args = {"transport": httpx.MockTransport(tanggapi)}
            return client_riil(**opsi)

        with (
            patch("core.dotenv_values", return_value={}),
            patch.dict(os.environ, {"GEMINI_API_KEY": "kunci-khusus-mock"}, clear=True),
            patch("core.genai.Client", side_effect=client_dengan_mock),
        ):
            self.assertEqual(core.ekstraksi_pesanan(PESAN), HASIL_LENGKAP)
        self.assertEqual(len(permintaan), 2)
        self.assertEqual(permintaan[0], permintaan[1])
        url, payload = permintaan[0]
        self.assertEqual(url.host, "generativelanguage.googleapis.com")
        self.assertIn(f"/models/{core.MODEL_DEFAULT}:generateContent", url.path)
        self.assertEqual(payload["contents"][0]["parts"][0]["text"], PESAN)
        self.assertEqual(payload["systemInstruction"]["parts"][0]["text"], core.SYSTEM_PROMPT)
        self.assertEqual(payload["generationConfig"]["responseMimeType"], "application/json")
        self.assertEqual(payload["generationConfig"]["responseJsonSchema"], core.SKEMA)
