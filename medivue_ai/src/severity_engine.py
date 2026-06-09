"""
Medivue AI — Severity Engine
Rule-based + weighted-score hybrid to classify severity as Low / Medium / High.
"""

import os
import pandas as pd
import numpy as np

ROOT    = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_DIR = os.path.join(ROOT, "data", "raw")

# ─── Thresholds (tunable) ─────────────────────────────────────────────────────
LOW_THRESHOLD    = 3.0
MEDIUM_THRESHOLD = 5.5

# Symptoms that immediately escalate severity regardless of score
HIGH_RISK_SYMPTOMS = {
    "chest_pain", "breathlessness", "altered_sensorium",
    "loss_of_consciousness", "high_fever", "yellowing_of_eyes",
    "blood_in_sputum", "blurred_and_distorted_vision",
    "weakness_of_one_body_side", "slurred_speech",
}


def load_weights() -> dict:
    path = os.path.join(RAW_DIR, "symptom_severity.csv")
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    df["Symptom"] = df["Symptom"].str.strip().str.lower().str.replace(" ", "_")
    return dict(zip(df["Symptom"], df["weight"]))


_WEIGHTS: dict = {}


def _ensure_weights():
    global _WEIGHTS
    if not _WEIGHTS:
        _WEIGHTS = load_weights()


def compute_severity_score(symptoms: list) -> float:
    """Weighted mean severity of a symptom list (0–7 scale)."""
    _ensure_weights()
    if not symptoms:
        return 0.0
    scores = [_WEIGHTS.get(s.strip().lower().replace(" ", "_"), 1.0) for s in symptoms]
    return float(np.mean(scores))


def classify_severity(symptoms: list, bmi: float = None, age: int = None) -> dict:
    """
    Returns:
        {
            "level":   "Low" | "Medium" | "High",
            "score":   float,
            "emoji":   str,
            "color":   str,
            "advice":  str,
        }
    """
    _ensure_weights()

    clean_syms = [s.strip().lower().replace(" ", "_") for s in symptoms]
    score = compute_severity_score(clean_syms)

    # Rule 1 — high-risk symptom override
    has_high_risk = bool(set(clean_syms) & HIGH_RISK_SYMPTOMS)

    # Rule 2 — BMI extremes
    bmi_risk = False
    if bmi is not None:
        bmi_risk = bmi < 16 or bmi > 40

    # Rule 3 — age extremes
    age_risk = False
    if age is not None:
        age_risk = age < 5 or age > 75

    # Final decision
    if has_high_risk or (score >= MEDIUM_THRESHOLD and (bmi_risk or age_risk)):
        level = "High"
    elif score >= MEDIUM_THRESHOLD or (score >= LOW_THRESHOLD and (bmi_risk or age_risk)):
        level = "Medium"
    else:
        level = "Low"

    advice_map = {
        "Low":    "Monitor symptoms at home. Rest, stay hydrated, and maintain a healthy diet. Seek care if symptoms worsen.",
        "Medium": "Consider consulting a healthcare provider within 1–2 days. Track symptoms carefully.",
        "High":   "Seek medical attention promptly. The combination of symptoms indicates a potentially serious condition.",
    }
    emoji_map  = {"Low": "🟢", "Medium": "🟡", "High": "🔴"}
    color_map  = {"Low": "#22C55E", "Medium": "#F59E0B", "High": "#EF4444"}

    return {
        "level":  level,
        "score":  round(score, 2),
        "emoji":  emoji_map[level],
        "color":  color_map[level],
        "advice": advice_map[level],
    }


if __name__ == "__main__":
    test_cases = [
        (["itching", "skin_rash"], None, None),
        (["high_fever", "fatigue", "loss_of_appetite"], None, 70),
        (["chest_pain", "breathlessness"], 35.0, 65),
    ]
    for syms, bmi, age in test_cases:
        result = classify_severity(syms, bmi, age)
        print(f"Symptoms: {syms}")
        print(f"  → {result['emoji']} {result['level']}  (score={result['score']})")
        print(f"  ℹ  {result['advice']}\n")
