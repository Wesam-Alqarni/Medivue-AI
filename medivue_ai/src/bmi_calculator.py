"""
Medivue AI — BMI Calculator
Calculates Body Mass Index and returns category label.
"""


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    """Return BMI rounded to 2 decimal places."""
    if height_cm <= 0:
        raise ValueError("Height must be > 0")
    height_m = height_cm / 100.0
    return round(weight_kg / (height_m ** 2), 2)


def bmi_category(bmi: float) -> str:
    """Classify BMI into WHO categories."""
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25.0:
        return "Normal"
    elif bmi < 30.0:
        return "Overweight"
    else:
        return "Obese"


def bmi_color(bmi: float) -> str:
    """Return a hex color for the BMI category (used in Streamlit UI)."""
    cat = bmi_category(bmi)
    return {
        "Underweight": "#3B82F6",
        "Normal":      "#22C55E",
        "Overweight":  "#F59E0B",
        "Obese":       "#EF4444",
    }[cat]


if __name__ == "__main__":
    for w, h in [(50, 170), (70, 170), (90, 170), (110, 170)]:
        b = calculate_bmi(w, h)
        print(f"Weight={w}kg  Height={h}cm  BMI={b}  → {bmi_category(b)}")
