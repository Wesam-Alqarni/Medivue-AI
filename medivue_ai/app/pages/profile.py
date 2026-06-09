"""
Medivue AI — Profile Page
Collects Age, Gender, Weight, Height → calculates + saves BMI to session.
"""

import streamlit as st
import sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.bmi_calculator import calculate_bmi, bmi_category, bmi_color


def render_profile():
    st.markdown("""
    <h2 style='color:#38BDF8; font-size:1.6rem; font-weight:700; margin-bottom:4px;'>
        👤 My Profile
    </h2>
    <p style='color:#94A3B8; font-size:0.88rem; margin-bottom:22px;'>
        Your health data is used locally to personalise predictions. Nothing is sent to a server.
    </p>
    """, unsafe_allow_html=True)

    # Pre-fill from session
    p = st.session_state.get("profile", {})

    col1, col2 = st.columns([1.1, 0.9], gap="large")

    with col1:
        st.markdown("<div class='mv-card'>", unsafe_allow_html=True)
        st.markdown("### 📝 Personal Information")

        age    = st.slider("Age (years)", 1, 100, p.get("age", 30), key="p_age")
        gender = st.selectbox("Gender", ["Male", "Female", "Prefer not to say"],
                              index=["Male","Female","Prefer not to say"].index(p.get("gender","Male")),
                              key="p_gender")

        st.markdown("---")
        st.markdown("### ⚖️ Body Measurements")

        weight = st.number_input("Weight (kg)", min_value=20.0, max_value=250.0,
                                 value=float(p.get("weight", 70.0)), step=0.5, key="p_weight")
        height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0,
                                 value=float(p.get("height", 170.0)), step=0.5, key="p_height")

        save_btn = st.button("💾  Save Profile", use_container_width=True, key="save_profile")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        # BMI live preview
        try:
            bmi   = calculate_bmi(weight, height)
            cat   = bmi_category(bmi)
            color = bmi_color(bmi)
        except Exception:
            bmi, cat, color = 0.0, "—", "#94A3B8"

        # Gauge-style BMI card
        st.markdown(f"""
        <div class='mv-card' style='text-align:center;'>
            <div style='font-size:0.85rem; color:#94A3B8; letter-spacing:0.08em;
                        text-transform:uppercase; margin-bottom:10px;'>
                Body Mass Index
            </div>
            <div style='font-size:4rem; font-weight:800; color:{color};
                        line-height:1; margin-bottom:8px;'>
                {bmi}
            </div>
            <div style='font-size:1.1rem; font-weight:600; color:{color};
                        margin-bottom:18px;'>
                {cat}
            </div>
            <div style='display:flex; justify-content:space-between;
                        font-size:0.75rem; color:#94A3B8;'>
                <span>Underweight<br><b style='color:#3B82F6;'>&lt;18.5</b></span>
                <span>Normal<br><b style='color:#22C55E;'>18.5–24.9</b></span>
                <span>Overweight<br><b style='color:#F59E0B;'>25–29.9</b></span>
                <span>Obese<br><b style='color:#EF4444;'>≥30</b></span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # BMI formula card
        st.markdown(f"""
        <div class='mv-card'>
            <h3>📐 Calculation</h3>
            <p style='font-size:0.88rem; color:#94A3B8; margin-bottom:10px;'>
                BMI = Weight (kg) ÷ Height² (m)
            </p>
            <code style='color:#38BDF8; font-size:0.95rem;'>
                {weight} ÷ ({height/100:.2f})² = <b>{bmi}</b>
            </code>
            <hr style='border-color:#334155; margin:14px 0;'>
            <p style='font-size:0.82rem; color:#94A3B8;'>
                WHO classifies BMI into four ranges. Extremes at either end
                are associated with increased health risks.
            </p>
        </div>
        """, unsafe_allow_html=True)

    # Save to session
    if save_btn:
        st.session_state.profile = {
            "age":     age,
            "gender":  gender,
            "weight":  weight,
            "height":  height,
            "bmi":     bmi,
            "bmi_cat": cat,
        }
        st.success("✅ Profile saved! You can now use the Symptom Checker.")
        st.balloons()
