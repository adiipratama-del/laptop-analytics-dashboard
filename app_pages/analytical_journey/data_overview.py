
import streamlit as st
import plotly.express as px

from src.components.layout import page_header
from src.data.loader import load_laptop_data
from src.data.preprocessing import (
    prepare_laptop_data,
    get_data_quality_summary,
)


def render() -> None:
    # Header halaman
    page_header(
        "Data Overview",
        "Ringkasan struktur, cakupan, dan kualitas dataset laptop."
    )

    # Memuat dataset
    try:
        raw_df = load_laptop_data()
    except FileNotFoundError as error:
        st.error(str(error))
        return

    # Menyiapkan dataset untuk analisis
    df = prepare_laptop_data(raw_df)

    # ==========================================
    # 1. DATASET SUMMARY
    # ==========================================

    st.subheader("Dataset Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Jumlah Laptop",
        f"{len(df):,}"
    )

    col2.metric(
        "Jumlah Variabel",
        f"{df.shape[1]:,}"
    )

    col3.metric(
        "Jumlah Brand",
        f"{df['brand'].nunique():,}"
    )

    col4.metric(
        "Jumlah Missing",
        f"{df.isna().sum().sum():,}"
    )

    st.divider()

    # ==========================================
    # 2. DISTRIBUSI BRAND
    # ==========================================

    st.subheader("Distribusi Brand")

    # Menghitung jumlah laptop per brand
    brand_counts = (
        df["brand"]
        .value_counts()
        .head(10)
        .rename_axis("Brand")
        .reset_index(name="Jumlah Laptop")
    )

    # Membuat grafik distribusi brand
    fig = px.bar(
        brand_counts,
        x="Brand",
        y="Jumlah Laptop",
        title="10 Brand dengan Jumlah Laptop Terbanyak",
        text="Jumlah Laptop"
    )

    fig.update_layout(
        xaxis_title="Brand",
        yaxis_title="Jumlah Laptop",
        xaxis=dict(categoryorder="total descending"),
        showlegend=False
    )

    fig.update_traces(
        textposition="outside"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.caption(
        "Grafik menampilkan 10 brand dengan jumlah laptop terbanyak."
    )

    st.dataframe(
        brand_counts,
        width="stretch",
        hide_index=True
    )

    st.divider()

    # ==========================================
    # 3. STATISTIK HARGA
    # ==========================================

    st.subheader("Statistik Harga")

    price_stats = df["price"].describe()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Harga Minimum",
        f"{price_stats['min']:,.0f}"
    )

    col2.metric(
        "Harga Median",
        f"{price_stats['50%']:,.0f}"
    )

    col3.metric(
        "Harga Maksimum",
        f"{price_stats['max']:,.0f}"
    )

    st.caption(
        "Nilai harga ditampilkan sesuai satuan pada dataset."
    )

    st.divider()

    # ==========================================
    # 4. DATA QUALITY
    # ==========================================

    st.subheader("Data Quality")

    quality_summary = get_data_quality_summary(df)

    st.dataframe(
        quality_summary,
        width="stretch"
    )

    st.divider()

    # ==========================================
    # 5. DATA PREVIEW
    # ==========================================

    st.subheader("Data Preview")

    st.dataframe(
        df.head(10),
        width="stretch",
        hide_index=True
    )
