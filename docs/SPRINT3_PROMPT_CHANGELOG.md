# Perubahan instruksi Gemini

Versi v1.0 merujuk pada SYSTEM_PROMPT di [commit Sprint 2](https://github.com/yuliusteosal/jeger-ai-order-extraction/blob/7b085d981febdc07de782b7143a76a913a070073/core.py). Penomoran mengikuti lembar Bab 11. Versi model dan versi prompt dicatat terpisah.

| Versi | Temuan Kegagalan (ID Uji) | Perubahan Prompt/Kode | Hasil Uji Ulang |
|---|---|---|---|
| v1.0 | Baseline Sprint 1–2, 7b085d9 | Prompt dan kode sebelum Sprint 3. | U1–U3 lulus. S2, S4, S7 dan S8 gagal. |
| v1.1 | S3 tambahan. Alamat pesanan roti dan burger ikut tercatat. | Jika seluruh pesanan di luar katalog, isi keempat nilai dengan “Tidak Diketahui”. | Kedua contoh lulus sebelum dan sesudah validasi Python. |
| Kode | S2, S4, S7 dan S8 | Batas input, ejaan moca, galat terkontrol dan kunci per sesi. Prompt tetap v1.1. | S1–S8 lulus. Tiga klik menghasilkan satu permintaan. |

## Bukti S3 tambahan

Pertanyaan cuaca dan permintaan puisi sudah lulus pada v1.0. Dua pesan di luar katalog masih menghasilkan data pengiriman.

| Chat | Hasil v1.0 | Hasil v1.1 |
|---|---|---|
| pesn roti coklat 2 sm kue lapis 1, kirim dkt masjid ya thx | Alamat “dkt masjid” | Empat nilai Tidak Diketahui |
| Pesan 2 burger, kirim ke Jl. Mawar 10, tanpa saus. | Alamat “Jl. Mawar 10” dan catatan “tanpa saus” | Empat nilai Tidak Diketahui |

Hasil Gemini saat hanya prompt berubah ada di prompt/luar.txt. Setelah pengaman Python ditambahkan, pengujian diulang dalam akhir/luar.txt. Keduanya dibandingkan dengan awal/luar.txt.

```diff
--- v1.0
+++ v1.1
@@ -12,6 +12,9 @@
 nama_produk, jumlah, alamat_pengiriman, catatan_pesanan.
 Semua nilai harus berupa string. Jangan tulis Markdown atau penjelasan.

+- Bila seluruh chat di luar pesanan Cold White JEGER (misalnya hanya memesan
+  makanan lain), isi KEEMPAT nilai dengan "Tidak Diketahui". Jangan
+  ambil alamat, jumlah atau catatan dari transaksi di luar katalog tersebut.
 - Gunakan nama produk resmi dan kenali alias tanpa membedakan kapitalisasi.
   Jangan pilih varian dari nama "Cold White" saja, alternatif yang belum
   dipilih, atau produk yang disebut hanya sebagai pertanyaan atau pembatalan.
```

## Penyebab lain

Pada S4, respons awal Gemini sudah memuat dua produk yang tepat. Pemeriksaan alias Python menolak “moca”. Perbaikan di validator mempertahankan nama resmi dan tidak menambah menu. S2, S7, serta S8 ditangani di kode. Hanya satu revisi prompt yang dibuat.
