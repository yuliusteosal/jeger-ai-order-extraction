# JEGER AI Order Extraction

Kelompok 1 · Kecerdasan Buatan Praktis (MK230) · Sprint 1

**Judul proyek** — Ekstraksi Pesanan Cold White JEGER Coffee Shop melalui Chat Menggunakan Kecerdasan Buatan

## Latar belakang dan tujuan

Pesanan melalui chat ditulis dengan cara yang beragam. Nama varian sering disingkat, sementara alamat dan catatan bisa muncul di bagian mana saja dalam pesan. Sistem membantu admin JEGER mencatat empat atribut pesanan dalam JSON untuk diperiksa sebelum pesanan diproses.

## Varian yang didukung

| Nama resmi | Alias |
| --- | --- |
| Cold White Kojer | Kojer, Kopi Aren |
| Cold White Pandan | Pandan, Pandan Latte |
| Cold White Vanilla | Vanilla, Vanilla Latte |
| Cold White Mocha | Mocha, Moka |

## Alur kerja

1. Terminal membaca satu baris chat dan meneruskannya ke `ekstraksi_pesanan(pesan: str) -> dict`.
2. Modul memvalidasi input dan mengirim chat ke Gemini Developer API melalui SDK resmi. `SYSTEM_PROMPT` dikirim sebagai instruksi sistem dan chat sebagai data masukan. Batas waktu transport HTTP adalah 30 detik per percobaan. SDK mengulang satu kali jika Gemini mengembalikan HTTP 503 atau 504.
3. Modul membaca teks respons, menjalankan `json.loads`, lalu memeriksa empat kunci string, varian dari katalog, serta kecocokan posisi produk dan jumlah. Alamat dan catatan yang dikembalikan harus berasal dari teks chat.
4. CLI mencetak JSON dengan `json.dumps`. Jika terjadi galat, CLI menampilkan pesan ringkas di stderr dan mengembalikan kode keluar selain nol.

**Teknologi** — Python 3.10+ (diuji pada 3.14.2), Google Gen AI SDK (`google-genai`), HTTPX, python-dotenv, dan unittest.

## Instalasi di macOS

Jika memakai ZIP, ekstrak dan buka `01_SOURCE_CODE` di Terminal. Paket juga menyediakan repositori yang bisa diklon dari bundle. Petunjuknya ada di `04_REPOSITORY/Informasi_Repository.md`. Setelah URL GitHub tim diverifikasi, klon dengan mengganti nilai variabel berikut.

```sh
URL_REPO='SALIN_URL_REPOSITORI_TIM_DI_SINI'
git clone "$URL_REPO" jeger-ai-order-extraction
cd jeger-ai-order-extraction
```

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

## Konfigurasi Gemini dan cara menjalankan

Buat API key melalui Google AI Studio. Isi `GEMINI_API_KEY` di `.env` lokal menggunakan editor. Nilai pada environment, jika terisi, digunakan lebih dulu. Contoh konfigurasi di `.env.example` berisi kolom kunci kosong. `GEMINI_MODEL` dapat diubah sesuai akses proyek Gemini. Model bawaan adalah `gemini-3.5-flash-lite`. [Dokumentasi model Gemini](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite) · [SDK resmi Google](https://pypi.org/project/google-genai/1.70.0/)

```sh
python core.py
```

Tempel satu chat, lalu tekan Enter. Jalankan kembali perintah untuk chat berikutnya. Galat API, timeout, dan respons yang gagal divalidasi ditampilkan sebagai pesan galat. Kode keluar `1` berarti ekstraksi gagal, `2` berarti masukan tidak valid, dan `3` berarti kunci belum tersedia. Bila API gagal, data aktual perlu diperoleh dari pengujian ulang.

### Contoh format JSON

Ilustrasi untuk “2 Kojer dan Moka, kirim ke Jl. Anda, jangan pakai es.”

```json
{
  "nama_produk": "Cold White Kojer; Cold White Mocha",
  "jumlah": "2; Tidak Diketahui",
  "alamat_pengiriman": "Jl. Anda",
  "catatan_pesanan": "jangan pakai es"
}
```

Setiap slot jumlah mengikuti posisi produk. Nilai yang belum jelas diisi dengan `Tidak Diketahui`.

## Pengujian

```sh
python -m pip check
python -m unittest discover -s tests -v
python tests/uji_api_terminal.py --output hasil_uji_api_lokal.json
```

Unit test menggunakan mock dan transport HTTP lokal. Perintah terakhir menjalankan tiga proses `core.py` dengan API nyata jika kunci tersedia, mencocokkan empat nilai dengan target, dan merekam observasi. Untuk satu kasus saja, tambahkan `--case U1`, `--case U2`, atau `--case U3`. Nama berkas keluaran adalah pilihan, dan jalankan perintah dari folder proyek.

## Batasan dan pemeriksaan admin

Sprint 1 mencakup satu chat teks per proses dan empat varian Cold White. Keakuratan pemetaan pesan tetap bergantung pada kejelasan teks serta respons model. Pengecekan program membatasi bentuk dan sumber data, sedangkan hubungan jumlah dengan varian tetap perlu dikonfirmasi admin. Pengujian membutuhkan akses jaringan dan kuota Gemini. Gunakan chat uji yang disediakan untuk demo.

**Human-in-the-loop** — Admin mencocokkan varian, jumlah, alamat, dan catatan dengan chat pelanggan. Admin meminta klarifikasi untuk data yang belum jelas serta memeriksa pembayaran sebelum pesanan diproses.

## Dokumen proyek

- [Kanban Sprint 1](docs/Kanban_Sprint_1.md)
- [Panduan demo mentoring dan bukti Terminal](docs/Panduan_Demo_Mentoring.md)
