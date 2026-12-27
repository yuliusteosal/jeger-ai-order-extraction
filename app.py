"""Antarmuka admin JEGER. Kontrak pesanan dan akses Gemini ada di core.py."""

from html import escape
from pathlib import Path

import streamlit as st

from core import KATALOG, TIDAK_DIKETAHUI, ekstraksi_pesanan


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
    st.session_state.pop("hasil", None)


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
              on_click=isi_chat, args=(CONTOH,))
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
        on_change=hapus_hasil,
    )
    aksi, reset = st.columns([2.2, 1])
    proses = aksi.button("Ekstrak Pesanan", type="primary", icon=":material/auto_awesome:",
                         width="stretch")
    reset.button("Bersihkan", on_click=isi_chat, args=("",), width="stretch")

with keluaran, st.container(border=True, key="ringkasan"):
    st.subheader("Ringkasan pesanan")
    if proses:
        hapus_hasil()
        if not pesan.strip():
            st.warning("Chat masih kosong. Tempel pesan pelanggan atau gunakan contoh pesanan.")
        else:
            with st.spinner("Membaca pesanan…"):
                try:
                    st.session_state.hasil = ekstraksi_pesanan(pesan)
                except Exception:
                    # Jangan tampilkan rincian koneksi atau kredensial dari SDK.
                    st.error("Pesanan belum bisa dibaca. Periksa koneksi dan coba lagi. "
                             "Jika masih gagal, minta pengelola memeriksa akses Gemini.")
    if "hasil" in st.session_state:
        tampilkan_ringkasan(st.session_state.hasil)
    elif not proses:
        st.html(
            '<div class="awal"><span aria-hidden="true">☷</span>'
            '<strong>Belum ada ringkasan</strong>'
            '<p>Isi chat lalu klik Ekstrak Pesanan untuk melihat rincian di sini.</p></div>'
        )

st.caption(":material/verified_user: Admin wajib mengonfirmasi rincian pesanan "
           "dan memeriksa pembayaran sebelum memprosesnya.")
