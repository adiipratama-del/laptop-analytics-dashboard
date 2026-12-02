
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from src.data.loader import get_laptop_data
from src.data.preprocessing import prepare_laptop_data


# =========================================================
# DATA LOADING
# =========================================================

def load_data() -> pd.DataFrame | None:
    df = get_laptop_data()

    if df is None:
        return None

    return prepare_laptop_data(df)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def correlation_interpretation(value: float) -> str:
    absolute_value = abs(value)

    if absolute_value < 0.20:
        strength = "sangat lemah"
    elif absolute_value < 0.40:
        strength = "lemah"
    elif absolute_value < 0.60:
        strength = "sedang"
    elif absolute_value < 0.80:
        strength = "kuat"
    else:
        strength = "sangat kuat"

    if value > 0:
        direction = "positif"
    elif value < 0:
        direction = "negatif"
    else:
        direction = "tidak memiliki arah"

    return f"{strength} ({direction})"


def prepare_numeric_data(
    df: pd.DataFrame,
    columns: list[str]
) -> pd.DataFrame:

    result = df[columns].copy()

    for column in columns:
        result[column] = pd.to_numeric(
            result[column],
            errors="coerce"
        )

    result = result.replace(
        [np.inf, -np.inf],
        np.nan
    )

    return result


def create_scatter_plot(
    df: pd.DataFrame,
    column: str,
    label: str,
    title: str
) -> tuple[go.Figure, pd.DataFrame]:

    plot_df = df[["price", column]].copy()

    plot_df = plot_df.dropna()

    plot_df = plot_df[
        (plot_df["price"] > 0) &
        (plot_df[column] > 0)
    ].copy()

    plot_df["price_million"] = (
        plot_df["price"] / 1_000_000
    )

    fig = px.scatter(
        plot_df,
        x=column,
        y="price_million",
        title=title,
        labels={
            column: label,
            "price_million": "Harga (juta rupiah)"
        },
        opacity=0.55,
        hover_data={
            "price": False,
            "price_million": ":.2f"
        }
    )

    # Garis tren linear deskriptif
    if plot_df[column].nunique() > 1:

        x_values = np.linspace(
            plot_df[column].min(),
            plot_df[column].max(),
            100
        )

        coefficients = np.polyfit(
            plot_df[column],
            plot_df["price_million"],
            1
        )

        y_values = np.polyval(
            coefficients,
            x_values
        )

        fig.add_trace(
            go.Scatter(
                x=x_values,
                y=y_values,
                mode="lines",
                name="Garis tren linear",
                line=dict(
                    dash="dash",
                    width=2
                )
            )
        )

    fig.update_layout(
        template="plotly_white",
        title_x=0.02,
        height=450,
        xaxis_title=label,
        yaxis_title="Harga (juta rupiah)"
    )

    fig.update_yaxes(
        ticksuffix=" jt"
    )

    return fig, plot_df


def show_relationship(
    df: pd.DataFrame,
    column: str,
    label: str,
    title: str,
    explanation: str
) -> None:

    if column not in df.columns:
        return

    fig, plot_df = create_scatter_plot(
        df,
        column,
        label,
        title
    )

    if len(plot_df) < 3 or plot_df[column].nunique() < 2:
        st.warning(
            f"Data valid untuk {label} belum mencukupi."
        )
        return

    # Menghitung korelasi
    pearson = plot_df["price"].corr(
        plot_df[column],
        method="pearson"
    )

    spearman = plot_df["price"].corr(
        plot_df[column],
        method="spearman"
    )

    # Visualisasi
    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Hanya menampilkan nilai korelasi
    col1, col2 = st.columns(2)

    col1.metric(
        "Korelasi Pearson",
        f"{pearson:.3f}"
    )

    col2.metric(
        "Korelasi Spearman",
        f"{spearman:.3f}"
    )

    st.markdown("**Interpretasi:**")

    st.write(
        f"{explanation} Hasil perhitungan menunjukkan "
        f"korelasi Pearson sebesar {pearson:.3f}, "
        f"yang menggambarkan hubungan linear "
        f"{correlation_interpretation(pearson)}."
    )

    st.write(
        f"Korelasi Spearman sebesar {spearman:.3f} "
        f"menunjukkan hubungan berdasarkan peringkat "
        f"yang {correlation_interpretation(spearman)}."
    )

    if abs(pearson - spearman) >= 0.20:
        st.caption(
            "Perbedaan nilai Pearson dan Spearman cukup terlihat. "
            "Hal ini dapat mengindikasikan pola non-linear "
            "atau pengaruh nilai ekstrem terhadap hubungan."
        )

    st.caption(
        "Garis tren menggambarkan kecenderungan linear. "
        "Hubungan korelasi tidak menunjukkan hubungan sebab-akibat."
    )


def create_category(
    series: pd.Series,
    bins: list,
    labels: list[str]
) -> pd.Series:

    return pd.cut(
        series,
        bins=bins,
        labels=labels,
        include_lowest=True
    )


def show_boxplot(
    df: pd.DataFrame,
    column: str,
    category_column: str,
    title: str,
    x_label: str,
    categories: list[str]
) -> None:

    plot_df = df[
        [column, category_column]
    ].dropna().copy()

    plot_df = plot_df[
        plot_df[column] > 0
    ]

    if plot_df.empty:
        st.warning(
            f"Data untuk {title} tidak mencukupi."
        )
        return

    fig = px.box(
        plot_df,
        x=category_column,
        y=column,
        category_orders={
            category_column: categories
        },
        points="outliers",
        title=title,
        labels={
            category_column: x_label,
            column: "Harga (juta rupiah)"
        },
        color=category_column
    )

    fig.update_layout(
        template="plotly_white",
        title_x=0.02,
        height=450,
        showlegend=False
    )

    fig.update_yaxes(
        ticksuffix=" jt"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Ringkasan harga per kategori
    summary = (
        plot_df.groupby(
            category_column,
            observed=True
        )[column]
        .agg(["median", "mean"])
        .reset_index()
    )

    # Harga sudah dalam juta rupiah.
    # Jangan dibagi satu juta lagi.
    summary = summary.rename(
        columns={
            category_column: "Kategori",
            "median": "Median Harga (juta Rp)",
            "mean": "Rata-rata Harga (juta Rp)"
        }
    )

    st.markdown(
        "**Ringkasan harga berdasarkan kategori:**"
    )

    st.dataframe(
        summary.round(2),
        use_container_width=True,
        hide_index=True
    )

    if len(summary) >= 2:

        highest = summary.loc[
            summary["Median Harga (juta Rp)"].idxmax()
        ]

        lowest = summary.loc[
            summary["Median Harga (juta Rp)"].idxmin()
        ]

        st.write(
            f"**Interpretasi:** Kategori "
            f"{highest['Kategori']} memiliki median harga "
            f"tertinggi sebesar "
            f"Rp{highest['Median Harga (juta Rp)']:.2f} juta, "
            f"sedangkan kategori {lowest['Kategori']} memiliki "
            f"median terendah sebesar "
            f"Rp{lowest['Median Harga (juta Rp)']:.2f} juta."
        )

        st.caption(
            "Perbedaan median menggambarkan variasi harga "
            "antar kategori dalam dataset, bukan bukti bahwa "
            "kapasitas spesifikasi tersebut menyebabkan "
            "perbedaan harga."
        )


# =========================================================
# MAIN PAGE
# =========================================================

def render() -> None:

    st.subheader("Price & Specification")

    st.caption(
        "Eksplorasi hubungan antara harga laptop dan "
        "spesifikasi perangkat keras untuk mengidentifikasi "
        "pola harga berdasarkan karakteristik perangkat."
    )

    # -----------------------------------------------------
    # Load data
    # -----------------------------------------------------

    try:
        df = load_data()

    except Exception as e:
        st.error(f"Data gagal dimuat: {e}")
        return

    if df is None:
        st.error("Dataset laptop tidak ditemukan.")
        return

    # -----------------------------------------------------
    # Define variables
    # -----------------------------------------------------

    numeric_columns = [
        "price",
        "hasil_passmark_tunggal",
        "hasil_passmark",
        "ram_gb",
        "penyimpanan_internal_gb",
        "kecepatan_clock_gpu_mhz",
        "turbo_gpu_mhz"
    ]

    available_columns = [
        column for column in numeric_columns
        if column in df.columns
    ]

    missing_columns = [
        column for column in numeric_columns
        if column not in df.columns
    ]

    if "price" not in available_columns:
        st.error("Kolom harga tidak tersedia.")
        return

    if missing_columns:
        st.warning(
            "Beberapa variabel tidak ditemukan: "
            + ", ".join(missing_columns)
        )

    df = df.copy()

    df[available_columns] = prepare_numeric_data(
        df,
        available_columns
    )

    # =====================================================
    # 1. PROCESSOR BENCHMARK
    # =====================================================

    st.markdown("### 1. Harga dan Benchmark Prosesor")

    st.write(
        "Analisis ini mengeksplorasi hubungan harga laptop "
        "dengan skor benchmark yang tersedia dalam dataset. "
        "Skor benchmark digunakan sebagai indikator untuk "
        "membandingkan karakteristik performa perangkat."
    )

    if "hasil_passmark_tunggal" in df.columns:

        show_relationship(
            df,
            "hasil_passmark_tunggal",
            "Skor PassMark Tunggal",
            "Hubungan Harga dengan Skor PassMark Tunggal",
            "Grafik memperlihatkan bagaimana harga laptop "
            "bervariasi pada tingkat skor PassMark tunggal "
            "yang berbeda."
        )

    if "hasil_passmark" in df.columns:

        show_relationship(
            df,
            "hasil_passmark",
            "Skor PassMark",
            "Hubungan Harga dengan Skor PassMark",
            "Grafik memperlihatkan variasi harga laptop "
            "berdasarkan skor PassMark yang tercatat dalam dataset."
        )

    st.divider()

    # =====================================================
    # 2. GPU CHARACTERISTICS
    # =====================================================

    st.markdown("### 2. Harga dan Karakteristik GPU")

    st.write(
        "Analisis ini melihat hubungan harga laptop dengan "
        "karakteristik clock GPU. Kecepatan clock merupakan "
        "salah satu karakteristik spesifikasi grafis, tetapi "
        "tidak menggambarkan keseluruhan performa GPU."
    )

    if "kecepatan_clock_gpu_mhz" in df.columns:

        show_relationship(
            df,
            "kecepatan_clock_gpu_mhz",
            "Clock GPU (MHz)",
            "Hubungan Harga dengan Clock GPU",
            "Grafik memperlihatkan variasi harga laptop "
            "pada tingkat clock GPU yang berbeda."
        )

    if "turbo_gpu_mhz" in df.columns:

        show_relationship(
            df,
            "turbo_gpu_mhz",
            "Turbo GPU (MHz)",
            "Hubungan Harga dengan Turbo GPU",
            "Grafik memperlihatkan variasi harga laptop "
            "berdasarkan nilai turbo GPU."
        )

    st.divider()

    # =====================================================
    # 3. RAM
    # =====================================================

    st.markdown("### 3. Harga dan Kapasitas RAM")

    st.write(
        "Kapasitas RAM merupakan salah satu karakteristik "
        "memori yang dapat dibandingkan dengan harga laptop. "
        "Boxplot digunakan untuk melihat median, persebaran, "
        "dan pencilan harga pada setiap kelompok kapasitas RAM."
    )

    if "ram_gb" in df.columns:

        ram_df = df[
            ["price", "ram_gb"]
        ].dropna().copy()

        ram_df = ram_df[
            (ram_df["price"] > 0) &
            (ram_df["ram_gb"] > 0)
        ]

        ram_df["Harga (juta rupiah)"] = (
            ram_df["price"] / 1_000_000
        )

        ram_categories = [
            "≤ 8 GB",
            "> 8–16 GB",
            "> 16–32 GB",
            "> 32 GB"
        ]

        ram_df["Kategori RAM"] = create_category(
            ram_df["ram_gb"],
            [-np.inf, 8, 16, 32, np.inf],
            ram_categories
        )

        show_boxplot(
            ram_df,
            "Harga (juta rupiah)",
            "Kategori RAM",
            "Distribusi Harga Berdasarkan Kapasitas RAM",
            "Kapasitas RAM",
            ram_categories
        )

    st.divider()

    # =====================================================
    # 4. STORAGE
    # =====================================================

    st.markdown("### 4. Harga dan Kapasitas Penyimpanan")

    st.write(
        "Bagian ini membandingkan harga laptop berdasarkan "
        "kapasitas penyimpanan internal. Pengelompokan kapasitas "
        "memudahkan perbandingan distribusi harga antar kategori."
    )

    if "penyimpanan_internal_gb" in df.columns:

        storage_df = df[
            ["price", "penyimpanan_internal_gb"]
        ].dropna().copy()

        storage_df = storage_df[
            (storage_df["price"] > 0) &
            (storage_df["penyimpanan_internal_gb"] > 0)
        ]

        storage_df["Harga (juta rupiah)"] = (
            storage_df["price"] / 1_000_000
        )

        storage_categories = [
            "≤ 256 GB",
            "> 256–512 GB",
            "> 512–1024 GB",
            "> 1024 GB"
        ]

        storage_df["Kategori Penyimpanan"] = create_category(
            storage_df["penyimpanan_internal_gb"],
            [-np.inf, 256, 512, 1024, np.inf],
            storage_categories
        )

        show_boxplot(
            storage_df,
            "Harga (juta rupiah)",
            "Kategori Penyimpanan",
            "Distribusi Harga Berdasarkan Kapasitas Penyimpanan",
            "Kapasitas Penyimpanan",
            storage_categories
        )

    st.divider()

    # =====================================================
    # 5. CORRELATION HEATMAP
    # =====================================================

    st.markdown("### 5. Korelasi Harga dan Spesifikasi")

    st.write(
        "Heatmap digunakan untuk melihat arah dan kekuatan "
        "hubungan linear antara harga dengan berbagai spesifikasi "
        "numerik laptop secara bersamaan."
    )

    heatmap_labels = {
        "price": "Harga",
        "hasil_passmark_tunggal": "PassMark Tunggal",
        "hasil_passmark": "PassMark",
        "ram_gb": "RAM",
        "penyimpanan_internal_gb": "Penyimpanan",
        "kecepatan_clock_gpu_mhz": "Clock GPU",
        "turbo_gpu_mhz": "Turbo GPU"
    }

    heatmap_columns = [
        column for column in heatmap_labels
        if column in df.columns
    ]

    heatmap_df = df[heatmap_columns].rename(
        columns=heatmap_labels
    )

    # Hanya mempertahankan variabel dengan data
    # dan variasi nilai yang memadai.
    heatmap_df = heatmap_df.dropna(
        axis=1,
        how="all"
    )

    heatmap_df = heatmap_df.loc[
        :,
        heatmap_df.nunique(dropna=True) > 1
    ]

    correlation_matrix = heatmap_df.corr(
        method="pearson"
    )

    if "Harga" in correlation_matrix.columns:

        fig = px.imshow(
            correlation_matrix,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto",
            title="Matriks Korelasi Spesifikasi Laptop"
        )

        fig.update_layout(
            template="plotly_white",
            title_x=0.02,
            height=600
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "Korelasi positif menunjukkan dua variabel "
            "cenderung meningkat bersama, sedangkan korelasi "
            "negatif menunjukkan kecenderungan bergerak "
            "berlawanan. Nilai mendekati nol menunjukkan "
            "hubungan linear yang lemah."
        )

    else:
        st.warning(
            "Data tidak mencukupi untuk membentuk matriks korelasi."
        )

    st.divider()

    # =====================================================
    # 6. CORRELATION SUMMARY
    # =====================================================

    st.markdown("### 6. Ringkasan Korelasi dengan Harga")

    correlation_columns = [
        column for column in heatmap_labels
        if column in df.columns and column != "price"
    ]

    correlation_results = []

    for column in correlation_columns:

        pair_df = df[
            ["price", column]
        ].dropna()

        pair_df = pair_df[
            (pair_df["price"] > 0) &
            (pair_df[column] > 0)
        ]

        if (
            len(pair_df) < 3
            or pair_df["price"].nunique() < 2
            or pair_df[column].nunique() < 2
        ):
            continue

        pearson = pair_df["price"].corr(
            pair_df[column],
            method="pearson"
        )

        spearman = pair_df["price"].corr(
            pair_df[column],
            method="spearman"
        )

        correlation_results.append({
            "Spesifikasi": heatmap_labels[column],
            "Korelasi Pearson": pearson,
            "Korelasi Spearman": spearman,
            "Interpretasi Pearson": correlation_interpretation(
                pearson
            ),
            "Interpretasi Spearman": correlation_interpretation(
                spearman
            )
        })

    if correlation_results:

        summary_df = pd.DataFrame(
            correlation_results
        )

        summary_df["Kekuatan Korelasi"] = (
            summary_df["Korelasi Pearson"].abs()
        )

        summary_df = summary_df.sort_values(
            "Kekuatan Korelasi",
            ascending=False
        ).drop(
            columns="Kekuatan Korelasi"
        )

        st.dataframe(
            summary_df.round(3),
            use_container_width=True,
            hide_index=True
        )

        strongest = summary_df.iloc[0]

        st.markdown("**Insight utama:**")

        st.write(
            f"Di antara spesifikasi yang dianalisis, "
            f"{strongest['Spesifikasi']} memiliki hubungan "
            f"linear paling kuat dengan harga, dengan "
            f"korelasi Pearson sebesar "
            f"{strongest['Korelasi Pearson']:.3f}."
        )

        st.write(
            f"Berdasarkan korelasi Spearman, hubungan "
            f"{strongest['Spesifikasi']} dengan harga memiliki "
            f"koefisien sebesar "
            f"{strongest['Korelasi Spearman']:.3f}."
        )

        st.caption(
            "Korelasi menggambarkan keeratan hubungan statistik, "
            "bukan hubungan sebab-akibat."
        )

    else:
        st.warning(
            "Belum tersedia variabel yang dapat dihitung korelasinya."
        )

    st.divider()

