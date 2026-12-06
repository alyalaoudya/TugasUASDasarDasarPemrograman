import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Smart.office",
    layout="wide"
)
if "barang" not in st.session_state:
    st.session_state.barang = pd.DataFrame(columns=[
        "SKU", "Nama Barang", "Kategori",
        "Harga", "Stok", "Stok Rusak", "Satuan"
    ])
if "Stok Rusak" not in st.session_state.barang.columns:
    st.session_state.barang["Stok Rusak"] = 0

st.session_state.barang["Stok Rusak"] = (
    st.session_state.barang["Stok Rusak"].fillna(0)
)
if "transaksi" not in st.session_state:
    st.session_state.transaksi = pd.DataFrame(columns=[
        "Tanggal", "Jenis", "SKU",
        "Nama Barang", "Jumlah",
        "Keterangan", "Status"
    ])
def rupiah(nilai):
    return "Rp " + f"{nilai:,.0f}".replace(",", ".")



def catat_transaksi(
    jenis, sku, nama, jumlah, keterangan,
    status="-", tanggal=None
):

    transaksi_baru = pd.DataFrame([{
        "Tanggal": (
            tanggal.strftime("%Y-%m-%d")
            if tanggal is not None
            else pd.Timestamp.now().strftime("%Y-%m-%d")
        ),
        "Jenis": jenis,
        "SKU": sku,
        "Nama Barang": nama,
        "Jumlah": jumlah,
        "Keterangan": keterangan,
        "Status": status
    }])

    st.session_state.transaksi = pd.concat(
        [
            st.session_state.transaksi,
            transaksi_baru
        ],
        ignore_index=True
    )


def pilih_barang():
    data = st.session_state.barang

    return st.selectbox(
        "Pilih Barang",
        data["SKU"].tolist(),
        format_func=lambda sku: (
            data.loc[
                data["SKU"] == sku,
                "Nama Barang"
            ].iloc[0] + " (" + sku + ")"
        )
    )

#sidebar
with st.sidebar:

    st.title("SmartOffice")
    st.subheader("Inventory System")

    st.divider()
with st.sidebar:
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

#data statistik
barang = st.session_state.barang
transaksi = st.session_state.transaksi

total_barang = len(barang)

total_stok = (
    barang["Stok"].sum()
    if not barang.empty else 0
)
total_stok_rusak = (
    barang["Stok Rusak"].sum()
    if not barang.empty else 0
)

total_masuk = (
    transaksi.loc[
        transaksi["Jenis"] == "Pemasukan",
        "Jumlah"
    ].sum()
    if not transaksi.empty else 0
)

total_keluar = (
    transaksi.loc[
        transaksi["Jenis"] == "Pengeluaran",
        "Jumlah"
    ].sum()
    if not transaksi.empty else 0
)

#halaman beranda
if menu == "Beranda":

    st.title("SmartOffice")

    st.write(
        "Selamat datang di SmartOffice ."
    )

    st.write(
        "Aplikasi ini digunakan untuk mengelola persediaan "
        "barang, pemasukan, pengeluaran, dan pengembalian "
        "barang di dalam gudang."
    )

    st.divider()

    st.subheader("Ringkasan Gudang")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Jenis Barang", total_barang)
    col2.metric("Stok Tersedia", int(total_stok))
    col3.metric("Stok Rusak", int(total_stok_rusak))
    col4.metric("Barang Masuk", int(total_masuk))
    col5.metric("Barang Keluar", int(total_keluar))

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Grafik Pergerakan Barang")

        if not transaksi.empty:

            grafik = transaksi[
                transaksi["Jenis"].isin(
                    ["Pemasukan", "Pengeluaran"]
                )
            ].groupby("Jenis")["Jumlah"].sum()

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
                hide_index=True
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

#halaman inventory
elif menu == "Inventory":

    st.title("Inventory")

    tab1, tab2, tab3, tab4, tab5= st.tabs([
        "Daftar Barang",
        "Penerimaan Barang",
        "Edit / Hapus",
        "Keluar Barang",
        "Return Barang"
    ])

    # DAFTAR BARANG
    with tab1:

        st.subheader("Daftar Persediaan")

        pencarian = st.text_input(
            "Cari nama atau kode barang"
        )

        data = st.session_state.barang.copy()

        if pencarian:

            data = data[
                data["Nama Barang"].str.contains(
                    pencarian,
                    case=False,
                    na=False
                )
                |
                data["SKU"].str.contains(
                    pencarian,
                    case=False,
                    na=False
                )
            ]

        st.dataframe(
            data,
            use_container_width=True,
            hide_index=True
        )


    # ==========================================
    # PENERIMAAN BARANG
    # ==========================================
    with tab2:

        st.subheader("Penerimaan Barang")

        with st.form("form_penerimaan_barang"):

            data = st.session_state.barang

            # Pilihan jenis penerimaan
            pilihan = (
                ["Barang Baru"]
                if data.empty
                else ["Barang Baru", "Barang Terdaftar"]
            )

            jenis_penerimaan = st.selectbox(
                "Jenis Penerimaan",
                pilihan
            )

            tanggal = st.date_input("Tanggal Penerimaan")

            # Jika barang baru
            if jenis_penerimaan == "Barang Baru":

                st.info(
                    "Isi identitas barang yang belum terdaftar."
                )

                sku = st.text_input("Kode Barang / SKU")

                nama = st.text_input("Nama Barang")

                col1, col2 = st.columns(2)

                with col1:

                    kategori = st.selectbox(
                        "Kategori",
                        [
                            "Elektronik",
                            "Peralatan",
                            "ATK",
                            "Lainnya"
                        ]
                    )

                    harga = st.number_input(
                        "Harga Barang",
                        min_value=0,
                        step=1000
                    )

                with col2:

                    satuan = st.selectbox(
                        "Satuan",
                        [
                            "Pcs",
                            "Unit",
                            "Box",
                            "Kg",
                            "Meter"
                        ]
                    )

            # Jika barang sudah terdaftar
            else:

                st.info(
                    "Pilih barang yang sudah tersedia "
                    "di database."
                )

                sku = st.selectbox(
                    "Pilih Barang",
                    data["SKU"].tolist(),
                    format_func=lambda kode: (
                        data.loc[
                            data["SKU"] == kode,
                            "Nama Barang"
                        ].iloc[0] + " (" + kode + ")"
                    )
                )

            st.divider()

            # Informasi penerimaan
            st.subheader("Informasi Penerimaan")

            jumlah = st.number_input(
                "Jumlah Barang Diterima",
                min_value=1,
                step=1
            )

            pemasok = st.text_input("Asal Pemasok")

            keterangan = st.text_area("Keterangan")

            simpan = st.form_submit_button(
                "Simpan Penerimaan Barang",
                use_container_width=True
            )

            # Proses penyimpanan
            if simpan:

                if jenis_penerimaan == "Barang Baru":

                    if not sku.strip() or not nama.strip():

                        st.error(
                            "Kode dan nama barang wajib diisi."
                        )

                    elif sku.strip() in (
                        st.session_state.barang["SKU"]
                        .astype(str).str.strip().values
                    ):

                        st.error(
                            "Kode barang sudah terdaftar. "
                            "Silakan pilih Barang Terdaftar."
                        )

                    else:

                        # Membuat data barang baru
                        barang_baru = pd.DataFrame([{
                            "SKU": sku.strip(),
                            "Nama Barang": nama.strip(),
                            "Kategori": kategori,
                            "Harga": harga,
                            "Stok": int(jumlah),
                            "Stok Rusak": 0,
                            "Satuan": satuan
                        }])

                        st.session_state.barang = pd.concat(
                            [
                                st.session_state.barang,
                                barang_baru
                            ],
                            ignore_index=True
                        )

                        # Mencatat transaksi pemasukan
                        catat_transaksi(
                            "Pemasukan",
                            sku.strip(),
                            nama.strip(),
                            int(jumlah),
                            f"Pemasok: {pemasok}. {keterangan}",
                            tanggal=tanggal
                        )

                        st.success(
                            "Barang baru berhasil didaftarkan "
                            "dan penerimaan berhasil dicatat!"
                        )

                        st.rerun()

                else:

                    # Mencari barang yang sudah terdaftar
                    indeks = st.session_state.barang.index[
                        st.session_state.barang["SKU"] == sku
                    ][0]

                    nama = st.session_state.barang.loc[
                        indeks, "Nama Barang"
                    ]

                    # Menambahkan stok barang
                    st.session_state.barang.loc[
                        indeks, "Stok"
                    ] += int(jumlah)

                    # Mencatat transaksi pemasukan
                    catat_transaksi(
                        "Pemasukan",
                        sku,
                        nama,
                        int(jumlah),
                        f"Pemasok: {pemasok}. {keterangan}"
                    )

                    st.success(
                        "Stok berhasil ditambahkan "
                        "dan penerimaan berhasil dicatat!"
                    )

                    st.rerun()

    # EDIT DAN HAPUS
    with tab3:

        data = st.session_state.barang

        if not data.empty:

            sku = pilih_barang()

            indeks = st.session_state.barang.index[
                st.session_state.barang["SKU"] == sku
            ][0]

            barang_pilih = st.session_state.barang.loc[indeks]

            with st.form("edit_barang"):

                nama = st.text_input(
                    "Nama Barang",
                    value=barang_pilih["Nama Barang"]
                )

                kategori = st.selectbox(
                    "Kategori",
                    ["Elektronik", "Peralatan", "ATK", "Lainnya"],
                    index=(
                        ["Elektronik", "Peralatan", "ATK", "Lainnya"]
                        .index(barang_pilih["Kategori"])
                    )
                )

                harga = st.number_input(
                    "Harga Barang",
                    min_value=0,
                    value=int(barang_pilih["Harga"])
                )

                satuan = st.selectbox(
                    "Satuan",
                    ["Pcs", "Unit", "Box", "Kg", "Meter"],
                    index=(
                        ["Pcs", "Unit", "Box", "Kg", "Meter"]
                        .index(barang_pilih["Satuan"])
                    )
                )

                update = st.form_submit_button(
                    "Update Barang"
                )

                if update:

                    if not nama.strip():
                        st.error("Nama barang wajib diisi.")

                    else:

                        st.session_state.barang.loc[
                            indeks, "Nama Barang"
                        ] = nama.strip()

                        st.session_state.barang.loc[
                            indeks, "Kategori"
                        ] = kategori

                        st.session_state.barang.loc[
                            indeks, "Harga"
                        ] = harga

                        st.session_state.barang.loc[
                            indeks, "Satuan"
                        ] = satuan

                        st.success("Data berhasil diperbarui.")
                        st.rerun()

            st.divider()

            if st.button("Hapus Barang"):

                st.session_state.konfirmasi_hapus = sku

            if st.session_state.get("konfirmasi_hapus") == sku:

                st.warning("Yakin ingin menghapus barang ini?")

                col1, col2 = st.columns(2)

                with col1:

                    if st.button("Ya, Hapus"):

                        st.session_state.barang = (
                            st.session_state.barang[
                                st.session_state.barang["SKU"] != sku
                            ].reset_index(drop=True)
                        )

                        del st.session_state.konfirmasi_hapus

                        st.success("Barang berhasil dihapus.")
                        st.rerun()

                with col2:

                    if st.button("Batal"):

                        del st.session_state.konfirmasi_hapus
                        st.rerun()

        else:
            st.info("Belum ada barang.")

    with tab4:
        st.subheader("Keluar Barang")

        data = st.session_state.barang

        if not data.empty:

            with st.form("form_Keluar Barang"):

                tanggal = st.date_input("Tanggal Keluar")

                sku = pilih_barang()

                indeks = st.session_state.barang.index[
                    st.session_state.barang["SKU"] == sku
                ][0]

                stok = int(
                    st.session_state.barang.loc[indeks, "Stok"]
                )

                st.info(f"Stok tersedia: {stok}")

                jumlah = st.number_input(
                    "Jumlah Barang Keluar",
                    min_value=1,
                    max_value=max(1, stok),
                    step=1
                )

                tujuan = st.text_input("Tujuan keluar")

                keterangan = st.text_area("Keterangan")

                simpan = st.form_submit_button(
                    "Simpan Pengeluaran"
                )

                if simpan:

                    if jumlah > stok:

                        st.error("Stok tidak mencukupi.")

                    else:

                        nama = st.session_state.barang.loc[
                            indeks, "Nama Barang"
                        ]

                        st.session_state.barang.loc[
                            indeks, "Stok"
                        ] -= jumlah

                        catat_transaksi(
                            "Pengeluaran",
                            sku,
                            nama,
                            jumlah,
                            f"Tujuan: {tujuan}. {keterangan}"
                        )

                        st.success("Pengeluaran berhasil dicatat!")
                        st.rerun()

        else:
            st.warning("Belum ada barang.")

    

    # ==========================================
    # RETURN BARANG
    # ==========================================
    with tab5:

        st.subheader("Return Barang")

        data = st.session_state.barang

        if not data.empty:

            with st.form("form_return"):

                tanggal = st.date_input("Tanggal Return")

                sku = pilih_barang()

                indeks = st.session_state.barang.index[
                    st.session_state.barang["SKU"] == sku
                ][0]

                nama = st.session_state.barang.loc[
                    indeks, "Nama Barang"
                ]

                stok_tersedia = int(
                    st.session_state.barang.loc[
                        indeks, "Stok"
                    ]
                )

                stok_rusak = int(
                    st.session_state.barang.loc[
                        indeks, "Stok Rusak"
                    ]
                )

                # Informasi stok
                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Stok Tersedia", stok_tersedia)

                with col2:
                    st.metric("Stok Rusak", stok_rusak)

                st.divider()

                jumlah = st.number_input(
                    "Jumlah Barang Return",
                    min_value=1,
                    step=1
                )

                alasan = st.text_area(
                    "Alasan Pengembalian"
                )

                status = st.selectbox(
                    "Kondisi Barang",
                    ["Layak Jual", "Rusak"]
                )

                simpan = st.form_submit_button(
                    "Simpan Return",
                    use_container_width=True
                )

                if simpan:

                    if status == "Layak Jual":

                        st.session_state.barang.loc[
                            indeks, "Stok"
                        ] += int(jumlah)

                    elif status == "Rusak":

                        st.session_state.barang.loc[
                            indeks, "Stok Rusak"
                        ] += int(jumlah)

                    catat_transaksi(
                        "Return",
                        sku,
                        nama,
                        int(jumlah),
                        alasan,
                        status,
                        tanggal=tanggal
                    )

                    st.success(
                        "Return barang berhasil dicatat!"
                    )

                    st.rerun()

        else:
            st.warning("Belum ada barang.")



#halaman laporan
elif menu == "Laporan":

    st.title("Laporan Inventory")

    tab1, tab2 = st.tabs([
        "Riwayat Transaksi",
        "Rekap Stok"
    ])

    # RIWAYAT TRANSAKSI
    with tab1:

        data = st.session_state.transaksi.copy()

        if not data.empty:

            jenis = st.selectbox(
                "Filter Jenis Transaksi",
                ["Semua", "Pemasukan", "Pengeluaran", "Return"]
            )

            if jenis != "Semua":

                data = data[
                    data["Jenis"] == jenis
                ]

            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )

            st.write("Total Transaksi:", len(data))

            st.download_button(
                "Download CSV",
                data=data.to_csv(index=False).encode("utf-8"),
                file_name="laporan_transaksi.csv",
                mime="text/csv"
            )

        else:
            st.info("Belum ada transaksi.")

    # REKAP STOK
    with tab2:

        data = st.session_state.barang.copy()

        if not data.empty:

            data["Nilai Persediaan"] = (
                data["Harga"] * data["Stok"]
            )

            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )

            total_nilai = data["Nilai Persediaan"].sum()

            st.metric(
                "Total Nilai Persediaan",
                rupiah(total_nilai)
            )

            st.download_button(
                "Download Rekap CSV",
                data=data.to_csv(index=False).encode("utf-8"),
                file_name="rekap_stok.csv",
                mime="text/csv"
            )

        else:
            st.info("Belum ada barang.")

#footer
st.divider()

st.caption(
    "Inventory Management System | SmartOffice"
)