# JEGER AI Order Extraction

Kelompok 1 · Kecerdasan Buatan Praktis (MK230) · ST501 · Sprint 3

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

1. Antarmuka Streamlit atau Terminal membaca satu chat dan meneruskannya ke `ekstraksi_pesanan(pesan: str) -> dict`.
2. Modul memvalidasi input dan mengirim chat ke Gemini Developer API melalui SDK resmi. `SYSTEM_PROMPT` dikirim sebagai instruksi sistem dan chat sebagai data masukan. Batas waktu transport HTTP adalah 30 detik per percobaan. SDK mengulang satu kali untuk HTTP 503 atau 504. Pemanggil menunggu paling lama 60 detik termasuk jeda dan percobaan ulang.
3. Modul membaca teks respons, menjalankan `json.loads`, lalu memeriksa empat kunci string, varian dari katalog, serta kecocokan posisi produk dan jumlah. Alamat dan catatan yang dikembalikan harus berasal dari teks chat.
4. CLI mencetak JSON dengan `json.dumps`. Jika terjadi galat, CLI menampilkan pesan ringkas di stderr dan mengembalikan kode keluar selain nol.

**Teknologi** — Python 3.11+ (diuji pada 3.14.2), Google Gen AI SDK (`google-genai`), HTTPX, python-dotenv, Streamlit, dan unittest.

## Instalasi di macOS

Gunakan Python 3.11 atau lebih baru dan Git. Jika menggunakan arsip, buka folder yang memuat `app.py` dan lanjutkan dari pembuatan venv. Untuk mengambil kode dari repositori publik, jalankan perintah berikut.

```sh
git clone https://github.com/yuliusteosal/jeger-ai-order-extraction.git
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

## Menjalankan antarmuka web

Dari direktori proyek, aktifkan kembali venv jika membuka Terminal baru. Aplikasi memerlukan koneksi internet dan kuota Gemini saat membaca pesanan.

```sh
source .venv/bin/activate
streamlit run app.py
```

Buka [localhost:8501](http://localhost:8501) pada komputer yang menjalankan Streamlit. Di layar sempit, buka panel kiri dengan tombol di pojok atas. Tekan **Isi contoh pesanan** atau tempel satu chat, lalu klik **Ekstrak Pesanan** sekali. Periksa setiap pasangan produk dan jumlah, alamat, serta catatan. Buka **Lihat data teknis (JSON)** bila ingin memeriksa data aslinya.

**Bersihkan** mengosongkan chat dan hasil. Saat teks baru diterapkan, ringkasan lama dihapus. Hasil hanya disimpan dalam sesi. Jika koneksi gagal, periksa jaringan dan konfigurasi lokal lalu coba lagi. Tekan Ctrl+C di Terminal untuk menghentikan server.

### Susunan berkas

| Lokasi | Peran |
| --- | --- |
| `core.py` | Kontrak Sprint 1, prompt, konfigurasi, Gemini, validasi dan CLI. |
| `app.py` | Memanggil `ekstraksi_pesanan` dari core, mengelola sesi, dan menyajikan hasil. |
| `.streamlit/config.toml` dan `style.css` | Tema, penyajian berkas statis, dan tata letak. Jalankan perintah dari direktori proyek agar konfigurasi terbaca. |
| `static/` | Logo dan empat foto asli. Semua berkas di sini dapat dibaca browser. |
| `requirements.txt`, `.env.example`, `.gitignore` | Dependensi, contoh konfigurasi kosong, dan pengecualian Git. Simpan kunci di .env lokal. |
| `tests/` | Uji unit core, sesi Streamlit dan skrip CLI nyata. |
| `docs/` | Kanban dan panduan demo per sprint. |

## Menjalankan versi Terminal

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

## Ketahanan sistem pada Sprint 3

- UI dan core menolak chat kosong atau lebih dari 2.000 karakter sebelum akses API. Panjang dihitung sebelum spasi di awal dan akhir dibuang.
- Satu pengiriman mengunci input dan tombol selama proses berlangsung di sesi tersebut. Mengedit chat atau memilih Bersihkan menghapus hasil sebelumnya.
- AnalisisError memisahkan pesan aman bagi pengguna dari rincian teknis. Galat konfigurasi, koneksi, waktu tunggu, kuota dan respons tidak valid dibedakan.
- Pesanan sepenuhnya di luar katalog menghasilkan empat nilai Tidak Diketahui. Validator juga mengenali ejaan moca untuk Mocha. Produk dan jumlah yang ditulis eksplisit diperiksa urutannya.
- Saat demo, gunakan pesan sintetis. Jangan masukkan data pribadi, PIN atau bukti transfer. Simpan kunci di .env lokal.

## Pengujian

```sh
python -m pip check
python -m unittest discover -s tests -v
python tests/uji_api_terminal.py --output hasil_uji_api_lokal.json
```

Unit test menggunakan mock dan transport HTTP lokal. Perintah terakhir menjalankan tiga proses `core.py` dengan API nyata jika kunci tersedia, mencocokkan empat nilai dengan target, dan merekam observasi. Untuk satu kasus saja, tambahkan `--case U1`, `--case U2`, atau `--case U3`. Nama berkas keluaran adalah pilihan, dan jalankan perintah dari folder proyek.

## Batasan dan pemeriksaan admin

Aplikasi mencakup satu chat teks per proses dan empat varian Cold White. Keakuratan pemetaan pesan tetap bergantung pada kejelasan teks serta respons model. Pengecekan program membatasi bentuk dan sumber data, sedangkan hubungan jumlah dengan varian tetap perlu dikonfirmasi admin. Pengujian membutuhkan akses jaringan dan kuota Gemini. Gunakan chat uji yang disediakan untuk demo.

**Human-in-the-loop** — Admin mencocokkan varian, jumlah, alamat, dan catatan dengan chat pelanggan. Admin meminta klarifikasi untuk data yang belum jelas serta memeriksa pembayaran sebelum pesanan diproses.

## Dokumentasi Sprint 3

- [Tabel S1–S8 dan target uji](docs/SPRINT3_STRESS_TEST.md)
- [Observasi browser sebelum dan sesudah](docs/SPRINT3_LOG.json)
- [Perubahan SYSTEM_PROMPT](docs/SPRINT3_PROMPT_CHANGELOG.md)
- [Laporan QA dan batas pengujian](docs/SPRINT3_QA_REPORT.md)
- [Definition of Done](docs/SPRINT3_DOD.md)
- [Kanban](docs/KANBAN.md)

## Arsip Sprint 1 dan 2

- [Kanban Sprint 1](docs/Kanban_Sprint_1.md)
- [Panduan demo mentoring dan bukti Terminal](docs/Panduan_Demo_Mentoring.md)
- [Kanban Sprint 2](docs/Kanban_Sprint_2.md)
- [Uji browser dan demo lima menit](docs/Demo_Sprint_2.md)
