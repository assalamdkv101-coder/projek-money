import streamlit as st
import pandas as pd
from datetime import date
import os

# =====================================
# PENGATURAN HALAMAN
# =====================================

st.set_page_config(
    page_title="MY MONEY",
    page_icon="💰",
    layout="wide"
)

# =====================================
# PENYIMPANAN DATA CSV
# =====================================

FILE_DATA = "data_keuangan.csv"

KOLOM = ["jenis", "nama", "kategori", "jumlah", "tanggal"]


def simpan_data():
    """Menyimpan seluruh transaksi ke file CSV."""
    df = pd.DataFrame(
        st.session_state.transaksi,
        columns=KOLOM
    )

    df.to_csv(FILE_DATA, index=False, encoding="utf-8-sig")


def muat_data():
    """Mengambil data transaksi dari file CSV."""

    if os.path.exists(FILE_DATA):
        try:
            df = pd.read_csv(FILE_DATA)

            if not all(kolom in df.columns for kolom in KOLOM):
                return []

            df = df[KOLOM]
            df["tanggal"] = pd.to_datetime(
                df["tanggal"]
            ).dt.date

            df["jumlah"] = pd.to_numeric(
                df["jumlah"]
            ).astype(int)

            return df.to_dict("records")

        except (pd.errors.EmptyDataError, pd.errors.ParserError,
                ValueError, TypeError):
            return []

    return []


# Memuat data hanya saat aplikasi pertama kali dijalankan
if "transaksi" not in st.session_state:
    st.session_state.transaksi = muat_data()


# =====================================
# FUNGSI-FUNGSI APLIKASI
# =====================================

def format_rupiah(angka):
    return "Rp" + f"{angka:,.0f}".replace(",", ".")


def hitung_total(jenis):
    total = 0

    for item in st.session_state.transaksi:
        if item["jenis"] == jenis:
            total += item["jumlah"]

    return total


def hitung_saldo():
    pemasukan = hitung_total("Pemasukan")
    pengeluaran = hitung_total("Pengeluaran")

    return pemasukan - pengeluaran


def hitung_jumlah_transaksi():
    jumlah = 0
    i = 0

    while i < len(st.session_state.transaksi):
        jumlah += 1
        i += 1

    return jumlah


def tambah_transaksi(jenis, nama, kategori, jumlah, tanggal):

    data_baru = {
        "jenis": jenis,
        "nama": nama,
        "kategori": kategori,
        "jumlah": jumlah,
        "tanggal": tanggal
    }

    st.session_state.transaksi.append(data_baru)

    # Simpan otomatis ke CSV
    simpan_data()


# =====================================
# SIDEBAR / NAVIGASI
# =====================================

with st.sidebar:
    st.title("💰 MY MONEY")

    st.header("Catatan Keuangan Pribadi")

    st.caption("-Menabung Adalah Seni Menyisihkan Uang yang Sebenarnya Sudah Habis-")

    st.divider()

    halaman = st.radio(
        "MENU UTAMA",
        [
            "Dashboard",
            "Pemasukan",
            "Pengeluaran",
            "Riwayat"
        ]
    )

    st.divider()

    st.caption("Kelola keuanganmu dengan mudah!")


# =====================================
# 1. DASHBOARD
# =====================================

if halaman == "Dashboard":

    st.title("📊 Dashboard")

    st.write("Halo! Yuk, cek kondisi keuanganmu hari ini. 👋")

    total_masuk = hitung_total("Pemasukan")
    total_keluar = hitung_total("Pengeluaran")
    saldo = hitung_saldo()
    jumlah_transaksi = hitung_jumlah_transaksi()

    kolom1, kolom2, kolom3, kolom4 = st.columns(4)

    kolom1.metric(
        "💰 Total Saldo",
        format_rupiah(saldo)
    )

    kolom2.metric(
        "📥 Total Pemasukan",
        format_rupiah(total_masuk)
    )

    kolom3.metric(
        "📤 Total Pengeluaran",
        format_rupiah(total_keluar)
    )

    kolom4.metric(
        "📋 Jumlah Transaksi",
        jumlah_transaksi
    )

    st.divider()

    st.subheader("📈 Ringkasan Pengeluaran")

    data_pengeluaran = []

    for item in st.session_state.transaksi:
        if item["jenis"] == "Pengeluaran":
            data_pengeluaran.append({
                "Kategori": item["kategori"],
                "Jumlah": item["jumlah"]
            })

    if len(data_pengeluaran) > 0:

        df = pd.DataFrame(data_pengeluaran)

        ringkasan = df.groupby("Kategori")["Jumlah"].sum()

        st.bar_chart(ringkasan)

    else:
        st.info("Belum ada pengeluaran untuk ditampilkan.")

    st.divider()

    st.subheader("💡 Informasi Keuangan")

    if saldo < 0:
        st.warning(
            "WOIII LU NIAT NGATUR KEUANGAN LU GASI?😡!"
        )

    elif saldo == 0:
        st.info(
            "SUNG AJA PAKEEE😜."
        )

    else:
        st.success(
            
            "PERTAHANKAN BOSQUUU🫡!"
        )


# =====================================
# 2. PEMASUKAN
# =====================================

elif halaman == "Pemasukan":

    st.title("📥 Catat Pemasukan")

    st.write("Masukkan uang yang kamu terima.")

    with st.form("form_pemasukan", clear_on_submit=True):

        nama = st.text_input(
            "Nama pemasukan",
          
        )

        kategori = st.selectbox(
            "Sumber pemasukan",
            [
                "KIPK",
                "Uang saku",
                "Gaji",
                "Hadiah",
                "Usaha",
                "Lainnya"
            ]
        )

        jumlah = st.number_input(
            "Jumlah (Rp)",
            min_value=0,
            step=1000
        )

        tanggal = st.date_input(
            "Tanggal",
            value=date.today()
        )

        kirim = st.form_submit_button(
            "💾 Simpan Pemasukan",
            use_container_width=True
        )

        if kirim:

            if nama.strip() == "":
                st.error("Nama pemasukan belum diisi.")

            elif jumlah <= 0:
                st.error("Jumlah harus lebih dari 0.")

            else:

                tambah_transaksi(
                    "Pemasukan",
                    nama.strip(),
                    kategori,
                    int(jumlah),
                    tanggal
                )

                st.success("Pemasukan berhasil disimpan!")
                st.rerun()


# =====================================
# 3. PENGELUARAN
# =====================================

elif halaman == "Pengeluaran":

    st.title("📤 Catat Pengeluaran")

    st.write("Catat uang yang kamu keluarkan.")

    with st.form("form_pengeluaran", clear_on_submit=True):

        nama = st.text_input(
            "Nama pengeluaran",
            
        )

        kategori = st.selectbox(
            "Kategori pengeluaran",
            [
                "Makanan",
                "Transportasi",
                "Belanja",
                "Pendidikan",
                "Hiburan",
                "Lainnya"
            ]
        )

        jumlah = st.number_input(
            "Jumlah (Rp)",
            min_value=0,
            step=1000
        )

        tanggal = st.date_input(
            "Tanggal",
            value=date.today()
        )

        kirim = st.form_submit_button(
            "💾 Simpan Pengeluaran",
            use_container_width=True
        )

        if kirim:

            if nama.strip() == "":
                st.error("Nama pengeluaran belum diisi.")

            elif jumlah <= 0:
                st.error("Jumlah harus lebih dari 0.")

            else:

                tambah_transaksi(
                    "Pengeluaran",
                    nama.strip(),
                    kategori,
                    int(jumlah),
                    tanggal
                )

                st.success("Pengeluaran berhasil disimpan!")
                st.rerun()


# =====================================
# 4. RIWAYAT TRANSAKSI
# =====================================

elif halaman == "Riwayat":

    st.title("📋 Riwayat Transaksi")

    st.write("Semua pemasukan dan pengeluaranmu ada di sini.")

    if len(st.session_state.transaksi) == 0:

        st.info("Belum ada transaksi.")

    else:

        baris = []

        for nomor, item in enumerate(
            st.session_state.transaksi
        ):

            tanda = "+" if item["jenis"] == "Pemasukan" else "-"

            baris.append({
                "No.": nomor + 1,
                "Tanggal": item["tanggal"].strftime("%d-%m-%Y"),
                "Jenis": item["jenis"],
                "Keterangan": item["nama"],
                "Kategori": item["kategori"],
                "Jumlah": tanda + format_rupiah(item["jumlah"])
            })

        st.dataframe(
            pd.DataFrame(baris),
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("🗑️ Hapus Transaksi")

        pilihan = st.selectbox(
            "Pilih transaksi yang ingin dihapus",

            options=list(range(len(st.session_state.transaksi))),

            format_func=lambda i: (
                f'{st.session_state.transaksi[i]["tanggal"]} - '
                f'{st.session_state.transaksi[i]["nama"]} - '
                f'{format_rupiah(st.session_state.transaksi[i]["jumlah"])}'
            )
        )

        if st.button(
            "🗑️ Hapus Transaksi Terpilih",
            use_container_width=True
        ):

            st.session_state.transaksi.pop(pilihan)

            # Simpan ulang setelah transaksi dihapus
            simpan_data()

            st.success("Transaksi berhasil dihapus!")

            st.rerun()


# =====================================
# BAGIAN PENUTUP
# =====================================

st.divider()

st.caption(
    "Aplikasi Catatan Keuangan Pribadi"
)

st.caption(
    "-Apk ini dibuat oleh kelompok 13-."
)