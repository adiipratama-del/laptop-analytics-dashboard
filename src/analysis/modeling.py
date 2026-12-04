import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score


# ==========================================
# 1. CONFIGURATION
# ==========================================

FEATURE_COLUMNS = [
    "hasil_passmark_tunggal",  # CPU PassMark Single-Thread
    "hasil_passmark",          # CPU PassMark Multi-Thread
    "ram_gb",
    "penyimpanan_internal_gb"
]

RANDOM_STATE = 42


# ==========================================
# 2. DATA VALIDATION
# ==========================================

def validate_features(df, feature_columns=FEATURE_COLUMNS):

    missing_columns = [
        col for col in feature_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Kolom tidak ditemukan: {missing_columns}"
        )

    X = df[feature_columns].apply(
        pd.to_numeric, errors="coerce"
    )

    if X.isnull().any().any():
        raise ValueError(
            "Terdapat missing values atau nilai non-numerik."
        )

    if not np.isfinite(X.to_numpy(dtype=float)).all():
        raise ValueError(
            "Terdapat nilai non-finite."
        )

    if (X < 0).any().any():
        raise ValueError(
            "Terdapat nilai negatif pada fitur."
        )

    if (X.nunique() <= 1).any():
        raise ValueError(
            "Terdapat fitur dengan nilai konstan."
        )

    return X


# ==========================================
# 3. MODEL EVALUATION
# ==========================================

def evaluate_kmeans(
    df,
    feature_columns=FEATURE_COLUMNS,
    k_values=None,
    random_state=RANDOM_STATE
):
    """
    Mengevaluasi beberapa jumlah cluster
    menggunakan Inertia dan Silhouette Score.
    """

    if k_values is None:
        k_values = list(range(2, 9))

    X = validate_features(df, feature_columns)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    results = []

    for k in k_values:

        if not 2 <= k < len(X):
            continue

        model = KMeans(
            n_clusters=k,
            random_state=random_state,
            n_init=10
        )

        labels = model.fit_predict(X_scaled)

        results.append({
            "K": k,
            "Inertia": model.inertia_,
            "Silhouette Score": silhouette_score(
                X_scaled, labels
            )
        })

    return pd.DataFrame(results)


# ==========================================
# 4. FIT FINAL K-MEANS
# ==========================================

def fit_kmeans(
    df,
    feature_columns=FEATURE_COLUMNS,
    n_clusters=2,
    random_state=RANDOM_STATE
):

    X = validate_features(df, feature_columns)

    if not 2 <= n_clusters < len(X):
        raise ValueError("Jumlah cluster tidak valid.")

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = KMeans(
        n_clusters=n_clusters,
        random_state=random_state,
        n_init=10
    )

    labels = model.fit_predict(X_scaled)

    score = silhouette_score(X_scaled, labels)

    return {
        "labels": labels,
        "model": model,
        "scaler": scaler,
        "silhouette": score,
        "inertia": model.inertia_,
        "feature_columns": feature_columns
    }


# ==========================================
# 5. PRICE SEGMENTATION
# ==========================================

def add_price_segments(
    df,
    labels,
    scaler=None,
    feature_columns=FEATURE_COLUMNS,
    price_column="price"
):

    if len(df) != len(labels):
        raise ValueError("Jumlah label tidak sama dengan data.")

    if price_column not in df.columns:
        raise ValueError(f"Kolom {price_column} tidak ditemukan.")

    X = validate_features(df, feature_columns)

    if scaler is None:
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
    else:
        X_scaled = scaler.transform(X)

    scaled_df = pd.DataFrame(
        X_scaled,
        columns=feature_columns,
        index=df.index
    )

    cluster_profile = scaled_df.groupby(
        pd.Series(labels, index=df.index)
    ).median()

    cluster_strength = cluster_profile.mean(axis=1)
    high_cluster = cluster_strength.idxmax()

    result = df.copy()
    result["cluster"] = labels

    result["kelompok_spesifikasi"] = np.where(
        result["cluster"] == high_cluster,
        "Performance",
        "Standard"
    )

    result[price_column] = pd.to_numeric(
        result[price_column],
        errors="coerce"
    )

    median_price = result[price_column].median()

    if pd.isna(median_price):
        raise ValueError("Tidak terdapat harga valid.")

    result["kategori_harga"] = np.select(
        [
            result[price_column].isna(),
            result[price_column] < median_price
        ],
        [
            "Tidak Tersedia",
            "Budget"
        ],
        default="Premium"
    )

    result["nama_cluster"] = np.where(
        result["kategori_harga"] == "Tidak Tersedia",
        "Harga Tidak Tersedia",
        result["kelompok_spesifikasi"]
        + " "
        + result["kategori_harga"]
    )

    return result


# ==========================================
# 6. CLUSTER SUMMARY
# ==========================================

def summarize_clusters(
    df,
    labels,
    feature_columns=FEATURE_COLUMNS
):

    data = df.copy()
    data["cluster"] = labels

    summary = data.groupby("cluster").agg(
        jumlah_laptop=("cluster", "size"),
        **{
            col: (col, "median")
            for col in feature_columns
        },
        **(
            {"median_harga": ("price", "median")}
            if "price" in data.columns else {}
        )
    ).reset_index()

    return summary


# ==========================================
# 7. SAVE RESULTS
# ==========================================

def save_cluster_results(
    df,
    labels,
    output_path="data/processed/clustered_laptops.csv",
    scaler=None
):

    result = add_price_segments(
        df=df,
        labels=labels,
        scaler=scaler
    )

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    result.to_csv(path, index=False)

    return result


# ==========================================
# 8. COMPLETE MODELING PIPELINE
# ==========================================

def run_clustering(
    df,
    n_clusters=2,
    feature_columns=FEATURE_COLUMNS
):
    """
    Menjalankan seluruh proses:
    evaluasi -> fitting -> interpretasi -> penyimpanan.
    """

    evaluation = evaluate_kmeans(
        df,
        feature_columns=feature_columns
    )

    fitted = fit_kmeans(
        df,
        feature_columns=feature_columns,
        n_clusters=n_clusters
    )

    clustered_data = save_cluster_results(
        df=df,
        labels=fitted["labels"],
        scaler=fitted["scaler"]
    )

    summary = summarize_clusters(
        df,
        fitted["labels"],
        feature_columns
    )

    return {
        "evaluation": evaluation,
        "model": fitted["model"],
        "scaler": fitted["scaler"],
        "labels": fitted["labels"],
        "silhouette": fitted["silhouette"],
        "inertia": fitted["inertia"],
        "selected_k": n_clusters,
        "clustered_data": clustered_data,
        "summary": summary
    }
