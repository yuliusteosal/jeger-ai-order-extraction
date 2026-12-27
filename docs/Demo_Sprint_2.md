# Demo dan pemeriksaan browser

## Alur lima menit

Jalankan dari folder proyek dengan venv aktif dan kunci Gemini lokal. Siapkan dua jendela Terminal. Gunakan pesan contoh agar data pelanggan tetap pribadi.

| Waktu | Tindakan |
| --- | --- |
| 0–1 menit | Jalankan `python core.py`. Masukkan U1 di bawah. Tunjukkan empat nilai JSON dan fungsi yang dipanggil oleh app.py. |
| 1–2 menit | Di jendela kedua jalankan `streamlit run app.py`. Tunjukkan petunjuk, empat varian, dan keadaan awal (T1). |
| 2–3 menit | Klik **Isi contoh pesanan** lalu **Ekstrak Pesanan** sekali. Tunjukkan indikator tunggu, dua Kojer, alamat dan catatan (T3). Bandingkan dengan panel JSON. |
| 3–4 menit | Klik **Bersihkan**, lalu **Ekstrak Pesanan**. Perlihatkan peringatan T2. Coba U2 untuk melihat kolom mana yang perlu dikonfirmasi (T4). |
| 4–5 menit | Buka server uji T5 di bawah dan ekstrak contoh. Jelaskan pesan gagal, lalu kembali ke server utama. Admin harus memeriksa pesanan dan pembayaran. |

- U1 — Kak saya pesan 2 Cold White Kojer, kirim ke Jalan Perintis Kemerdekaan Makassar, jangan terlalu dingin.
- U2 — Saya mau pesan 3 Pandan Latte.

## Uji koneksi T5 di macOS

Di Terminal pertama, setelah CLI selesai, jalankan proses terpisah dengan proksi HTTPS lokal yang tidak melayani permintaan. Pastikan port 1 tidak dipakai layanan proksi. Pengaturan hanya berlaku bagi proses ini.

```sh
HTTPS_PROXY=http://127.0.0.1:1 NO_PROXY=localhost,127.0.0.1 streamlit run app.py --server.address 127.0.0.1 --server.port 8502
```

Buka [server uji](http://127.0.0.1:8502). Pesan gagal harus terlihat tanpa rincian teknis atau hasil lama. Hentikan server uji dengan Ctrl+C. Server utama tetap di port 8501.

## Review 30–45 menit

Luangkan 10 menit untuk memasang aplikasi dari README dan memeriksa impor fungsi inti. Gunakan 15 menit untuk mencoba T1–T5, mengubah pesan dan membandingkan JSON dengan proposal UTS. Gunakan 5–20 menit terakhir untuk mencatat jawaban pada kedua lembar, menunjuk penanggung jawab temuan, dan memperbarui Kanban. Ketua menandatangani setelah memeriksa catatan bersama anggota.
