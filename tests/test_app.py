"""Uji sesi Streamlit tanpa jaringan. Keluaran model diganti hanya di tes ini."""

from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

import core


APP = Path(__file__).resolve().parents[1] / "app.py"


class TestAntarmuka(unittest.TestCase):
    def setUp(self):
        self.ekstrak = self.enterContext(patch("core.ekstraksi_pesanan"))
        self.ekstrak.return_value = dict.fromkeys(core.KUNCI, core.TIDAK_DIKETAHUI)
        self.ui = AppTest.from_file(str(APP), default_timeout=10).run()
        self.assertFalse(self.ui.exception)

    def klik(self, label):
        tombol = next(b for b in self.ui.button if b.label == label)
        tombol.click().run()
        self.assertFalse(self.ui.exception)

    def test_awal_kosong_dan_spasi_tidak_mengakses_model(self):
        self.assertFalse(self.ui.warning)
        for chat in ("", "  \n "):
            self.ui.text_area[0].set_value(chat).run()
            self.klik("Ekstrak Pesanan")
            self.assertIn("Chat masih kosong", self.ui.warning[0].value)
            self.assertFalse(self.ui.json)
        self.ekstrak.assert_not_called()

    def test_contoh_rerun_dan_ganti_pesan(self):
        self.klik("Isi contoh pesanan")
        pesan = self.ui.text_area[0].value
        self.assertIn("Kojer", pesan)
        self.ekstrak.assert_not_called()
        self.klik("Ekstrak Pesanan")
        self.ui.run()
        self.assertTrue(self.ui.json)
        self.assertIn("sebelum menghitung", self.ui.warning[0].value)
        self.ui.text_area[0].set_value("1 Pandan").run()
        self.assertFalse(self.ui.json)
        self.ekstrak.assert_called_once_with(pesan)

    def test_jumlah_parsial_dan_reset(self):
        self.ekstrak.return_value.update(
            nama_produk="Cold White Mocha; Cold White Vanilla",
            jumlah="2; Tidak Diketahui",
            alamat_pengiriman="Jalan Mawar",
            catatan_pesanan="tanpa es",
        )
        self.ui.text_area[0].set_value("2 Moka dan Vanilla, Jalan Mawar, tanpa es").run()
        self.klik("Ekstrak Pesanan")
        self.assertIn("jumlah", self.ui.warning[0].value)
        self.klik("Bersihkan")
        self.assertEqual(self.ui.text_area[0].value, "")
        self.assertFalse(self.ui.json)
        self.ekstrak.assert_called_once()

    def test_gagal_tidak_membocorkan_detail_atau_hasil_lama(self):
        self.klik("Isi contoh pesanan")
        self.klik("Ekstrak Pesanan")
        self.ekstrak.side_effect = core.KesalahanEkstraksi("detail-rahasia")
        self.klik("Ekstrak Pesanan")
        self.assertFalse(self.ui.json)
        self.assertNotIn("detail-rahasia", self.ui.error[0].value)
        self.assertIn("coba lagi", self.ui.error[0].value)
