

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


# =====================================================
# DATA LOADING (TEMPORARY)
# =====================================================

DATA_PATH = Path("data/raw/Harga_Laptop_dan_Spesifikasi_Versus.xlsx")


@st.cache_data
def load_data() -> pd.DataFrame:
    """Temporary data loader while waiting for Yoan's final interface."""
    return pd.read_excel(DATA_PATH)


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def format_price(value: float) -> str:
    """Format price into million rupiah."""
    formatted = f"{value / 1_000_000:.2f}".replace(".", ",")
    return f"Rp{formatted} jt"


# =====================================================
# MAIN PAGE
# =====================================================

def render() -> None:
    st.subheader("Market Overview")
    st.caption(
    "Analisis distribusi harga laptop, komposisi merek, "
    "dan perbandingan harga antarbrand berdasarkan dataset."
)

    # Load data
    try:
        df = load_data()
    except Exception as e:
        st.error(f"Data gagal dimuat: {e}")
        return

    # Validate required columns
    required_columns = ["nama_laptop", "brand", "price"]
    missing_columns = [
        col for col in required_columns if col not in df.columns
    ]

    if missing_columns:
        st.error(f"Kolom tidak ditemukan: {missing_columns}")
        return

    df = df.copy()
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["brand"] = df["brand"].astype("string").str.strip()

    valid_data = (
        df["price"].notna()
        & (df["price"] > 0)
        & df["brand"].notna()
        & (df["brand"] != "")
    )

    invalid_count = int((~valid_data).sum())

    if invalid_count > 0:
        st.warning(
            f"{invalid_count} rows with invalid price or brand "
            "were excluded from this visualization."
        )

    df = df.loc[valid_data].copy()

    if df.empty:
        st.warning("Tidak ada data valid untuk ditampilkan.")
        return

    # Convert price to million rupiah for visualization
    df["price_million"] = df["price"] / 1_000_000

    total_laptops = len(df)
    total_brands = df["brand"].nunique()

    mean_price = df["price"].mean()
    median_price = df["price"].median()

    # =================================================
    # 1. MARKET SUMMARY
    # =================================================

    st.markdown("### Market Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Jumlah Laptop", f"{total_laptops:,}")
    col2.metric("Jumlah Brand", f"{total_brands}")
    col3.metric("Rata-rata Harga", format_price(mean_price))
    col4.metric("Median Harga", format_price(median_price))

    st.markdown("---")

    # =================================================
    # 2. PRICE DISTRIBUTION
    # =================================================

    st.markdown("### Distribusi Harga Laptop")

    q1 = df["price"].quantile(0.25)
    q3 = df["price"].quantile(0.75)
    minimum = df["price"].min()
    maximum = df["price"].max()
    skewness = df["price"].skew()

    fig_hist = px.histogram(
        df,
        x="price_million",
        nbins=30,
        labels={
            "price_million": "Harga Laptop (juta rupiah)",
            "count": "Jumlah Laptop"
        },
        color_discrete_sequence=["#4C78A8"]
    )

    fig_hist.update_traces(
        marker_line_width=0
    )

    fig_hist.add_vline(
        x=median_price / 1_000_000,
        line_dash="dash",
        line_color="#E07A5F",
        line_width=2,
        annotation_text="Median",
        annotation_position="top"
    )

    fig_hist.add_vline(
        x=mean_price / 1_000_000,
        line_dash="dot",
        line_color="#2A9D8F",
        line_width=2,
        annotation_text="Mean",
        annotation_position="top"
    )

    fig_hist.update_layout(
        template="plotly_white",
        height=430,
        margin=dict(l=20, r=25, t=55, b=20),
        bargap=0.08,
        showlegend=False,
        xaxis_title="Laptop Price (million IDR)",
        yaxis_title="Number of Laptops",
        font=dict(size=12)
    )

    fig_hist.update_xaxes(
        ticksuffix=" jt",
        showgrid=False
    )

    fig_hist.update_yaxes(
        gridcolor="#EAECEF",
        zeroline=False
    )

    st.plotly_chart(
        fig_hist,
        use_container_width=True,
        config={"displayModeBar": False}
    )

        # Price statistics
    st.markdown("#### Ringkasan Statistik Harga")

    # First row
    stat_row1 = st.columns(3)

    stat_row1[0].metric("Minimum", format_price(minimum))
    stat_row1[1].metric("Q1", format_price(q1))
    stat_row1[2].metric("Median", format_price(median_price))

    # Second row
    stat_row2 = st.columns(3)

    stat_row2[0].metric("Mean", format_price(mean_price))
    stat_row2[1].metric("Q3", format_price(q3))
    stat_row2[2].metric("Maximum", format_price(maximum))

    if skewness > 0:
        interpretation = (
            f"Rata-rata harga laptop sebesar {format_price(mean_price)}, "
        f"lebih tinggi dibandingkan median sebesar "
        f"{format_price(median_price)}. Nilai skewness sebesar "
        f"{skewness:.2f} menunjukkan distribusi menceng ke kanan. "
        "Hal ini mengindikasikan bahwa sebagian laptop dengan harga "
        "relatif tinggi memperpanjang distribusi ke arah kanan. "
        "Oleh karena itu, median dapat menjadi ukuran pemusatan "
        "yang lebih representatif untuk menggambarkan harga tengah."
        )
    elif skewness < 0:
        interpretation = (
            f"Nilai skewness sebesar {skewness:.2f} menunjukkan "
        "distribusi harga menceng ke kiri. Sebagian harga yang "
        "relatif rendah memperpanjang distribusi ke arah kiri."
        )
    else:
        interpretation = (
            "Distribusi harga laptop relatif simetris berdasarkan "
        "nilai skewness yang mendekati nol."
        )

    st.info(interpretation)

    st.markdown("---")

    # =================================================
    # 3. BRAND COMPOSITION
    # =================================================

    st.markdown("### Distribusi Laptop Berdasarkan Brand")

    brand_counts = (
        df["brand"]
        .value_counts()
        .rename_axis("brand")
        .reset_index(name="total_laptops")
    )

    brand_counts["percentage"] = (
        brand_counts["total_laptops"] / total_laptops * 100
    )

    # Display top 15 brands
    top_brands = (
        brand_counts
        .head(15)
        .sort_values("total_laptops", ascending=True)
    )

    fig_brand = px.bar(
        top_brands,
        x="total_laptops",
        y="brand",
        orientation="h",
        text="total_laptops",
        labels={
            "total_laptops": "Jumlah Laptop",
            "brand": "Brand"
        },
        color_discrete_sequence=["#4C78A8"]
    )

    fig_brand.update_traces(
        texttemplate="%{text}",
        textposition="outside",
        cliponaxis=False
    )

    fig_brand.update_layout(
        template="plotly_white",
        height=570,
        margin=dict(l=20, r=45, t=25, b=20),
        showlegend=False,
        xaxis_title="Number of Laptops",
        yaxis_title="",
        font=dict(size=12)
    )

    fig_brand.update_xaxes(
        showgrid=True,
        gridcolor="#EAECEF",
        zeroline=False
    )

    fig_brand.update_yaxes(
        showgrid=False
    )

    st.caption("15 brand dengan jumlah observasi terbanyak dalam dataset.")

    st.plotly_chart(
        fig_brand,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    top_brand = brand_counts.iloc[0]
    top_three = brand_counts.head(3)
    top_three_percentage = top_three["percentage"].sum()

    st.info(
        f"Merek dengan jumlah observasi terbanyak adalah "
    f"{top_brand['brand']} sebanyak "
    f"{top_brand['total_laptops']} laptop "
    f"({top_brand['percentage']:.2f}% dari dataset). "
    f"Tiga brand teratas, yaitu "
    f"{', '.join(top_three['brand'].tolist())}, "
    f"mencakup {top_three_percentage:.2f}% dari seluruh observasi. "
    "Hal ini menunjukkan bahwa komposisi dataset lebih banyak "
    "diwakili oleh ketiga brand tersebut. Jumlah observasi "
    "tidak menggambarkan pangsa pasar atau jumlah penjualan aktual."
    )

    with st.expander("Lihat jumlah laptop seluruh brand"):
        display_counts = brand_counts.copy()
        display_counts["percentage"] = (
            display_counts["percentage"].map(lambda x: f"{x:.2f}%")
        )

        display_counts.columns = [
            "Brand",
            "Jumlah Laptop",
            "Persentase Dataset"
        ]

        st.dataframe(
            display_counts,
            use_container_width=True,
            hide_index=True
        )

    st.markdown("---")

    # =================================================
    # 4. PRICE COMPARISON BY BRAND
    # =================================================

    st.markdown("### Perbandingan Harga Antarbrand")

    brand_stats = (
        df.groupby("brand")["price"]
        .agg(
            total_laptops="count",
            mean_price="mean",
            median_price="median",
            min_price="min",
            q1=lambda x: x.quantile(0.25),
            q3=lambda x: x.quantile(0.75),
            max_price="max"
        )
        .reset_index()
        .sort_values("median_price", ascending=False)
    )

    # Only brands with at least 5 observations are shown in the main boxplot
    reliable_brands = brand_stats[
        brand_stats["total_laptops"] >= 5
    ].copy()

    reliable_brands["brand_label"] = reliable_brands.apply(
        lambda row: (
            f"{row['brand']} (n={int(row['total_laptops'])})"
        ),
        axis=1
    )

    brand_order = reliable_brands["brand_label"].tolist()

    box_df = df[
        df["brand"].isin(reliable_brands["brand"])
    ].copy()

    label_mapping = dict(
        zip(reliable_brands["brand"], reliable_brands["brand_label"])
    )

    box_df["brand_label"] = box_df["brand"].map(label_mapping)

    fig_box = px.box(
        box_df,
        x="price_million",
        y="brand_label",
        orientation="h",
        category_orders={
            "brand_label": brand_order
        },
        labels={
            "price_million": "Harga Laptop (juta rupiah)",
            "brand_label": "Brand"
        },
        points="outliers",
        color_discrete_sequence=["#72B7B2"]
    )

    fig_box.update_layout(
        template="plotly_white",
        height=max(650, len(brand_order) * 38),
        margin=dict(l=20, r=25, t=30, b=25),
        showlegend=False,
        xaxis_title="Laptop Price (million IDR)",
        yaxis_title="",
        font=dict(size=12)
    )

    fig_box.update_xaxes(
        ticksuffix=" jt",
        gridcolor="#EAECEF",
        zeroline=False
    )

    fig_box.update_yaxes(
        showgrid=False
    )

    st.caption(
        "Boxplot menampilkan distribusi harga untuk brand dengan "
    "minimal 5 observasi. Garis di dalam kotak menunjukkan median, "
    "sedangkan kotak menggambarkan rentang kuartil pertama hingga "
    "kuartil ketiga. Titik di luar whisker merupakan observasi "
    "potensial pencilan."
    )

    st.plotly_chart(
        fig_box,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    if not reliable_brands.empty:
        highest_median = reliable_brands.iloc[0]
        lowest_median = reliable_brands.iloc[-1]

    st.info(
        f"Berdasarkan median harga, {highest_median['brand']} "
        f"memiliki median tertinggi sebesar "
        f"{format_price(highest_median['median_price'])} "
        f"dengan {int(highest_median['total_laptops'])} observasi. "
        f"Sementara itu, {lowest_median['brand']} memiliki median "
        f"terendah sebesar "
        f"{format_price(lowest_median['median_price'])} "
        f"dengan {int(lowest_median['total_laptops'])} observasi. "
        "Perbedaan ini menunjukkan variasi tingkat harga antarbrand "
        "dalam dataset. Namun, hasil perbandingan perlu "
        "mempertimbangkan jumlah observasi setiap merek."
    )

    if len(reliable_brands) < total_brands:
        st.caption(
            f"{total_brands - len(reliable_brands)} merek dengan kurang "
    "dari 5 observasi tidak ditampilkan pada boxplot, tetapi "
    "tetap disertakan dalam tabel ringkasan."
        )

    # =================================================
    # 5. BRAND PRICE SUMMARY
    # =================================================

    st.markdown("#### Ringkasan Harga Berdasarkan Brand")

    st.caption(
        "Statistik harga seluruh merek, meliputi rata-rata, median, "
    "minimum, kuartil pertama, kuartil ketiga, dan maksimum."
    )

    display_stats = brand_stats.copy()

    price_columns = [
        "mean_price",
        "median_price",
        "min_price",
        "q1",
        "q3",
        "max_price"
    ]

    for col in price_columns:
        display_stats[col] = display_stats[col].map(format_price)

    display_stats.columns = [
        "Brand",
        "Jumlah Laptop",
        "Rata-rata Harga",
        "Median Harga",
        "Harga Minimum",
        "Q1",
        "Q3",
        "Harga Maksimum"
    ]

    st.dataframe(
        display_stats,
        use_container_width=True,
        hide_index=True
    )


