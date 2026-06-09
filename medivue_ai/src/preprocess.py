"""
Medivue AI — Data Preprocessing Module
Cleans the raw symptom dataset and prepares it for ML training.
"""

import os
import re
import pandas as pd
import numpy as np


# ─── Paths ────────────────────────────────────────────────────────────────────
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_DIR = os.path.join(ROOT, "data", "raw")
PROC_DIR = os.path.join(ROOT, "data", "processed")


def load_raw_datasets():
    """Load all four raw CSV files."""
    main = pd.read_csv(os.path.join(RAW_DIR, "dataset.csv"))
    severity = pd.read_csv(os.path.join(RAW_DIR, "symptom_severity.csv"))
    description = pd.read_csv(os.path.join(RAW_DIR, "symptom_description.csv"))
    precaution = pd.read_csv(os.path.join(RAW_DIR, "symptom_precaution.csv"))
    return main, severity, description, precaution


def clean_symptom_name(s: str) -> str:
    """Normalise a single symptom string."""
    if not isinstance(s, str):
        return ""
    return re.sub(r"\s+", "_", s.strip().lower().replace(" ", "_"))


def melt_symptoms(df: pd.DataFrame) -> pd.DataFrame:
    """
    The raw dataset has Symptom_1 … Symptom_17 columns.
    Melt them into one 'Symptoms' column (comma-separated list per row).
    """
    symptom_cols = [c for c in df.columns if c.startswith("Symptom_")]
    df = df.copy()

    # clean every symptom cell
    for col in symptom_cols:
        df[col] = df[col].apply(clean_symptom_name)

    # build one list per patient row
    def row_to_symptom_list(row):
        syms = [row[c] for c in symptom_cols if row[c]]
        return ", ".join(sorted(set(syms)))

    df["Symptoms"] = df.apply(row_to_symptom_list, axis=1)
    df["Symptom_Count"] = df["Symptoms"].apply(lambda s: len(s.split(", ")) if s else 0)

    # drop raw columns
    df = df.drop(columns=symptom_cols)
    return df


def clean_disease_name(s: str) -> str:
    """Strip leading/trailing whitespace from disease labels."""
    return s.strip() if isinstance(s, str) else s


def build_cleaned_dataset(save: bool = True) -> pd.DataFrame:
    """Full pipeline: load → clean → save cleaned_data.csv."""
    main, severity, description, precaution = load_raw_datasets()

    # ── Clean disease names ──────────────────────────────────────────────────
    main["Disease"] = main["Disease"].apply(clean_disease_name)

    # ── Melt symptom columns ─────────────────────────────────────────────────
    cleaned = melt_symptoms(main)

    # ── Add Patient_ID if missing ────────────────────────────────────────────
    if "Patient_ID" not in cleaned.columns:
        cleaned.insert(0, "Patient_ID", range(1, len(cleaned) + 1))

    # ── Add synthetic Age / Gender / Weight / Height for demonstration ────────
    rng = np.random.default_rng(42)
    n = len(cleaned)
    cleaned["Age"] = rng.integers(5, 90, size=n)
    cleaned["Gender"] = rng.choice(["Male", "Female"], size=n)
    cleaned["Weight_kg"] = rng.integers(40, 120, size=n).astype(float)
    cleaned["Height_cm"] = rng.integers(145, 195, size=n).astype(float)

    # ── BMI ──────────────────────────────────────────────────────────────────
    from src.bmi_calculator import calculate_bmi
    cleaned["BMI"] = cleaned.apply(
        lambda r: calculate_bmi(r["Weight_kg"], r["Height_cm"]), axis=1
    )

    # ── Drop duplicates / nulls ───────────────────────────────────────────────
    cleaned.dropna(subset=["Disease", "Symptoms"], inplace=True)
    cleaned.drop_duplicates(inplace=True)
    cleaned.reset_index(drop=True, inplace=True)

    if save:
        os.makedirs(PROC_DIR, exist_ok=True)
        out = os.path.join(PROC_DIR, "cleaned_data.csv")
        cleaned.to_csv(out, index=False)
        print(f"[preprocess] Saved cleaned_data.csv → {out}  ({len(cleaned)} rows)")

    return cleaned


def load_cleaned() -> pd.DataFrame:
    path = os.path.join(PROC_DIR, "cleaned_data.csv")
    if not os.path.exists(path):
        return build_cleaned_dataset(save=True)
    return pd.read_csv(path)


if __name__ == "__main__":
    df = build_cleaned_dataset()
    print(df.head())
    print(df.shape)
    print(df["Disease"].value_counts().head(10))
