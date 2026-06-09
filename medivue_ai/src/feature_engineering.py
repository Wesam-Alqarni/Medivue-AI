"""
Medivue AI — Feature Engineering
Converts cleaned text symptoms → numeric feature matrix ready for ML.
"""

import os
import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, MultiLabelBinarizer

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROC_DIR = os.path.join(ROOT, "data", "processed")
RAW_DIR  = os.path.join(ROOT, "data", "raw")


# ─── Helpers ──────────────────────────────────────────────────────────────────

def load_severity_weights() -> dict:
    """Return {symptom_name: weight} from symptom_severity.csv."""
    path = os.path.join(RAW_DIR, "symptom_severity.csv")
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    # normalise symptom names to match cleaned data
    df["Symptom"] = df["Symptom"].str.strip().str.lower().str.replace(" ", "_")
    return dict(zip(df["Symptom"], df["weight"]))


def symptom_severity_score(symptoms: list, weights: dict) -> float:
    """Aggregate severity score for a list of symptom strings."""
    if not symptoms:
        return 0.0
    return float(np.mean([weights.get(s.strip(), 1) for s in symptoms]))


def parse_symptoms(symptom_str: str) -> list:
    """'fever, cough, headache' → ['fever', 'cough', 'headache']"""
    if not isinstance(symptom_str, str) or not symptom_str.strip():
        return []
    return [s.strip() for s in symptom_str.split(",") if s.strip()]


# ─── Main pipeline ─────────────────────────────────────────────────────────────

class MedivueFeaturePipeline:
    """
    Fit on training data; transform any new data.
    Saves MLB + LabelEncoder to PROC_DIR for inference.
    """

    def __init__(self):
        self.mlb = MultiLabelBinarizer()
        self.le  = LabelEncoder()
        self.severity_weights: dict = {}
        self.feature_names_: list = []
        self.is_fitted = False

    # ── Fit ───────────────────────────────────────────────────────────────────
    def fit(self, df: pd.DataFrame):
        self.severity_weights = load_severity_weights()

        symptoms_lists = df["Symptoms"].apply(parse_symptoms)
        self.mlb.fit(symptoms_lists)

        self.le.fit(df["Disease"])
        self.is_fitted = True

        # build feature name list for interpretability
        self.feature_names_ = (
            list(self.mlb.classes_)
            + ["Age", "Gender_encoded", "BMI", "Severity_Score", "Symptom_Count"]
        )
        return self

    # ── Transform ─────────────────────────────────────────────────────────────
    def transform(self, df: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Pipeline not fitted. Call .fit() first.")

        symptoms_lists = df["Symptoms"].apply(parse_symptoms)

        # symptom binary matrix
        sym_matrix = self.mlb.transform(symptoms_lists)

        # numerical features
        age     = df["Age"].values.reshape(-1, 1)
        gender  = (df["Gender"] == "Male").astype(int).values.reshape(-1, 1)
        bmi     = df["BMI"].values.reshape(-1, 1)
        sev_sc  = np.array([
            symptom_severity_score(s, self.severity_weights)
            for s in symptoms_lists
        ]).reshape(-1, 1)
        sym_cnt = df["Symptom_Count"].values.reshape(-1, 1)

        X = np.hstack([sym_matrix, age, gender, bmi, sev_sc, sym_cnt])
        return X.astype(np.float32)

    # ── Fit + transform ───────────────────────────────────────────────────────
    def fit_transform(self, df: pd.DataFrame):
        return self.fit(df).transform(df)

    # ── Encode labels ─────────────────────────────────────────────────────────
    def encode_labels(self, y: pd.Series) -> np.ndarray:
        return self.le.transform(y)

    def decode_labels(self, y: np.ndarray) -> np.ndarray:
        return self.le.inverse_transform(y)

    # ── Persist ───────────────────────────────────────────────────────────────
    def save(self, path: str = None):
        if path is None:
            path = os.path.join(PROC_DIR, "vectorizer.pkl")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self, path)
        print(f"[feature_engineering] Pipeline saved → {path}")

    @classmethod
    def load(cls, path: str = None):
        if path is None:
            path = os.path.join(PROC_DIR, "vectorizer.pkl")
        return joblib.load(path)


# ─── Convenience function ──────────────────────────────────────────────────────

def build_features(df: pd.DataFrame, fit: bool = True):
    """
    Build X, y from a cleaned DataFrame.
    Returns (X, y_encoded, pipeline).
    """
    pipeline = MedivueFeaturePipeline()
    if fit:
        X = pipeline.fit_transform(df)
    else:
        pipeline = MedivueFeaturePipeline.load()
        X = pipeline.transform(df)

    y = pipeline.encode_labels(df["Disease"])
    return X, y, pipeline


if __name__ == "__main__":
    from src.preprocess import load_cleaned
    df = load_cleaned()
    X, y, pipe = build_features(df)
    print("X shape:", X.shape)
    print("y shape:", y.shape)
    print("Classes:", len(pipe.le.classes_))
    pipe.save()
