"""Jalankan U1–U3 lewat CLI asli dan simpan JSON observasi bila diminta."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
KUNCI = ("nama_produk", "jumlah", "alamat_pengiriman", "catatan_pesanan")
UNKNOWN = "Tidak Diketahui"
KASUS = {
    "U1": (
        "Kak saya pesan 2 Cold White Kojer, kirim ke Jalan Perintis Kemerdekaan Makassar, jangan terlalu dingin.",
        ("Cold White Kojer", "2", "Jalan Perintis Kemerdekaan Makassar", "jangan terlalu dingin"),
    ),
    "U2": (
        "Saya mau pesan 3 Pandan Latte.",
        ("Cold White Pandan", "3", UNKNOWN, UNKNOWN),
    ),
    "U3": (
        "Kak, saya mau pesan Cold White.",
        (UNKNOWN,) * 4,
    ),
}


def uji(kasus):
    pesan, nilai_target = KASUS[kasus]
    target = dict(zip(KUNCI, nilai_target))
    hasil = {
        "id": kasus, "input": pesan, "target": target, "aktual": None,
        "empat_kunci_valid": None, "status": "NOT RUN", "alasan": "",
    }
    print(f"\n{kasus} | $ python core.py\nInput: {pesan}", flush=True)
    try:
        proses = subprocess.run(
            [sys.executable, "core.py"], cwd=ROOT, input=pesan + "\n",
            capture_output=True, text=True, timeout=75,
        )
    except subprocess.TimeoutExpired:
        hasil.update(status="FAIL", alasan="Proses CLI melebihi 75 detik.")
        return hasil

    if proses.stderr:
        print(proses.stderr, end="")
    if proses.stdout:
        print(proses.stdout, end="")
    print(f"Kode keluar CLI: {proses.returncode}")

    if proses.returncode == 3:
        hasil["alasan"] = "API key belum tersedia. CLI menerima masukan, lalu berhenti sebelum permintaan API."
        return hasil
    if proses.returncode != 0:
        hasil.update(status="FAIL", alasan="CLI berakhir dengan galat. Lihat log Terminal.")
        return hasil
    try:
        aktual = json.loads(proses.stdout)
    except ValueError:
        hasil.update(status="FAIL", empat_kunci_valid=False, alasan="Stdout CLI tidak dapat diparse sebagai JSON.")
        return hasil
    hasil["aktual"] = aktual
    valid = (
        isinstance(aktual, dict) and set(aktual) == set(KUNCI)
        and all(isinstance(v, str) and v.strip() for v in aktual.values())
    )
    hasil["empat_kunci_valid"] = valid
    if not valid:
        hasil.update(status="FAIL", alasan="Empat kunci wajib dengan nilai string tidak lengkap.")
        return hasil

    berbeda = [k for k in KUNCI if aktual[k] != target[k]]
    if berbeda:
        hasil.update(status="FAIL", alasan="Nilai berbeda dari target pada " + ", ".join(berbeda) + ".")
    else:
        hasil.update(status="PASS", alasan="Keempat kunci valid dan nilai cocok dengan target.")
    return hasil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=KASUS, help="Jalankan satu kasus untuk bukti Terminal.")
    parser.add_argument("--output", type=Path, help="Lokasi berkas JSON observasi.")
    args = parser.parse_args()
    waktu = datetime.now(ZoneInfo("Asia/Makassar")).isoformat(timespec="seconds")
    print(f"Uji CLI JEGER dengan Gemini Developer API | {waktu}")
    hasil = []
    daftar_kasus = (args.case,) if args.case else KASUS
    for kasus in daftar_kasus:
        observasi = uji(kasus)
        hasil.append(observasi)
        print(f'{observasi["status"]}: {observasi["alasan"]}')
    if args.output:
        args.output.write_text(
            json.dumps({"waktu_wita": waktu, "kasus": hasil}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    status = {observasi["status"] for observasi in hasil}
    return 1 if "FAIL" in status else 3 if "NOT RUN" in status else 0


if __name__ == "__main__":
    raise SystemExit(main())
