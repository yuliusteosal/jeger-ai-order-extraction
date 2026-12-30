"""Antarmuka admin JEGER. Kontrak pesanan dan akses Gemini ada di core.py."""

from html import escape
from pathlib import Path

import streamlit as st

from core import (
    AnalisisError, KATALOG, MasukanError, TIDAK_DIKETAHUI,
    ekstraksi_pesanan, validasi_masukan,
)


CONTOH = (
    "Kak saya pesan 2 Cold White Kojer, kirim ke Jalan Perintis Kemerdekaan "
    "Makassar, jangan terlalu dingin."
)
LABEL = {
    "nama_produk": "Nama Produk",
    "jumlah": "Jumlah",
    "alamat_pengiriman": "Alamat Pengiriman",
    "catatan_pesanan": "Catatan Pesanan",
}


def hapus_hasil():
    for kunci in ("hasil", "peringatan", "galat"):
        st.session_state.pop(kunci, None)


def ajukan():
    sesi = st.session_state
    if sesi.proses is not None:
        return
    hapus_hasil()
    try:
        validasi_masukan(sesi.pesan)
    except MasukanError as error:
        sesi.peringatan = error.pesan_pengguna
        return
    # Ganti identitas tombol agar klik lama yang mengantre tidak dikirim ulang.
    sesi.putaran += 1
    sesi.proses = {"chat": sesi.pesan, "mulai": False}


def isi_chat(teks):
    hapus_hasil()
    st.session_state.pesan = teks


def tampilkan_varian():
    kartu = []
    for nama in KATALOG:
        varian = nama.removeprefix("Cold White ")
        slug = varian.lower()
        kartu.append(
            f'<div class="produk {slug}"><div><small>Cold White</small>'
            f'<strong>{varian}</strong></div>'
            f'<img alt="{nama}" src="app/static/{slug}.png"></div>'
        )
    st.html('<div class="katalog">' + "".join(kartu) + "</div>")


def nilai(teks):
    if teks == TIDAK_DIKETAHUI:
        return f'<span class="kosong">{teks}</span>'
    return escape(teks)


def tampilkan_ringkasan(hasil):
    produk = hasil["nama_produk"].split("; ")
    jumlah = hasil["jumlah"].split("; ")
    baris = "".join(
        f"<tr><td>{nilai(nama)}</td><td>{nilai(unit)}</td></tr>"
        for nama, unit in zip(produk, jumlah, strict=True)
    )
    detail = "".join(
        f"<dt>{LABEL[kunci]}</dt><dd>{nilai(hasil[kunci])}</dd>"
        for kunci in ("alamat_pengiriman", "catatan_pesanan")
    )
    st.html(
        f'<div class="rincian"><table><thead><tr><th>{LABEL["nama_produk"]}</th>'
        f'<th>{LABEL["jumlah"]}</th></tr></thead><tbody>{baris}</tbody></table>'
        f"<dl>{detail}</dl></div>"
    )
    kurang = [
        label.lower() for kunci, label in LABEL.items()
        if TIDAK_DIKETAHUI in hasil[kunci].split("; ")
    ]
    if kurang:
        rincian = " dan ".join([", ".join(kurang[:-1]), kurang[-1]]) if len(kurang) > 1 else kurang[0]
        st.warning(f"Konfirmasikan {rincian} kepada pelanggan sebelum menghitung tagihan.")
    with st.expander("Lihat data teknis (JSON)"):
        st.json(hasil)


st.set_page_config(page_title="JEGER | Ekstraksi Pesanan", layout="wide")
st.html(Path(__file__).with_name("style.css"))

sesi = st.session_state
sesi.setdefault("proses", None)
sesi.setdefault("putaran", 0)
sibuk = sesi.proses is not None

with st.sidebar:
    st.html('<img class="logo" src="app/static/logo.png" alt="JEGER Barber &amp; Coffeeshop">')
    st.divider()
    st.subheader("Cara pakai")
    st.markdown(
        "1. Tempel chat dari satu pelanggan.\n"
        "2. Klik **Ekstrak Pesanan** sekali dan tunggu hasilnya.\n"
        "3. Cocokkan ringkasan dengan chat asli."
    )
    st.button("Isi contoh pesanan", icon=":material/edit_note:", width="stretch",
              on_click=isi_chat, args=(CONTOH,), disabled=sibuk)
    st.divider()
    st.caption("Chat dikirim ke Gemini. Hindari menyertakan PIN, nomor kartu, atau bukti transfer.")

st.title("Ekstraksi Pesanan")
st.write("Ubah chat pelanggan menjadi ringkasan pesanan untuk empat varian Cold White JEGER.")
tampilkan_varian()

masukan, keluaran = st.columns([1, 1], gap="medium")
with masukan, st.container(border=True, key="masukan"):
    st.subheader("Chat pelanggan")
    pesan = st.text_area(
        "Chat pelanggan", key="pesan", height=170, label_visibility="collapsed",
        placeholder="Contoh: Kak, pesan 2 Kojer dan 1 Pandan, kirim ke Jalan Mawar 5…",
        on_change=hapus_hasil, disabled=sibuk,
    )
    aksi, reset = st.columns([2.2, 1])
    aksi.button("Ekstrak Pesanan", type="primary", icon=":material/auto_awesome:",
                width="stretch", on_click=ajukan, disabled=sibuk, key=f"ekstrak_{sesi.putaran}")
    reset.button("Bersihkan", on_click=isi_chat, args=("",), width="stretch", disabled=sibuk)

with keluaran, st.container(border=True, key="ringkasan"):
    st.subheader("Ringkasan pesanan")
    if sibuk:
        tugas = sesi.proses
        with st.spinner("Membaca pesanan…"):
            if not tugas["mulai"]:
                tugas["mulai"] = True
                try:
                    tugas["hasil"] = ekstraksi_pesanan(tugas["chat"])
                except AnalisisError as error:
                    tugas["galat"] = error.pesan_pengguna
                except Exception:
                    tugas["galat"] = "Pesanan belum bisa dibaca. Silakan coba lagi."
        # Simpan hasil di objek sesi dahulu agar rerun selama menunggu aman.
        if "hasil" in tugas or "galat" in tugas:
            if sesi.pesan == tugas["chat"]:
                if "hasil" in tugas:
                    sesi.hasil = tugas["hasil"]
                else:
                    sesi.galat = tugas["galat"]
            sesi.proses = None
            st.rerun()
    elif "peringatan" in sesi:
        st.warning(sesi.peringatan)
    elif "galat" in sesi:
        st.error(sesi.galat)
    elif "hasil" in sesi:
        tampilkan_ringkasan(sesi.hasil)
    else:
        st.html(
            '<div class="awal"><span aria-hidden="true">☷</span>'
            '<strong>Belum ada ringkasan</strong>'
            '<p>Isi chat lalu klik Ekstrak Pesanan untuk melihat rincian di sini.</p></div>'
        )

st.caption(":material/verified_user: Admin wajib mengonfirmasi rincian pesanan "
           "dan memeriksa pembayaran sebelum memprosesnya.")
