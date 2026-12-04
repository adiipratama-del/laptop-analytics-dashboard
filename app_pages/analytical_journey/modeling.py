
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

from src.analysis.modeling import run_clustering


# ==========================================
# 1. CONFIGURATION
# ==========================================

FEATURE_COLUMNS = [
    "hasil_passmark_tunggal",
    "hasil_passmark",
    "ram_gb",
    "penyimpanan_internal_gb"
]

CLUSTER_ORDER = [
    "Standard Budget",
    "Standard Premium",
    "Performance Budget",
    "Performance Premium",
]

CLUSTER_COLORS = {
    "Standard Budget": "#4C78A8",
    "Standard Premium": "#F2A541",
    "Performance Budget": "#59A96A",
    "Performance Premium": "#A678B4",
}

PRICE_COLORS = {
    "Budget": "#4C78A8",
    "Premium": "#F2A541"
}

SPEC_COLORS = {
    "Standard": "#4C78A8",
    "Performance": "#59A96A"
}

DATA_PATH = Path("data/processed/clustered_laptops.csv")


# ==========================================
# 2. CUSTOM STYLING
# ==========================================

def apply_custom_style():

    st.markdown(
        """
        <style>
        /* Main page */
        .block-container {
            padding-top: 2.2rem;
            padding-bottom: 3rem;
            max-width: 1450px;
        }

        /* Main title */
        .main-title {
            font-size: 2.25rem;
            font-weight: 750;
            color: #172B4D;
            letter-spacing: -1px;
            margin-bottom: 0.25rem;
        }

        .main-subtitle {
            color: #64748B;
            font-size: 1rem;
            line-height: 1.6;
            margin-bottom: 1.5rem;
        }

        /* Section headings */
        h2 {
            color: #172B4D !important;
            font-weight: 700 !important;
            letter-spacing: -0.4px;
        }

        h3 {
            color: #243B53 !important;
            font-weight: 650 !important;
        }

        /* Metric cards */
        [data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 13px;
            padding: 17px 19px;
            box-shadow: 0 2px 7px rgba(15, 23, 42, 0.035);
        }

        [data-testid="stMetricLabel"] {
            color: #64748B;
            font-weight: 600;
        }

        [data-testid="stMetricValue"] {
            color: #172B4D;
            font-weight: 750;
        }

        /* Dataframe */
        [data-testid="stDataFrame"] {
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            overflow: hidden;
        }

        /* Selectbox */
        [data-testid="stSelectbox"] > div > div {
            border-radius: 9px;
        }

        /* Info box */
        [data-testid="stAlert"] {
            border-radius: 10px;
        }

        /* Captions */
        [data-testid="stCaptionContainer"] {
            color: #718096;
        }

        /* Divider */
        hr {
            border-color: #E2E8F0;
            margin-top: 2rem;
            margin-bottom: 1.5rem;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def style_chart(fig, height=400):

    fig.update_layout(
        height=height,
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(
            family="Arial",
            size=12,
            color="#334155"
        ),
        title=dict(
            font=dict(
                size=17,
                color="#172B4D"
            ),
            x=0.02,
            xanchor="left"
        ),
        margin=dict(
            l=45,
            r=30,
            t=65,
            b=45
        ),
        hoverlabel=dict(
            bgcolor="white",
            font=dict(
                family="Arial",
                size=12,
                color="#1E293B"
            ),
            bordercolor="#CBD5E1"
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor="#CBD5E1"
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#EDF1F5",
        zeroline=False,
        linecolor="#CBD5E1"
    )

    return fig


# ==========================================
# 3. LOAD DATA AND RUN MODELING
# ==========================================

def load_modeling_data():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {DATA_PATH}"
        )

    return pd.read_csv(DATA_PATH)


def get_modeling_results(df):

    return run_clustering(
        df=df,
        n_clusters=2,
        feature_columns=FEATURE_COLUMNS
    )


# ==========================================
# 4. MAIN PAGE
# ==========================================

def render():

    apply_custom_style()

    st.markdown(
        '<div class="main-title">Modeling & Clustering</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="main-subtitle">
            Jelajahi karakteristik spesifikasi laptop melalui metode
            K-Means Clustering, evaluasi kualitas pengelompokan,
            serta identifikasi segmentasi laptop berdasarkan
            spesifikasi dan harga.
        </div>
        """,
        unsafe_allow_html=True
    )

    # =====================================
    # LOAD DATA AND MODELING PROCESS
    # =====================================

    try:

        source_df = load_modeling_data()

        required_columns = [
            "nama_laptop",
            "price",
            *FEATURE_COLUMNS
        ]

        missing_columns = [
            col for col in required_columns
            if col not in source_df.columns
        ]

        if missing_columns:
            st.error(
                f"Kolom dataset tidak ditemukan: {missing_columns}"
            )
            return

        with st.spinner(
            "Menjalankan proses evaluasi dan clustering..."
        ):

            results = get_modeling_results(source_df)

        df = results["clustered_data"]
        evaluation = results["evaluation"]
        summary = results["summary"]

    except Exception as e:

        st.error(
            f"Terjadi kesalahan dalam proses modeling: {e}"
        )
        return

    # =====================================
    # 5. ANALYSIS PROCESS
    # =====================================

    st.divider()
    st.header("Proses Analisis")

    st.write(
        "Clustering dilakukan melalui beberapa tahapan untuk "
        "mengelompokkan laptop berdasarkan karakteristik "
        "spesifikasi yang dimiliki."
    )

    # -------------------------------------
    # 5A. FEATURE SELECTION
    # -------------------------------------

    st.subheader("1. Seleksi Fitur")

    st.write(
        "Empat variabel digunakan sebagai fitur clustering "
        "untuk merepresentasikan kemampuan spesifikasi laptop."
    )

    feature_info = pd.DataFrame({
        "Variabel": FEATURE_COLUMNS,
        "Keterangan": [
            "CPU PassMark Single-Thread",
            "CPU PassMark Multi-Thread",
            "Kapasitas RAM (GB)",
            "Kapasitas Internal Storage (GB)"
        ]
    })

    st.dataframe(
        feature_info,
        hide_index=True,
        width="stretch"
    )

    # -------------------------------------
    # 5B. DATA VALIDATION
    # -------------------------------------

    st.subheader("2. Validasi Data")

    valid_data = source_df[FEATURE_COLUMNS].apply(
        pd.to_numeric,
        errors="coerce"
    )

    missing_count = int(valid_data.isna().sum().sum())

    negative_count = int(
        (valid_data < 0).sum().sum()
    )

    constant_count = int(
        (valid_data.nunique() <= 1).sum()
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Jumlah Observasi",
        f"{len(source_df):,}"
    )

    col2.metric(
        "Missing / Non-numeric",
        f"{missing_count:,}"
    )

    col3.metric(
        "Fitur Konstan",
        f"{constant_count}"
    )

    st.caption(
        "Validasi dilakukan terhadap empat fitur clustering. "
        "Data yang tidak memenuhi persyaratan akan menyebabkan "
        "proses modeling dihentikan."
    )

    # -------------------------------------
    # 5C. STANDARDIZATION
    # -------------------------------------

    st.subheader("3. Standardisasi Fitur")

    st.write(
        """
        Standardisasi dilakukan menggunakan StandardScaler
        agar seluruh variabel memiliki skala yang sebanding.
        Dengan demikian, variabel dengan rentang nilai besar
        tidak mendominasi perhitungan jarak pada K-Means.
        """
    )

    st.latex(
        r"Z_{ij} = \frac{X_{ij}-\mu_j}{\sigma_j}"
    )

    st.caption(
        "Standardisasi dilakukan sebelum evaluasi dan fitting "
        "model K-Means."
    )

    # =====================================
    # 6. K-MEANS EVALUATION
    # =====================================

    st.divider()
    st.header("Evaluasi Jumlah Cluster")

    st.write(
        """
        Penentuan jumlah cluster dilakukan dengan membandingkan
        kandidat nilai K = 2 hingga K = 8. Evaluasi menggunakan
        Elbow Method dan Silhouette Score.
        """
    )

    # -------------------------------------
    # 6A. EVALUATION TABLE
    # -------------------------------------

    st.subheader("Hasil Evaluasi")

    st.dataframe(
        evaluation.style.format({
            "Inertia": "{:,.2f}",
            "Silhouette Score": "{:.4f}"
        }),
        hide_index=True,
        width="stretch"
    )

    # -------------------------------------
    # 6B. ELBOW AND SILHOUETTE
    # -------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        fig_elbow = px.line(
            evaluation,
            x="K",
            y="Inertia",
            markers=True,
            title="Elbow Method",
            labels={
                "K": "Number of Clusters",
                "Inertia": "Inertia"
            }
        )

        fig_elbow.update_traces(
            line=dict(
                color="#4C78A8",
                width=3
            ),
            marker=dict(
                size=9,
                color="#4C78A8",
                line=dict(
                    color="white",
                    width=1.5
                )
            )
        )

        style_chart(fig_elbow, 380)

        st.plotly_chart(
            fig_elbow,
            width="stretch"
        )

    with col2:

        fig_silhouette = px.line(
            evaluation,
            x="K",
            y="Silhouette Score",
            markers=True,
            title="Silhouette Score",
            labels={
                "K": "Number of Clusters",
                "Silhouette Score": "Silhouette Score"
            }
        )

        fig_silhouette.update_traces(
            line=dict(
                color="#59A96A",
                width=3
            ),
            marker=dict(
                size=9,
                color="#59A96A",
                line=dict(
                    color="white",
                    width=1.5
                )
            )
        )

        style_chart(fig_silhouette, 380)

        st.plotly_chart(
            fig_silhouette,
            width="stretch"
        )

    # -------------------------------------
    # 6C. EVALUATION INTERPRETATION
    # -------------------------------------

    selected_k = results["selected_k"]

    best_k = int(
        evaluation.loc[
            evaluation["Silhouette Score"].idxmax(),
            "K"
        ]
    )

    selected_score = results["silhouette"]

    st.subheader("Ringkasan Evaluasi")

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "K Model Akhir",
        selected_k
    )

    metric2.metric(
        "Silhouette Model Akhir",
        f"{selected_score:.4f}"
    )

    metric3.metric(
        "Silhouette Tertinggi",
        f"K = {best_k}"
    )

    st.info(
        f"Model saat ini menggunakan K = {selected_k}. "
        f"Berdasarkan Silhouette Score, kandidat dengan nilai "
        f"tertinggi adalah K = {best_k}. Penentuan K akhir "
        "perlu mempertimbangkan pola Elbow, kualitas pemisahan "
        "cluster, dan kemudahan interpretasi hasil."
    )

    # =====================================
    # 7. CLUSTER PROFILE
    # =====================================

    st.divider()
    st.header("Interpretasi Hasil Clustering")

    st.subheader("Profil Karakteristik Cluster")

    st.write(
        """
        Setiap cluster diinterpretasikan berdasarkan median
        nilai fitur spesifikasi. Cluster dengan karakteristik
        spesifikasi relatif lebih tinggi diberi label Performance,
        sedangkan cluster lainnya diberi label Standard.
        """
    )

    st.dataframe(
        summary.style.format({
            col: "{:,.2f}"
            for col in summary.select_dtypes(
                include="number"
            ).columns
            if col != "cluster"
        }),
        hide_index=True,
        width="stretch"
    )

    # =====================================
    # 8. PRICE SEGMENTATION
    # =====================================

    st.divider()
    st.header("Price Segmentation")

    st.write(
        "Setiap kelompok spesifikasi dibagi menjadi kategori "
        "Budget dan Premium berdasarkan median harga seluruh dataset."
    )

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    valid_price_df = df[
        df["kategori_harga"].isin(["Budget", "Premium"])
        & df["price"].notna()
    ].copy()

    price_distribution = (
        valid_price_df
        .groupby(
            ["kelompok_spesifikasi", "kategori_harga"],
            observed=True
        )
        .agg(
            **{
                "Jumlah Laptop": ("price", "count"),
                "Median Harga": ("price", "median")
            }
        )
        .reset_index()
    )

    col1, col2 = st.columns(2)

    for col, group in zip(
        [col1, col2],
        ["Standard", "Performance"]
    ):

        group_data = price_distribution[
            price_distribution["kelompok_spesifikasi"] == group
        ].copy()

        with col:

            if group_data.empty:
                st.warning(
                    f"Tidak ada data harga untuk kelompok {group}."
                )
                continue

            fig_donut = px.pie(
                group_data,
                names="kategori_harga",
                values="Jumlah Laptop",
                hole=0.68,
                color="kategori_harga",
                color_discrete_map=PRICE_COLORS
            )

            fig_donut.update_traces(
                customdata=group_data["Median Harga"].to_numpy(),
                textposition="inside",
                textinfo="percent+label",
                insidetextfont=dict(
                    size=14,
                    color="white"
                ),
                marker=dict(
                    line=dict(
                        color="white",
                        width=2
                    )
                ),
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Jumlah Laptop: %{value:,}<br>"
                    "Median Harga: Rp %{customdata:,.0f}"
                    "<extra></extra>"
                )
            )

            fig_donut.update_layout(
                height=340,
                showlegend=False,
                paper_bgcolor="white",
                plot_bgcolor="white",
                margin=dict(
                    t=15,
                    b=15,
                    l=15,
                    r=15
                ),
                annotations=[
                    dict(
                        text=f"<b>{group}</b>",
                        x=0.5,
                        y=0.5,
                        font=dict(
                            size=20,
                            color="#172B4D"
                        ),
                        showarrow=False
                    )
                ]
            )

            st.plotly_chart(
                fig_donut,
                width="stretch"
            )

            total = group_data["Jumlah Laptop"].sum()

            st.caption(
                f"Total: {total:,} laptop"
            )

    st.caption(
        "Proporsi Budget dan Premium dihitung pada masing-masing "
        "kelompok spesifikasi. Batas harga menggunakan median "
        "seluruh dataset."
    )

    # =========================================================
    # 8A. CLUSTER PROFILE COMPARISON
    # =========================================================

    st.markdown("---")
    st.subheader("Cluster Profile Comparison")
    st.caption(
        "Bandingkan karakteristik spesifikasi dari empat kelompok "
        "laptop berdasarkan kombinasi spesifikasi dan kategori harga."
    )

    # Pilihan fitur yang ingin dibandingkan
    feature_labels = {
        "hasil_passmark_tunggal": "CPU PassMark Single-Thread",
        "hasil_passmark": "CPU PassMark Multi-Thread",
        "ram_gb": "RAM",
        "penyimpanan_internal_gb": "Penyimpanan Internal"
    }

    selected_feature = st.selectbox(
        "Pilih spesifikasi yang ingin dibandingkan",
        options=list(feature_labels.keys()),
        format_func=lambda x: feature_labels[x],
        key="comparison_feature"
    )

    # Menghitung median dan jumlah laptop pada setiap kelompok
    profile_comparison = (
        df[df["nama_cluster"].isin(CLUSTER_ORDER)]
        .groupby("nama_cluster", observed=True)
        .agg(
            Median=(selected_feature, "median"),
            **{"Jumlah Laptop": ("nama_laptop", "count")}
        )
        .reindex(CLUSTER_ORDER)
        .reset_index()
    )

    # Visualisasi perbandingan empat kelompok
    fig_comparison = px.bar(
        profile_comparison,
        x="nama_cluster",
        y="Median",
        color="nama_cluster",
        color_discrete_map=CLUSTER_COLORS,
        text="Median",
        category_orders={"nama_cluster": CLUSTER_ORDER},
        labels={
            "nama_cluster": "Kelompok Laptop",
            "Median": feature_labels[selected_feature]
        }
    )

    fig_comparison.update_traces(
        texttemplate="%{text:,.1f}",
        textposition="outside",
        cliponaxis=False
    )

    fig_comparison.update_layout(
        showlegend=False,
        xaxis_title="Kelompok Laptop",
        yaxis_title=feature_labels[selected_feature],
        margin=dict(t=35, b=20)
    )

    style_chart(fig_comparison, height=420)
    st.plotly_chart(fig_comparison, use_container_width=True)

    # =====================================
    # 9. SPECIFICATION SCORE
    # =====================================

    st.divider()
    st.header("Hasil Clustering Laptop")

    st.write(
        "Visualisasi berikut menunjukkan hubungan antara "
        "skor spesifikasi dan harga laptop berdasarkan "
        "kelompok hasil clustering."
    )

    plot_df = df.copy()

    for col in ["price"] + FEATURE_COLUMNS:
        plot_df[col] = pd.to_numeric(
            plot_df[col],
            errors="coerce"
        )

    valid_features = (
        plot_df[FEATURE_COLUMNS].notna().all(axis=1)
    )

    if not valid_features.any():

        st.error(
            "Tidak ada data fitur spesifikasi yang valid."
        )
        return

    spec_data = plot_df.loc[
        valid_features,
        FEATURE_COLUMNS
    ]

    spec_scaled = (
        spec_data - spec_data.mean()
    ) / spec_data.std(ddof=1)

    plot_df["spec_score"] = np.nan

    plot_df.loc[
        valid_features,
        "spec_score"
    ] = spec_scaled.mean(axis=1)

    plot_df["price_juta"] = (
        plot_df["price"] / 1_000_000
    )

    median_price = (
        plot_df["price"].median() / 1_000_000
    )

    plot_df = plot_df.dropna(
        subset=[
            "price_juta",
            "spec_score",
            "nama_cluster"
        ]
    )

    if plot_df.empty:

        st.error(
            "Tidak ada data yang dapat divisualisasikan."
        )
        return

    # =====================================
    # 10. CATEGORY SUMMARY
    # =====================================

    st.subheader("Distribusi Kategori Laptop")

    counts = plot_df["nama_cluster"].value_counts()

    metric_cols = st.columns(4)

    for col, name in zip(metric_cols, CLUSTER_ORDER):

        n = int(counts.get(name, 0))
        share = n / len(plot_df) * 100

        col.metric(
            name,
            f"{n:,} laptop",
            f"{share:.1f}% dari data",
            delta_color="off"
        )

    # =====================================
    # 11. INTERACTIVE SCATTER PLOT
    # =====================================

    fig = px.scatter(
        plot_df,
        x="spec_score",
        y="price_juta",
        color="nama_cluster",
        hover_name="nama_laptop",

        hover_data={
            "price": ":,.0f",
            "hasil_passmark_tunggal": ":,.0f",
            "hasil_passmark": ":,.0f",
            "ram_gb": ":.0f",
            "penyimpanan_internal_gb": ":.0f",
            "spec_score": ":.2f",
            "price_juta": False,
            "nama_cluster": True
        },

        color_discrete_map=CLUSTER_COLORS,

        category_orders={
            "nama_cluster": CLUSTER_ORDER
        },

        labels={
            "spec_score": "Specification Score",
            "price_juta": "Price (Million IDR)",
            "nama_cluster": "Laptop Category",
            "price": "Harga (IDR)",
            "hasil_passmark_tunggal": "CPU PassMark Single-Thread",
            "hasil_passmark": "CPU PassMark Multi-Thread",
            "ram_gb": "RAM (GB)",
            "penyimpanan_internal_gb": "Internal Storage (GB)"
        }
    )

    fig.add_hline(
        y=median_price,
        line_dash="dash",
        line_color="#64748B",
        line_width=1.5
    )

    fig.add_annotation(
        x=0.99,
        y=median_price,
        xref="paper",
        yref="y",
        text="<b>PREMIUM ↑</b>",
        showarrow=False,
        xanchor="right",
        yanchor="bottom",
        yshift=7,
        font=dict(
            size=11,
            color="#64748B"
        )
    )

    fig.add_annotation(
        x=0.99,
        y=median_price,
        xref="paper",
        yref="y",
        text="<b>BUDGET ↓</b>",
        showarrow=False,
        xanchor="right",
        yanchor="top",
        yshift=-7,
        font=dict(
            size=11,
            color="#64748B"
        )
    )

    fig.update_traces(
        marker=dict(
            size=9,
            opacity=0.75,
            line=dict(
                color="white",
                width=0.5
            )
        )
    )

    style_chart(fig, 590)

    fig.update_layout(
        title=dict(
            text="Harga vs Kemampuan Spesifikasi Laptop",
            x=0.02,
            xanchor="left"
        ),
        xaxis_title="Specification Score",
        yaxis_title="Harga (juta rupiah)",
        legend=dict(
            title="Kelompok Laptop",
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.02
        ),
        hovermode="closest",
        margin=dict(
            l=60,
            r=180,
            t=75,
            b=65
        )
    )

    fig.update_yaxes(
        rangemode="tozero"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.caption(
        f"Garis putus-putus menunjukkan median harga sebesar "
        f"Rp{median_price:.1f} juta. Skor Spesifikasi merupakan "
        "rata-rata empat fitur yang telah distandardisasi."
    )

    # =====================================
    # 12. FLOWCHART
    # =====================================

    st.divider()
    st.header("Alur Proses Pemodelan")

    st.write(
        "Ringkasan tahapan yang dilakukan dalam proses "
        "clustering dan segmentasi laptop."
    )

    PALET = {
        "data":     ("#E8EDF4", "#8293A8"),
        "fitur":    ("#E0F2FE", "#38A3D1"),
        "cluster":  ("#FEF3C7", "#D6A443"),
        "hasil":    ("#DCFCE7", "#65A875"),
        "harga":    ("#F3E8FF", "#A78BCA"),
        "final":    ("#E5F3E9", "#488055"),
    }

    def node(nid, label, tahap, penwidth=1.5):

        fill, border = PALET[tahap]

        return (
            f'{nid} [label="{label}", '
            f'fillcolor="{fill}", color="{border}", '
            f'penwidth={penwidth}];'
        )

    nodes = "\n".join([
        node("A", "Dataset\\nPreprocessing", "data"),
        node("B", "Seleksi 4 Fitur\\nPassmark, RAM, Storage", "fitur"),
        node("C", "Validasi\\nData", "fitur"),
        node("D", "Standardisasi\\nFitur", "fitur"),
        node("E", "Evaluasi K-Means\\nK = 2–8", "cluster"),
        node("F", "K-Means\\nK = 2", "cluster"),
        node("G", "Profil Cluster\\nStandard / Performance", "hasil"),
        node("H", "Skor Spesifikasi\\nRata-rata fitur z-score", "hasil"),
        node("I", "Segmentasi Harga\\nBudget / Premium", "harga"),
        node("J", "4 Kelompok\\nLaptop", "final", 2.2),
    ])

    flowchart = """
    digraph G {

        graph [
            rankdir=TB,
            bgcolor="transparent",
            nodesep=0.32,
            ranksep=0.55,
            margin=0,
            pad=0.08,
            splines=ortho,
            newrank=true
        ];

        node [
            shape=box,
            style="rounded,filled",
            fontname="Helvetica",
            fontsize=10,
            fontcolor="#243B53",
            fixedsize=true,
            width=2.15,
            height=0.78,
            margin=0.12
        ];

        edge [
            color="#94A3B8",
            arrowsize=0.75,
            penwidth=1.5
        ];

        __NODES__

        { rank=same; A; B; C; D; E; }
        { rank=same; J; I; H; G; F; }

        A -> B -> C -> D -> E;
        E -> F [weight=10];

        J -> I -> H -> G -> F [style=invis];

        A -> J [style=invis, weight=10];
        B -> I [style=invis, weight=10];
        C -> H [style=invis, weight=10];
        D -> G [style=invis, weight=10];

        F -> G [constraint=false];
        G -> H [constraint=false];
        H -> I [constraint=false];
        I -> J [constraint=false];
    }
    """.replace("__NODES__", nodes)

    try:

        st.graphviz_chart(
            flowchart,
            width="stretch"
        )

    except Exception:

        st.markdown(
            """
            Dataset → Seleksi Fitur → Validasi → Standardisasi
            → Evaluasi K-Means → K-Means → Profil Cluster
            → Skor Spesifikasi → Segmentasi Harga
            → 4 Kelompok Laptop
            """
        )

    # =====================================
    # 13. FLOWCHART LEGEND
    # =====================================

    legend_items = [
        ("data", "Data"),
        ("fitur", "Persiapan fitur"),
        ("cluster", "Clustering"),
        ("hasil", "Interpretasi"),
        ("harga", "Segmentasi harga"),
        ("final", "Hasil akhir")
    ]

    legend_html = "".join(
        f'<span style="display:inline-flex;align-items:center;'
        f'margin-right:18px;margin-bottom:10px;">'
        f'<span style="width:13px;height:13px;border-radius:4px;'
        f'background:{PALET[k][0]};border:1.5px solid {PALET[k][1]};'
        f'display:inline-block;margin-right:6px;"></span>'
        f'<span style="font-size:0.85rem;color:#64748B;">'
        f'{teks}</span></span>'
        for k, teks in legend_items
    )

    st.markdown(
        f'<div style="margin-top:10px;">{legend_html}</div>',
        unsafe_allow_html=True
    )
