# Laporan QA Sprint 3

Kelompok 1 · ST501 · Sesi 13 · 30 Desember 2026 WITA

## Hasil

Delapan skenario browser lulus setelah perbaikan. Hasil ini berlaku untuk masukan yang diuji. Model dapat memberi respons berbeda pada pengulangan lain.

| Pemeriksaan | Sebelum | Sesudah | Bukti dalam 02_BUKTI_PENGUJIAN |
|---|---|---|---|
| U1–U3, Terminal dengan Gemini | 3/3 | 3/3 | awal/U.json dan akhir/U.json |
| Unit dan integrasi lokal | 17/17 | 29/29 | awal/unit.txt dan akhir/unit.txt |
| S1–S8 melalui Chromium | 4/8 | 8/8 | awal dan akhir, per kasus |
| Dua pesanan luar menu | 0/2 | 2/2 | awal, prompt dan akhir, masing-masing luar.txt |
| Klik cepat S8 | 3 panggilan SDK | 1 panggilan SDK | peristiwa.jsonl dan S8.json |

## Kondisi awal dan perbaikan

Repositori Sprint 2 berada di 7b085d9. app.py mengimpor ekstraksi_pesanan dari core.py. Skema memakai empat string dan pemisah titik koma untuk beberapa produk. Berkas .env diabaikan oleh Git. Aset dan dependensi tetap sama.

- S2 mengirim 2.500 karakter ke Gemini. Pemeriksaan di UI dan core kini menghitung panjang teks asli.
- S4 gagal saat validator tidak mengenali ejaan moca. Uji ulang mempertahankan urutan Kojer 2 dan Mocha 1.
- S7 sudah menangkap gangguan tetapi menampilkan pesan koneksi umum. Setelah perbaikan, pengguna mendapat pesan waktu tunggu dan bisa mengirim chat berikutnya.
- S8 mengirim tiga permintaan. Streamlit sekarang mengunci tombol dan input untuk satu pekerjaan per sesi. Identitas tombol berubah saat chat diterima. Rerun dijalankan berurutan.
- S3 tambahan mendasari satu revisi prompt. Lihat [changelog](SPRINT3_PROMPT_CHANGELOG.md).

## Cara mengukur

Python 3.14.2, Streamlit 1.69.0, google-genai 1.70.0, HTTPX 0.28.1 dan Chromium 161.0.8219.4. Model gemini-3.5-flash-lite dipanggil dengan SDK resmi. S3–S6, S8 dan B2000 masing-masing menerima satu HTTP 200 pada putaran akhir. S1 dan S2 tidak memanggil SDK. S7 memicu httpx.ReadTimeout di batas transport sebelum keluar ke jaringan. S8 memakai sesi yang sama setelah simulasi dilepas.

Penghitung pada server uji mencatat masuknya fungsi inti, generate_content, transport dan respons HTTP. S8 mengirim tiga klik dengan jeda tekan 26 ms. Tampilan hasil diperiksa terhadap data core dan panel JSON. Rincian HTML, logo, empat gambar, isi contoh, pembersihan dan penghapusan hasil setelah edit juga diperiksa. Pada server biasa port 8501, U1 berhasil dan lebar isi pada viewport 390 piksel tetap 390 piksel.

Saat menyusun alat ukur, teks visual panel JSON Streamlit tidak memuat koma pemisah. Pemeriksaan diperbaiki dengan membandingkan tiap kunci dan nilai terhadap objek hasil. Pada uji perantara S7, pencocokan “waktu” sempat peka huruf besar. Uji akhir membandingkan tanpa membedakan kapitalisasi. Tidak ada perubahan status berdasarkan perkiraan.

## Batas pengujian

Tes unit lama mencakup objek tiruan, termasuk retry 503. Uji status 400, 401, 403, 408, 429, 500, 503 dan 504 memakai objek galat SDK lokal. Tidak ada upaya menghabiskan kuota atau menonaktifkan jaringan perangkat. Batas tunggu pemanggil 60 detik diuji melalui jalur galat dan konfigurasi, tanpa menunggu pemutusan server sungguhan. Panggilan sinkron yang sudah berjalan dapat selesai di latar belakang. Retry 503/504 dari SDK berbeda dari klik ganda. Kunci pengiriman berlaku per sesi, tanpa deduplikasi lintas perangkat.

Empat nilai Tidak Diketahui dapat berarti informasi belum lengkap. Admin tetap harus memeriksa pesan asli, jumlah per produk, alamat, catatan dan pembayaran. Uji ini tidak mengesahkan hasil mentoring atau review anggota.
