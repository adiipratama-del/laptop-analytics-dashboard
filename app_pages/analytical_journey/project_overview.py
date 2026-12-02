import streamlit as st


def _inject_styles() -> None:
    st.markdown(
        """
        <style>
        .overview-page {
            color: #163B68;
        }
        .overview-hero {
            position: relative;
            overflow: hidden;
            border: 1px solid rgba(112, 165, 224, .24);
            border-radius: 26px;
            padding: clamp(2rem, 4vw, 3.4rem);
            background:
                radial-gradient(circle at 86% 12%, rgba(115, 194, 255, .44), transparent 32%),
                linear-gradient(125deg, #F7FBFF 0%, #EAF4FF 48%, #DCEEFF 100%);
            margin: .25rem 0 2rem;
        }
        .overview-hero-tag {
            display: inline-flex;
            border: 1px solid rgba(54, 117, 190, .20);
            border-radius: 99px;
            background: rgba(255,255,255,.62);
            padding: .38rem .8rem;
            color: #3977B9;
            font-size: .76rem;
            font-weight: 700;
            letter-spacing: .08em;
            text-transform: uppercase;
        }
        .overview-hero h1 {
            color: #163D70 !important;
            font-size: clamp(2.3rem, 5vw, 4rem);
            line-height: 1.04;
            letter-spacing: -.045em;
            margin: 1.1rem 0 .8rem;
            max-width: 760px;
        }
        .overview-hero .hero-lead {
            color: #38628D;
            font-size: clamp(1.05rem, 2vw, 1.3rem);
            font-weight: 600;
            line-height: 1.5;
            max-width: 720px;
        }
        .overview-hero .hero-copy {
            color: #557493;
            line-height: 1.7;
            max-width: 700px;
            margin-top: .8rem;
        }
        .overview-section {
            margin: 2.1rem 0 .8rem;
        }
        .overview-section-kicker {
            color: #4A8BCB;
            font-size: .75rem;
            font-weight: 800;
            letter-spacing: .12em;
            text-transform: uppercase;
            margin-bottom: .35rem;
        }
        .overview-section-title {
            color: #173F70;
            font-size: clamp(1.45rem, 2.5vw, 2rem);
            font-weight: 750;
            letter-spacing: -.025em;
            margin: 0 0 .5rem;
        }
        .overview-section-intro {
            color: #63809C;
            line-height: 1.65;
            max-width: 780px;
            margin-bottom: 1.2rem;
        }
        .overview-background {
            border: 1px solid #E0EAF5;
            background: linear-gradient(145deg, #FFFFFF, #F6FAFF);
            border-radius: 20px;
            padding: 1.45rem 1.5rem;
            box-shadow: 0 8px 26px rgba(44, 89, 138, .045);
            height: 100%;
        }
        .overview-background h3 {
            color: #214D7D !important;
            font-size: 1.05rem;
            margin: 0 0 .6rem;
        }
        .overview-background p {
            color: #597895;
            line-height: 1.7;
            font-size: .94rem;
            margin: 0;
        }
        .overview-objective {
            border: 1px solid #DCE9F7;
            background: #FFFFFF;
            border-radius: 17px;
            padding: 1.15rem 1.2rem;
            height: 100%;
            box-shadow: 0 6px 20px rgba(46, 92, 145, .04);
        }
        .overview-objective .objective-index {
            color: #62A6E6;
            font-size: .75rem;
            font-weight: 800;
            letter-spacing: .08em;
            margin-bottom: .45rem;
        }
        .overview-objective h3 {
            color: #204B7B !important;
            font-size: 1rem;
            margin: 0 0 .4rem;
        }
        .overview-objective p {
            color: #6A829B;
            font-size: .88rem;
            line-height: 1.6;
            margin: 0;
        }
        .journey-wrap {
            border: 1px solid #DCE9F7;
            border-radius: 22px;
            padding: 1.25rem;
            background:
                radial-gradient(circle at 100% 0%, rgba(199, 231, 255, .55), transparent 34%),
                linear-gradient(145deg, #FBFDFF, #F2F8FF);
        }
        .journey-flow {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: .85rem;
        }
        .journey-node {
            position: relative;
            background: rgba(255,255,255,.9);
            border: 1px solid #DCE9F7;
            border-radius: 16px;
            padding: 1.05rem;
            min-height: 140px;
            box-shadow: 0 6px 16px rgba(45, 90, 140, .04);
        }
        .journey-node .node-number {
            color: #68A9E5;
            font-size: .72rem;
            font-weight: 800;
            letter-spacing: .1em;
        }
        .journey-node h3 {
            color: #204B7B !important;
            font-size: .98rem;
            margin: .35rem 0 .35rem;
        }
        .journey-node p {
            color: #7189A2;
            font-size: .83rem;
            line-height: 1.55;
            margin: 0;
        }
        .journey-node.final {
            background: linear-gradient(145deg, #EAF4FF, #DCEEFF);
            border-color: #C8E1FA;
        }
        .overview-footer {
            margin-top: 1.4rem;
            padding: 1rem 1.2rem;
            border-left: 3px solid #6AADE8;
            background: #F3F8FE;
            border-radius: 0 14px 14px 0;
            color: #5A7897;
            line-height: 1.65;
            font-size: .9rem;
        }
        @media (max-width: 800px) {
            .journey-flow { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        }
        @media (max-width: 520px) {
            .journey-flow { grid-template-columns: 1fr; }
            .overview-hero { padding: 1.6rem 1.25rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _section(kicker: str, title: str, intro: str = "") -> None:
    intro_html = f'<div class="overview-section-intro">{intro}</div>' if intro else ""
    st.markdown(
        f"""
        <div class="overview-section">
            <div class="overview-section-kicker">{kicker}</div>
            <h2 class="overview-section-title">{title}</h2>
            {intro_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def _background_card(title: str, description: str) -> None:
    st.markdown(
        f"""
        <div class="overview-background">
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _objective_card(number: str, title: str, description: str) -> None:
    st.markdown(
        f"""
        <div class="overview-objective">
            <div class="objective-index">{number}</div>
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render() -> None:
    _inject_styles()

    st.markdown(
        """
        <div class="overview-page">
            <section class="overview-hero">
                <div class="overview-hero-tag">Pengantar Sains Data · Data Exploration</div>
                <h1>Laptop Analytics Dashboard</h1>
                <div class="hero-lead">Memahami pasar laptop melalui data, spesifikasi, dan harga.</div>
                <div class="hero-copy">
                    Mengeksplorasi beragam karakteristik laptop untuk melihat bagaimana spesifikasi,
                    teknologi, dan harga membentuk perbedaan antarperangkat serta pola di pasar.
                </div>
            </section>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _section(
        "01 · Latar Belakang",
        "Memilih laptop bukan sekadar membandingkan harga.",
        "Setiap laptop memiliki kombinasi spesifikasi, fitur, dan karakteristik yang berbeda. "
        "Perbedaan tersebut membuat laptop tidak selalu dapat dibandingkan hanya melalui satu aspek.",
    )

    background_cols = st.columns(2, gap="medium")
    with background_cols[0]:
        _background_card(
            "Kompleksitas Spesifikasi",
            "Prosesor, GPU, memori, penyimpanan, layar, dan fitur lainnya membentuk "
            "karakteristik perangkat yang saling beragam.",
        )
    with background_cols[1]:
        _background_card(
            "Perbedaan Harga dan Kemampuan",
            "Harga menjadi salah satu pertimbangan dalam memilih laptop, tetapi perlu "
            "dipahami bersama karakteristik dan kemampuan spesifikasi yang ditawarkan.",
        )

    _section(
        "02 · Tujuan Proyek",
        "Mengubah data menjadi pemahaman yang lebih bermakna.",
        "Analisis dilakukan untuk mengeksplorasi pasar, memahami hubungan antarvariabel, "
        "dan menemukan pola karakteristik laptop berdasarkan data.",
    )

    objectives = [
        ("01", "Eksplorasi Pasar", "Memahami distribusi harga, karakteristik laptop, serta variasi produk di pasar."),
        ("02", "Analisis Hubungan", "Mengeksplorasi hubungan antara harga, spesifikasi, dan karakteristik laptop lainnya."),
        ("03", "Identifikasi Pola", "Menemukan pola dan kesamaan karakteristik antarperangkat melalui pendekatan analisis data."),
        ("04", "Segmentasi Laptop", "Mengelompokkan laptop berdasarkan kemiripan karakteristik untuk melihat struktur kelompok perangkat."),
    ]
    objective_cols = st.columns(2, gap="medium")
    for i, (number, title, description) in enumerate(objectives):
        with objective_cols[i % 2]:
            _objective_card(number, title, description)

    _section(
        "03 · Analytical Journey",
        "Perjalanan analisis data",
        "Analisis dilakukan secara bertahap, mulai dari memahami data hingga menyusun "
        "kesimpulan berdasarkan hasil eksplorasi dan pemodelan.",
    )

    journey = [
        ("01", "Data Overview", "Memahami struktur, karakteristik, dan kualitas dataset."),
        ("02", "Exploratory Data Analysis", "Mengeksplorasi distribusi, karakteristik pasar, dan pola antarvariabel."),
        ("03", "Data Preprocessing", "Menyiapkan data agar sesuai dengan kebutuhan analisis dan pemodelan."),
        ("04", "Modeling", "Menerapkan metode analisis untuk mengidentifikasi pola dan kelompok laptop."),
        ("05", "Key Insights", "Merangkum temuan utama yang diperoleh dari proses analisis."),
        ("06", "Conclusion & Recommendations", "Menyusun kesimpulan dan rekomendasi berdasarkan temuan yang diperoleh."),
    ]

    nodes = []
    for number, title, description in journey:
        final_class = " final" if number == "06" else ""
        nodes.append(
            f"""
            <div class="journey-node{final_class}">
                <div class="node-number">TAHAP {number}</div>
                <h3>{title}</h3>
                <p>{description}</p>
            </div>
            """
        )

    st.markdown(
        f"""
        <div class="journey-wrap">
            <div class="journey-flow">
                {''.join(nodes)}
            </div>
        </div>
        <div class="overview-footer">
            Setiap tahapan saling terhubung. Interpretasi dan rekomendasi akan disusun
            berdasarkan hasil analisis aktual, bukan asumsi awal.
        </div>
        """,
        unsafe_allow_html=True,
    )
