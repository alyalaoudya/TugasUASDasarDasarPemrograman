import streamlit as st
import pandas as pd

st.set_page_config(page_title="Smart.office", layout="wide")

KATEGORI_LIST = ["Elektronik", "Peralatan", "ATK", "Lainnya"]
SATUAN_LIST = ["Pcs", "Unit", "Box", "Kg", "Meter"]

KOLOM_BARANG = [
    "SKU",
    "Nama Barang",
    "Kategori",
    "Harga",
    "Stok",
    "Stok Rusak",
    "Satuan",
]

KOLOM_TRANSAKSI = [
    "Tanggal",
    "Jenis",
    "SKU",
    "Nama Barang",
    "Jumlah",
    "Keterangan",
    "Status",
]


def normalisasi_barang(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in KOLOM_BARANG:
        if col not in df.columns:
            df[col] = 0 if col in ["Harga", "Stok", "Stok Rusak"] else ""

    df = df[KOLOM_BARANG]
    df["SKU"] = df["SKU"].astype(str).str.strip()
    df["Nama Barang"] = df["Nama Barang"].astype(str).str.strip()
    df["Kategori"] = df["Kategori"].astype(str).str.strip()
    df["Satuan"] = df["Satuan"].astype(str).str.strip()

    for num_col in ["Harga", "Stok", "Stok Rusak"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce").fillna(0).astype(int)

    return df


if "barang" not in st.session_state:
    st.session_state.barang = pd.DataFrame(columns=KOLOM_BARANG)
else:
    st.session_state.barang = normalisasi_barang(st.session_state.barang)

if "transaksi" not in st.session_state:
    st.session_state.transaksi = pd.DataFrame(columns=KOLOM_TRANSAKSI)


def rupiah(nilai):
    return "Rp " + f"{int(nilai):,.0f}".replace(",", ".")


def catat_transaksi(jenis, sku, nama, jumlah, keterangan, status="-", tanggal=None):
    tgl_str = (
        tanggal.strftime("%Y-%m-%d")
        if tanggal is not None
        else pd.Timestamp.now().strftime("%Y-%m-%d")
    )
    transaksi_baru = pd.DataFrame(
        [
            {
                "Tanggal": tgl_str,
                "Jenis": jenis,
                "SKU": str(sku).strip(),
                "Nama Barang": str(nama).strip(),
                "Jumlah": int(jumlah),
                "Keterangan": str(keterangan).strip(),
                "Status": status,
            }
        ]
    )
    st.session_state.transaksi = pd.concat(
        [st.session_state.transaksi, transaksi_baru], ignore_index=True
    )


def pilih_barang(label="Pilih Barang", key_prefix="pilih_barang"):
    data = st.session_state.barang
    sku_list = data["SKU"].tolist()
    nama_map = dict(zip(data["SKU"], data["Nama Barang"]))
    return st.selectbox(
        label,
        sku_list,
        format_func=lambda sku: f"{nama_map.get(sku, '')} ({sku})",
        key=f"{key_prefix}_selectbox",
    )


# SIDEBAR
with st.sidebar:
    st.title("SmartOffice")
    st.subheader("Inventory System")
    st.divider()
    st.title("MENU UTAMA")
    if st.button("Beranda", use_container_width=True):
        st.session_state.menu = "Beranda"
    if st.button("Inventory", use_container_width=True):
        st.session_state.menu = "Inventory"
    if st.button("Laporan", use_container_width=True):
        st.session_state.menu = "Laporan"

if "menu" not in st.session_state:
    st.session_state.menu = "Beranda"

menu = st.session_state.menu
barang = normalisasi_barang(st.session_state.barang)
st.session_state.barang = barang
transaksi = st.session_state.transaksi

total_barang = len(barang)
total_stok = int(barang["Stok"].sum()) if not barang.empty else 0
total_stok_rusak = int(barang["Stok Rusak"].sum()) if not barang.empty else 0
total_masuk = (
    int(transaksi.loc[transaksi["Jenis"] == "Pemasukan", "Jumlah"].sum())
    if not transaksi.empty
    else 0
)
total_keluar = (
    int(transaksi.loc[transaksi["Jenis"] == "Pengeluaran", "Jumlah"].sum())
    if not transaksi.empty
    else 0
)

# HALAMAN BERANDA
if menu == "Beranda":
    st.title("SmartOffice")
    st.write("Selamat datang di SmartOffice.")
    st.write(
        "Aplikasi ini digunakan untuk mengelola persediaan "
        "barang, pemasukan, pengeluaran, dan pengembalian "
        "barang di dalam gudang."
    )
    st.divider()
    st.subheader("Ringkasan Gudang")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Jenis Barang", total_barang)
    col2.metric("Stok Tersedia", total_stok)
    col3.metric("Stok Rusak", total_stok_rusak)
    col4.metric("Barang Masuk", total_masuk)
    col5.metric("Barang Keluar", total_keluar)

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Grafik Pergerakan Barang")
        if not transaksi.empty:
            grafik = (
                transaksi[transaksi["Jenis"].isin(["Pemasukan", "Pengeluaran"])]
                .groupby("Jenis")["Jumlah"]
                .sum()
            )
            if not grafik.empty:
                st.bar_chart(grafik)
            else:
                st.info("Belum ada data grafik.")
        else:
            st.info("Belum ada transaksi.")

    with col2:
        st.subheader("Aktivitas Terbaru")
        if not transaksi.empty:
            st.dataframe(
                transaksi.tail(5).iloc[::-1],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Belum ada aktivitas.")

    st.divider()
    st.subheader("Informasi Gudang")
    st.info(
        "Gudang merupakan tempat penyimpanan barang yang "
        "berfungsi menjaga ketersediaan persediaan. "
        "Pengelolaan inventory yang baik membantu perusahaan "
        "mengontrol stok, mengurangi kesalahan pencatatan, "
        "dan meningkatkan efisiensi operasional."
    )

# HALAMAN INVENTORY
elif menu == "Inventory":
    st.title("Inventory")
    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "Daftar Barang",
            "Penerimaan Barang",
            "Edit / Hapus",
            "Keluar Barang",
            "Return Barang",
        ]
    )

    # DAFTAR BARANG
    with tab1:
        st.subheader("Daftar Persediaan")
        pencarian = st.text_input("Cari nama atau kode barang", key="cari_barang")
        data = st.session_state.barang.copy()
        if pencarian:
            data = data[
                data["Nama Barang"].str.contains(pencarian, case=False, na=False)
                | data["SKU"].str.contains(pencarian, case=False, na=False)
            ]
        st.dataframe(data, use_container_width=True, hide_index=True)

    # PENERIMAAN BARANG
    with tab2:
        st.subheader("Penerimaan Barang")
        data = st.session_state.barang
        pilihan = ["Barang Baru"] if data.empty else ["Barang Baru", "Barang Terdaftar"]

        # Diletakkan di luar form agar tampilan form langsung berubah saat dipilih
        jenis_penerimaan = st.selectbox(
            "Jenis Penerimaan", pilihan, key="jenis_penerimaan_select"
        )

        sku_terdaftar = None
        if jenis_penerimaan == "Barang Terdaftar":
            st.info("Pilih barang yang sudah tersedia di daftar persediaan.")
            sku_terdaftar = pilih_barang(
                "Pilih Barang", key_prefix="penerimaan_terdaftar"
            )

        with st.form("form_penerimaan_barang", clear_on_submit=True):
            tanggal = st.date_input("Tanggal Penerimaan")

            if jenis_penerimaan == "Barang Baru":
                st.info("Isi identitas barang yang belum terdaftar.")
                sku_baru = st.text_input("Kode Barang / SKU")
                nama_baru = st.text_input("Nama Barang")
                col1, col2 = st.columns(2)
                with col1:
                    kategori_baru = st.selectbox("Kategori", KATEGORI_LIST)
                    harga_baru = st.number_input("Harga Barang", min_value=0, step=1000)
                with col2:
                    satuan_baru = st.selectbox("Satuan", SATUAN_LIST)

            st.divider()
            st.subheader("Informasi Penerimaan")
            jumlah = st.number_input("Jumlah Barang Diterima", min_value=1, step=1)
            pemasok = st.text_input("Asal Pemasok")
            keterangan = st.text_area("Keterangan")
            simpan = st.form_submit_button(
                "Simpan Penerimaan Barang", use_container_width=True
            )

            if simpan:
                catatan_lengkap = f"Pemasok: {pemasok.strip() or '-'}. {keterangan.strip()}"
                if jenis_penerimaan == "Barang Baru":
                    sku_bersih = sku_baru.strip()
                    nama_bersih = nama_baru.strip()
                    daftar_sku = (
                        st.session_state.barang["SKU"].astype(str).str.strip().tolist()
                    )

                    if not sku_bersih or not nama_bersih:
                        st.error("Kode dan nama barang wajib diisi.")
                    elif sku_bersih in daftar_sku:
                        st.error(
                            "Kode barang sudah terdaftar. Silakan pilih Barang Terdaftar."
                        )
                    else:
                        barang_baru = pd.DataFrame(
                            [
                                {
                                    "SKU": sku_bersih,
                                    "Nama Barang": nama_bersih,
                                    "Kategori": kategori_baru,
                                    "Harga": int(harga_baru),
                                    "Stok": int(jumlah),
                                    "Stok Rusak": 0,
                                    "Satuan": satuan_baru,
                                }
                            ]
                        )
                        st.session_state.barang = normalisasi_barang(
                            pd.concat(
                                [st.session_state.barang, barang_baru],
                                ignore_index=True,
                            )
                        )
                        catat_transaksi(
                            "Pemasukan",
                            sku_bersih,
                            nama_bersih,
                            int(jumlah),
                            catatan_lengkap,
                            tanggal=tanggal,
                        )
                        st.success(
                            "Barang baru berhasil didaftarkan dan penerimaan berhasil dicatat!"
                        )
                        st.rerun()
                else:
                    mask = st.session_state.barang["SKU"] == sku_terdaftar
                    if mask.any():
                        idx = st.session_state.barang.index[mask][0]
                        nama_barang = st.session_state.barang.loc[idx, "Nama Barang"]
                        st.session_state.barang.loc[idx, "Stok"] = int(
                            st.session_state.barang.loc[idx, "Stok"]
                        ) + int(jumlah)
                        catat_transaksi(
                            "Pemasukan",
                            sku_terdaftar,
                            nama_barang,
                            int(jumlah),
                            catatan_lengkap,
                            tanggal=tanggal,
                        )
                        st.success(
                            "Stok berhasil ditambahkan dan penerimaan berhasil dicatat!"
                        )
                        st.rerun()
                    else:
                        st.error("Barang tidak ditemukan.")

    # EDIT DAN HAPUS
    with tab3:
        data = st.session_state.barang
        if not data.empty:
            sku = pilih_barang("Pilih Barang untuk Diedit / Dihapus", key_prefix="edit_hapus")
            mask = st.session_state.barang["SKU"] == sku
            if mask.any():
                indeks = st.session_state.barang.index[mask][0]
                barang_pilih = st.session_state.barang.loc[indeks]

                kat_val = str(barang_pilih["Kategori"])
                kat_idx = KATEGORI_LIST.index(kat_val) if kat_val in KATEGORI_LIST else 0

                sat_val = str(barang_pilih["Satuan"])
                sat_idx = SATUAN_LIST.index(sat_val) if sat_val in SATUAN_LIST else 0

                with st.form(f"edit_barang_{sku}"):
                    nama_edit = st.text_input(
                        "Nama Barang", value=str(barang_pilih["Nama Barang"])
                    )
                    kategori_edit = st.selectbox(
                        "Kategori", KATEGORI_LIST, index=kat_idx
                    )
                    harga_edit = st.number_input(
                        "Harga Barang",
                        min_value=0,
                        step=1000,
                        value=int(barang_pilih["Harga"]),
                    )
                    satuan_edit = st.selectbox("Satuan", SATUAN_LIST, index=sat_idx)
                    update = st.form_submit_button("Update Barang")

                    if update:
                        if not nama_edit.strip():
                            st.error("Nama barang wajib diisi.")
                        else:
                            st.session_state.barang.loc[indeks, "Nama Barang"] = (
                                nama_edit.strip()
                            )
                            st.session_state.barang.loc[indeks, "Kategori"] = (
                                kategori_edit
                            )
                            st.session_state.barang.loc[indeks, "Harga"] = int(
                                harga_edit
                            )
                            st.session_state.barang.loc[indeks, "Satuan"] = satuan_edit
                            st.session_state.barang = normalisasi_barang(
                                st.session_state.barang
                            )
                            st.success("Data berhasil diperbarui.")
                            st.rerun()

                st.divider()
                if st.button("Hapus Barang", key=f"btn_hapus_{sku}"):
                    st.session_state.konfirmasi_hapus = sku

                if st.session_state.get("konfirmasi_hapus") == sku:
                    st.warning(
                        f"Yakin ingin menghapus **{barang_pilih['Nama Barang']} ({sku})**?"
                    )
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("Ya, Hapus", key=f"ya_hapus_{sku}"):
                            st.session_state.barang = st.session_state.barang[
                                st.session_state.barang["SKU"] != sku
                            ].reset_index(drop=True)
                            st.session_state.pop("konfirmasi_hapus", None)
                            st.success("Barang berhasil dihapus.")
                            st.rerun()
                    with col2:
                        if st.button("Batal", key=f"batal_hapus_{sku}"):
                            st.session_state.pop("konfirmasi_hapus", None)
                            st.rerun()
        else:
            st.info("Belum ada barang.")

    # KELUAR BARANG
    with tab4:
        st.subheader("Keluar Barang")
        data = st.session_state.barang
        if not data.empty:
            sku_keluar = pilih_barang("Pilih Barang Keluar", key_prefix="keluar_barang")
            mask_keluar = st.session_state.barang["SKU"] == sku_keluar
            idx_keluar = st.session_state.barang.index[mask_keluar][0]
            stok_tersedia_keluar = int(st.session_state.barang.loc[idx_keluar, "Stok"])
            nama_keluar = st.session_state.barang.loc[idx_keluar, "Nama Barang"]

            st.info(f"Stok tersedia untuk **{nama_keluar}**: {stok_tersedia_keluar}")

            with st.form(f"form_keluar_barang_{sku_keluar}", clear_on_submit=True):
                tanggal = st.date_input("Tanggal Keluar")
                jumlah = st.number_input(
                    "Jumlah Barang Keluar",
                    min_value=1,
                    max_value=max(1, stok_tersedia_keluar),
                    step=1,
                )
                tujuan = st.text_input("Tujuan Keluar")
                keterangan = st.text_area("Keterangan")
                simpan = st.form_submit_button("Simpan Pengeluaran")

                if simpan:
                    if stok_tersedia_keluar <= 0 or jumlah > stok_tersedia_keluar:
                        st.error("Stok tidak mencukupi.")
                    else:
                        st.session_state.barang.loc[idx_keluar, "Stok"] = (
                            stok_tersedia_keluar - int(jumlah)
                        )
                        catatan_keluar = (
                            f"Tujuan: {tujuan.strip() or '-'}. {keterangan.strip()}"
                        )
                        catat_transaksi(
                            "Pengeluaran",
                            sku_keluar,
                            nama_keluar,
                            int(jumlah),
                            catatan_keluar,
                            tanggal=tanggal,
                        )
                        st.success("Pengeluaran berhasil dicatat!")
                        st.rerun()
        else:
            st.warning("Belum ada barang.")

    # RETURN BARANG
    with tab5:
        st.subheader("Return Barang")
        data = st.session_state.barang
        if not data.empty:
            # Di luar form agar metrik stok langsung update saat barang diganti
            sku_return = pilih_barang("Pilih Barang Return", key_prefix="return_barang")
            mask_return = st.session_state.barang["SKU"] == sku_return
            idx_return = st.session_state.barang.index[mask_return][0]
            nama_return = st.session_state.barang.loc[idx_return, "Nama Barang"]
            stok_tersedia = int(st.session_state.barang.loc[idx_return, "Stok"])
            stok_rusak = int(st.session_state.barang.loc[idx_return, "Stok Rusak"])

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Stok Tersedia", stok_tersedia)
            with col2:
                st.metric("Stok Rusak", stok_rusak)

            st.divider()
            with st.form(f"form_return_{sku_return}", clear_on_submit=True):
                tanggal = st.date_input("Tanggal Return")
                jumlah = st.number_input("Jumlah Barang Return", min_value=1, step=1)
                alasan = st.text_area("Alasan Pengembalian")
                status = st.selectbox("Kondisi Barang", ["Layak Jual", "Rusak"])
                simpan = st.form_submit_button(
                    "Simpan Return", use_container_width=True
                )

                if simpan:
                    if status == "Layak Jual":
                        st.session_state.barang.loc[idx_return, "Stok"] = (
                            stok_tersedia + int(jumlah)
                        )
                    elif status == "Rusak":
                        st.session_state.barang.loc[idx_return, "Stok Rusak"] = (
                            stok_rusak + int(jumlah)
                        )

                    catat_transaksi(
                        "Return",
                        sku_return,
                        nama_return,
                        int(jumlah),
                        alasan.strip() or "-",
                        status,
                        tanggal=tanggal,
                    )
                    st.success("Return barang berhasil dicatat!")
                    st.rerun()
        else:
            st.warning("Belum ada barang.")

# HALAMAN LAPORAN
elif menu == "Laporan":
    st.title("Laporan Inventory")
    tab1, tab2 = st.tabs(["Riwayat Transaksi", "Rekap Stok"])

    with tab1:
        data = st.session_state.transaksi.copy()
        if not data.empty:
            jenis = st.selectbox(
                "Filter Jenis Transaksi",
                ["Semua", "Pemasukan", "Pengeluaran", "Return"],
            )
            if jenis != "Semua":
                data = data[data["Jenis"] == jenis]
            st.dataframe(data, use_container_width=True, hide_index=True)
            st.write("Total Transaksi:", len(data))
            st.download_button(
                "Download CSV",
                data=data.to_csv(index=False).encode("utf-8"),
                file_name="laporan_transaksi.csv",
                mime="text/csv",
            )
        else:
            st.info("Belum ada transaksi.")

    with tab2:
        data = st.session_state.barang.copy()
        if not data.empty:
            data["Nilai Persediaan"] = data["Harga"] * data["Stok"]
            st.dataframe(data, use_container_width=True, hide_index=True)
            total_nilai = data["Nilai Persediaan"].sum()
            st.metric("Total Nilai Persediaan", rupiah(total_nilai))
            st.download_button(
                "Download Rekap CSV",
                data=data.to_csv(index=False).encode("utf-8"),
                file_name="rekap_stok.csv",
                mime="text/csv",
            )
        else:
            st.info("Belum ada barang.")

# FOOTER
st.divider()
st.caption("Inventory Management System | SmartOffice")
