
import pandas as pd


def prepare_laptop_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Menyiapkan dataset laptop untuk analisis.

    Tahapan:
    1. Membuat salinan dataset agar raw data tetap aman.
    2. Menyeragamkan penanda 'Tidak Diketahui'
       menjadi nilai missing (pd.NA).
    3. Mengembalikan dataset hasil preprocessing.
    """

    # Membuat salinan dataset
    processed_df = df.copy()

    # Menyeragamkan penanda informasi tidak tersedia
    processed_df = processed_df.replace(
        to_replace=r"^\s*Tidak Diketahui\s*$",
        value=pd.NA,
        regex=True
    )

    return processed_df


def get_data_quality_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Membuat ringkasan kualitas data untuk setiap variabel.
    """

    summary = pd.DataFrame({
        "tipe_data": df.dtypes.astype(str),
        "jumlah_data_tersedia": df.notna().sum(),
        "jumlah_missing": df.isna().sum(),
        "persentase_missing": (
            df.isna().mean() * 100
        ).round(2),
        "jumlah_nilai_unik": df.nunique(dropna=True)
    })

    return summary
def get_constant_columns(df: pd.DataFrame) -> list[str]:
    """
    Mengidentifikasi kolom yang hanya memiliki satu nilai unik.

    Kolom konstan tidak memiliki variasi sehingga tidak
    memberikan informasi pembeda dalam analisis statistik.
    """

    constant_columns = [
        col
        for col in df.columns
        if df[col].nunique(dropna=False) == 1
    ]

    return constant_columns