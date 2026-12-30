# Definition of Done Sprint 3

Kelompok 1 · ST501 · 30 Desember 2026

| No | Kriteria | Status | Bukti verifikasi |
|---|---|---|---|
| 1 | Error handling berlapis | TERPENUHI | S7 menampilkan pesan waktu tunggu tanpa traceback. Parser dan pemetaan galat SDK diuji secara lokal. |
| 2 | Katalog stress test S1–S8 | TERPENUHI | Delapan skenario diuji di Chromium. Setiap hasil memiliki log dan tangkapan layar. |
| 3 | Perbaikan prompt berbasis temuan | TERPENUHI | S3 tambahan gagal pada dua pesanan di luar menu. Satu aturan baru memperbaiki kedua kasus. |
| 4 | Uji ulang kasus gagal | TERPENUHI | S2, S4, S7 dan S8 lulus saat diuji kembali. U1–U3 tetap lulus. |
| 5 | Validasi panjang dan luar domain | TERPENUHI | 2.000 karakter diterima. 2.001 dan 2.500 ditolak. S3 dan S6 menghasilkan empat nilai tidak diketahui. |

Bukti dapat diperiksa di [log browser](SPRINT3_LOG.json), [changelog](SPRINT3_PROMPT_CHANGELOG.md) dan [laporan QA](SPRINT3_QA_REPORT.md).

Pengesahan ketua dan pemeriksaan dosen berstatus PERLU VERIFIKASI. Kolom pengesahan tersedia di lembar kerja. Tidak ada klaim review anggota atau Cross-UAT.
