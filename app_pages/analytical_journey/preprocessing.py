
import streamlit as st

from src.components.layout import page_header
from src.data.loader import load_laptop_data
from src.data.preprocessing import (
    prepare_laptop_data,
    get_data_quality_summary,
    get_constant_columns,
)


def render() -> None:
    # Header halaman
    page_header(
        "Data Preprocessing",
        "Tahapan persiapan dan pemeriksaan kualitas data sebelum analisis."
    )

    # Memuat dataset
    try:
        raw_df = load_laptop_data()
    except FileNotFoundError as error:
        st.error(str(error))
        return

    # Melakukan preprocessing tanpa mengubah raw data
    processed_df = prepare_laptop_data(raw_df)

    # ==========================================
    # 1. OVERVIEW PREPROCESSING
    # ==========================================

    st.subheader("Preprocessing Overview")

    st.write(
        "Proses preprocessing dilakukan untuk menyiapkan dataset "
        "agar lebih mudah digunakan dalam analisis selanjutnya."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Jumlah Data Awal",
        f"{len(raw_df):,}"
    )

    col2.metric(
        "Jumlah Data Setelah Preprocessing",
        f"{len(processed_df):,}"
    )

    col3.metric(
        "Jumlah Variabel",
        f"{processed_df.shape[1]:,}"
    )

    st.divider()

    # ==========================================
    # 2. MISSING VALUE HANDLING
    # ==========================================

    st.subheader("Missing Value Handling")

    # Menghitung jumlah missing sebelum dan sesudah preprocessing
    missing_raw = int(raw_df.isna().sum().sum())
    missing_processed = int(processed_df.isna().sum().sum())

    placeholder_count = int(
        raw_df.eq("Tidak Diketahui").sum().sum()
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Missing Sebelum",
        f"{missing_raw:,}"
    )

    col2.metric(
        "Placeholder Ditemukan",
        f"{placeholder_count:,}"
    )

    col3.metric(
        "Missing Setelah",
        f"{missing_processed:,}",
        delta=f"+{missing_processed - missing_raw:,}"
    )

    st.info(
        "Nilai dengan penanda 'Tidak Diketahui' diseragamkan "
        "menjadi missing value (pd.NA). Data asli tetap dipertahankan "
        "dan tidak ditimpa."
    )

    st.divider()

    # ==========================================
    # 3. DUPLICATE CHECK
    # ==========================================

    st.subheader("Duplicate Data Check")

    duplicate_raw = int(raw_df.duplicated().sum())
    duplicate_processed = int(processed_df.duplicated().sum())

    col1, col2 = st.columns(2)

    col1.metric(
        "Duplikasi Data Awal",
        f"{duplicate_raw:,}"
    )

    col2.metric(
        "Duplikasi Setelah Preprocessing",
        f"{duplicate_processed:,}"
    )

    st.caption(
        "Pemeriksaan dilakukan terhadap duplikasi seluruh baris data."
    )

    st.divider()

    # ==========================================
    # 4. CONSTANT COLUMNS
    # ==========================================

    st.subheader("Constant Columns")

    constant_columns = get_constant_columns(processed_df)

    st.write(
        "Kolom konstan merupakan kolom yang hanya memiliki "
        "satu nilai unik sehingga tidak memiliki variasi data."
    )

    st.metric(
        "Jumlah Kolom Konstan",
        f"{len(constant_columns):,}"
    )

    if constant_columns:
        st.dataframe(
            {
                "Nama Kolom": constant_columns
            },
            width="stretch",
            hide_index=True
        )
    else:
        st.success("Tidak ditemukan kolom konstan.")

    st.warning(
        "Kolom konstan hanya diidentifikasi dan belum dihapus "
        "dari dataset."
    )

    st.divider()

    # ==========================================
    # 5. DATA QUALITY SUMMARY
    # ==========================================

    st.subheader("Data Quality Summary")

    quality_summary = get_data_quality_summary(processed_df)

    st.dataframe(
        quality_summary,
        width="stretch"
    )

    st.divider()

    # ==========================================
    # 6. RAW VS PROCESSED DATA
    # ==========================================

    st.subheader("Raw Data vs Processed Data")

    selected_view = st.radio(
        "Pilih jenis dataset yang ingin ditampilkan:",
        options=["Raw Data", "Processed Data"],
        horizontal=True
    )

    if selected_view == "Raw Data":
        st.caption("Dataset asli sebelum preprocessing.")
        st.dataframe(
            raw_df.head(10),
            width="stretch",
            hide_index=True
        )
    else:
        st.caption("Dataset setelah proses preprocessing.")
        st.dataframe(
            processed_df.head(10),
            width="stretch",
            hide_index=True
        )
