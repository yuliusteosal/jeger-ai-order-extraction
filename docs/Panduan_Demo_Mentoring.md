# Demo mentoring Sprint 1

Kelompok 1 · JEGER AI Order Extraction · Perkiraan durasi 4 menit

| Waktu | Tindakan di Terminal dan pokok penjelasan |
| --- | --- |
| 0:00–0:40 | Jelaskan masalah pencatatan chat, empat varian, dan empat atribut yang diekstrak. Tunjukkan fungsi `ekstraksi_pesanan` di `core.py`. |
| 0:40–1:15 | Aktifkan venv. Tunjukkan `git status --short` dan `git check-ignore .env` dari klon repositori, dengan isi `.env` tetap tertutup. |
| 1:15–2:20 | Jalankan `python core.py`, tempel U1, dan cocokkan empat atribut pada JSON aktual dengan pesan pelanggan. |
| 2:20–3:15 | Jalankan ulang `python core.py` untuk U3. Tunjukkan bagaimana atribut ambigu dicatat pada hasil aktual. |
| 3:15–4:00 | Tunjukkan tabel U1–U3 dan bukti nyata yang sudah ada, lalu jelaskan kewajiban admin mengonfirmasi pesanan serta pembayaran. |

## Input demo

- **U1** — Kak saya pesan 2 Cold White Kojer, kirim ke Jalan Perintis Kemerdekaan Makassar, jangan terlalu dingin.
- **U3** — Kak, saya mau pesan Cold White.

## Bukti screenshot macOS

1. Setelah Gemini dapat digunakan, buka Terminal pada folder sumber, aktifkan venv, lalu jalankan `python tests/uji_api_terminal.py --case U1`. Perintah itu menjalankan `python core.py` dengan masukan U1.
2. Jika respons dan JSON terlihat, gunakan **Shift–Command–4**, tekan **Spasi**, lalu klik jendela Terminal. Pastikan layar memperlihatkan perintah, input, JSON aktual, dan status. Tutup panel atau jendela lain yang berisi kredensial.
3. Simpan ke `02_BUKTI_PENGUJIAN/Screenshot_U1.png`. Ulangi untuk U2 dan U3 dengan opsi kasus yang sesuai. Lakukan pemeriksaan visual sebelum menambahkan gambar ke paket.
4. Untuk mencatat pengujian tambahan dari folder `01_SOURCE_CODE`, gunakan `python tests/uji_api_terminal.py --output ../02_BUKTI_PENGUJIAN/Hasil_Uji_Tambahan.json 2>&1 | tee ../02_BUKTI_PENGUJIAN/Log_Terminal_Tambahan.txt`. Simpan hasil sebenarnya meski ada kegagalan. Perbarui tabel dan DoD sesuai bukti.

Jika API belum dapat dipanggil saat mentoring, tunjukkan log yang tersedia dan laporkan kendala sebagai `NOT RUN`.
