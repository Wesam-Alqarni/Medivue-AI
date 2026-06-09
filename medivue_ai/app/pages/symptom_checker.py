"""
Medivue AI — Symptom Checker Page
Core prediction interface: select symptoms → top-3 diseases + severity.
"""

import os
import sys
import joblib
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import streamlit as st

# ─── Load assets once ─────────────────────────────────────────────────────────
@st.cache_resource
def load_model_and_pipeline():
    proc = os.path.join(ROOT, "data", "processed", "vectorizer.pkl")
    mdl  = os.path.join(ROOT, "models", "random_forest.pkl")
    pipeline = joblib.load(proc)
    model    = joblib.load(mdl)
    return pipeline, model


@st.cache_data
def load_support_data():
    desc_path = os.path.join(ROOT, "data", "raw", "symptom_description.csv")
    prec_path = os.path.join(ROOT, "data", "raw", "symptom_precaution.csv")
    sev_path  = os.path.join(ROOT, "data", "raw", "symptom_severity.csv")
    desc = pd.read_csv(desc_path)
    prec = pd.read_csv(prec_path)
    sev  = pd.read_csv(sev_path)
    desc["Disease"] = desc["Disease"].str.strip()
    prec["Disease"] = prec["Disease"].str.strip()
    return desc, prec, sev


@st.cache_data
def get_all_symptoms():
    """Return sorted list of all known symptoms from the pipeline."""
    pipeline, _ = load_model_and_pipeline()
    return sorted(pipeline.mlb.classes_)


def predict_top3(symptoms: list, age: int, gender: str, bmi: float, weight: float, height: float):
    """Return list of (disease, probability) for top 3."""
    pipeline, model = load_model_and_pipeline()

    row = pd.DataFrame([{
        "Symptoms":      ", ".join(symptoms),
        "Symptom_Count": len(symptoms),
        "Age":           age,
        "Gender":        gender,
        "Weight_kg":     weight,
        "Height_cm":     height,
        "BMI":           bmi,
    }])
    X = pipeline.transform(row)
    proba = model.predict_proba(X)[0]
    top3_idx = np.argsort(proba)[-3:][::-1]
    top3 = [(pipeline.le.classes_[i], round(proba[i] * 100, 1)) for i in top3_idx]
    return top3


# ─── Main render ──────────────────────────────────────────────────────────────
def render_symptom_checker():
    from src.severity_engine import classify_severity
    from src.bmi_calculator import calculate_bmi, bmi_category

    pipeline, _ = load_model_and_pipeline()
    desc_df, prec_df, _ = load_support_data()
    all_symptoms = get_all_symptoms()

    st.markdown("""
    <h2 style='color:#38BDF8; font-size:1.6rem; font-weight:700; margin-bottom:4px;'>
        🔬 Symptom Checker
    </h2>
    <p style='color:#94A3B8; font-size:0.88rem; margin-bottom:6px;'>
        Select your symptoms below. The AI will predict the most likely conditions and severity.
    </p>
    <div class='disclaimer'>
        ⚠️ <b>Disclaimer:</b> This is an educational AI tool. Predictions are not medical diagnoses.
        Always consult a qualified healthcare professional.
    </div>
    """, unsafe_allow_html=True)

    # ── Profile quick-fill ────────────────────────────────────────────────────
    p = st.session_state.get("profile", {})
    with st.expander("⚙️  Patient Parameters (auto-filled from Profile)", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        age    = c1.number_input("Age",        min_value=1,   max_value=100, value=int(p.get("age",30)))
        gender = c2.selectbox("Gender",  ["Male","Female","Prefer not to say"],
                               index=["Male","Female","Prefer not to say"].index(p.get("gender","Male")))
        weight = c3.number_input("Weight (kg)", min_value=20.0, max_value=250.0,
                                  value=float(p.get("weight", 70.0)), step=0.5)
        height = c4.number_input("Height (cm)", min_value=100.0, max_value=250.0,
                                  value=float(p.get("height", 170.0)), step=0.5)

    try:
        bmi = calculate_bmi(weight, height)
    except Exception:
        bmi = 22.0

    # ── Symptom selection ─────────────────────────────────────────────────────
    st.markdown("### 🩺 Select Symptoms")

    # Search / filter box
    search = st.text_input("🔍 Filter symptoms", placeholder="Type to search…", key="sym_search")
    filtered = [s for s in all_symptoms if search.lower().replace(" ","_") in s] if search else all_symptoms

    # Display as grid of checkboxes
    if "selected_symptoms" not in st.session_state:
        st.session_state.selected_symptoms = []

    # Quick-clear button
    col_hdr, col_clr = st.columns([5, 1])
    with col_clr:
        if st.button("✖ Clear", key="clear_syms"):
            st.session_state.selected_symptoms = []
            st.rerun()

    with st.container():
        # 5 columns of checkboxes
        n_cols = 5
        cols   = st.columns(n_cols)
        new_selected = []
        for i, sym in enumerate(filtered):
            with cols[i % n_cols]:
                checked = sym in st.session_state.selected_symptoms
                if st.checkbox(sym.replace("_", " ").title(), value=checked, key=f"cb_{sym}"):
                    new_selected.append(sym)

    # Merge with previously selected symptoms not in current filter view
    hidden_selected = [s for s in st.session_state.selected_symptoms if s not in filtered]
    st.session_state.selected_symptoms = hidden_selected + new_selected
    selected = st.session_state.selected_symptoms

    # Show selected pill tags
    if selected:
        tags = " ".join([
            f"<span style='background:rgba(56,189,248,0.15);color:#38BDF8;"
            f"border:1px solid rgba(56,189,248,0.3);border-radius:99px;"
            f"padding:3px 12px;font-size:0.78rem;margin:2px;display:inline-block;'>"
            f"{s.replace('_',' ').title()}</span>"
            for s in selected
        ])
        st.markdown(f"**Selected ({len(selected)}):** {tags}", unsafe_allow_html=True)

    st.markdown("---")

    # ── Predict button ────────────────────────────────────────────────────────
    predict_btn = st.button("🔮  Analyse Symptoms", use_container_width=True,
                            disabled=(len(selected) == 0))

    if predict_btn and selected:
        with st.spinner("Running AI prediction…"):
            top3      = predict_top3(selected, age, gender, bmi, weight, height)
            severity  = classify_severity(selected, bmi, age)

        st.markdown("---")
        st.markdown("## 📊 Prediction Results")

        # ── Severity banner ───────────────────────────────────────────────────
        sev_level = severity["level"]
        sev_color = severity["color"]
        st.markdown(f"""
        <div style='background:rgba{{"Low":"(34,197,94","Medium":"(245,158,11","High":"(239,68,68"}.get("{sev_level}","(56,189,248"),0.1)};
             border:1px solid {sev_color}44;border-radius:12px;
             padding:16px 22px;margin-bottom:20px;display:flex;align-items:center;gap:14px;'>
            <div style='font-size:2rem;'>{severity['emoji']}</div>
            <div>
                <div style='font-size:1.05rem;font-weight:700;color:{sev_color};'>
                    Severity: {sev_level}
                </div>
                <div style='font-size:0.86rem;color:#94A3B8;margin-top:3px;'>
                    {severity['advice']}
                </div>
                <div style='font-size:0.8rem;color:#64748B;margin-top:5px;'>
                    Symptom severity score: <b style='color:{sev_color};'>{severity['score']}</b> / 7.0
                </div>
            </div>
        </div>
        """.replace(
            'rgba{"Low":"(34,197,94","Medium":"(245,158,11","High":"(239,68,68"}.get("Low","(56,189,248")',
            "rgba(34,197,94"
        ).replace(
            'rgba{"Low":"(34,197,94","Medium":"(245,158,11","High":"(239,68,68"}.get("Medium","(56,189,248")',
            "rgba(245,158,11"
        ).replace(
            'rgba{"Low":"(34,197,94","Medium":"(245,158,11","High":"(239,68,68"}.get("High","(56,189,248")',
            "rgba(239,68,68"
        ),
        unsafe_allow_html=True)

        sev_bg = {"Low": "rgba(34,197,94,0.1)", "Medium": "rgba(245,158,11,0.1)",
                  "High": "rgba(239,68,68,0.1)"}[sev_level]
        sev_border = {"Low": "#22C55E44", "Medium": "#F59E0B44", "High": "#EF444444"}[sev_level]
        st.markdown(f"""
        <div style='background:{sev_bg};border:1px solid {sev_border};border-radius:12px;
             padding:16px 22px;margin-bottom:20px;display:flex;align-items:center;gap:14px;'>
            <div style='font-size:2rem;'>{severity['emoji']}</div>
            <div>
                <div style='font-size:1.05rem;font-weight:700;color:{sev_color};'>
                    Severity: {sev_level}
                </div>
                <div style='font-size:0.86rem;color:#94A3B8;margin-top:3px;'>{severity['advice']}</div>
                <div style='font-size:0.8rem;color:#64748B;margin-top:5px;'>
                    Symptom severity score: <b style='color:{sev_color};'>{severity['score']}</b> / 7.0
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Top-3 Disease Cards ───────────────────────────────────────────────
        rank_colors  = ["#38BDF8", "#22C55E", "#94A3B8"]
        rank_labels  = ["🥇 Most Likely", "🥈 Possible", "🥉 Less Likely"]
        rank_borders = ["rgba(56,189,248,0.35)", "rgba(34,197,94,0.3)", "rgba(148,163,184,0.25)"]

        for rank, (disease, prob) in enumerate(top3):
            c_main = rank_colors[rank]
            c_brd  = rank_borders[rank]

            # Get description and precautions
            desc_row  = desc_df[desc_df["Disease"] == disease]
            prec_row  = prec_df[prec_df["Disease"] == disease]
            desc_text = desc_row["Description"].values[0] if len(desc_row) else "No description available."
            if len(prec_row):
                prec_cols = [c for c in prec_df.columns if c.startswith("Precaution")]
                precs = [str(prec_row[c].values[0]) for c in prec_cols
                         if pd.notna(prec_row[c].values[0]) and str(prec_row[c].values[0]).strip()]
            else:
                precs = ["Consult a healthcare professional."]

            # Recommendation
            if sev_level == "High" or prob >= 60:
                rec_icon, rec_text = "🏥", "Visit a doctor promptly."
                rec_color = "#EF4444"
            elif sev_level == "Medium" or prob >= 35:
                rec_icon, rec_text = "👨‍⚕️", "Schedule a doctor visit within 2 days."
                rec_color = "#F59E0B"
            else:
                rec_icon, rec_text = "🏠", "Home care and monitoring advised."
                rec_color = "#22C55E"

            with st.container():
                st.markdown(f"""
                <div style='background:#1E293B;border:1px solid {c_brd};
                     border-left:4px solid {c_main};border-radius:14px;
                     padding:20px 24px;margin-bottom:16px;'>
                    <div style='display:flex;justify-content:space-between;align-items:flex-start;
                                flex-wrap:wrap;gap:10px;'>
                        <div>
                            <span style='font-size:0.75rem;color:#64748B;text-transform:uppercase;
                                         letter-spacing:0.08em;'>{rank_labels[rank]}</span>
                            <h3 style='color:{c_main};font-size:1.25rem;font-weight:700;
                                       margin:4px 0 0 0;'>{disease}</h3>
                        </div>
                        <div style='text-align:right;'>
                            <div style='font-size:2rem;font-weight:800;color:{c_main};
                                        line-height:1;'>{prob}%</div>
                            <div style='font-size:0.72rem;color:#64748B;'>probability</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Probability bar
                st.progress(int(prob))

                # Detail expander
                with st.expander("📋 Details, Precautions & Recommendation"):
                    e1, e2 = st.columns([1.2, 0.8])
                    with e1:
                        st.markdown(f"**📖 About {disease}**")
                        st.markdown(f"<p style='color:#94A3B8;font-size:0.9rem;'>{desc_text}</p>",
                                    unsafe_allow_html=True)

                    with e2:
                        st.markdown("**🛡️ Precautions**")
                        for pr in precs:
                            st.markdown(f"<p style='color:#94A3B8;font-size:0.88rem;'>✅ {pr.strip()}</p>",
                                        unsafe_allow_html=True)

                        st.markdown("**💡 Recommendation**")
                        st.markdown(f"""
                        <div style='background:rgba(255,255,255,0.04);border-radius:8px;
                             padding:10px 14px;border-left:3px solid {rec_color};'>
                            <span style='font-size:1.1rem;'>{rec_icon}</span>
                            <span style='color:{rec_color};font-weight:600;font-size:0.9rem;
                                         margin-left:6px;'>{rec_text}</span>
                        </div>
                        """, unsafe_allow_html=True)

        # ── BMI summary strip ─────────────────────────────────────────────────
        from src.bmi_calculator import bmi_category, bmi_color
        bmi_cat   = bmi_category(bmi)
        bmi_clr   = bmi_color(bmi)
        st.markdown(f"""
        <div style='background:#1E293B;border:1px solid #334155;border-radius:12px;
             padding:14px 22px;margin-top:10px;display:flex;gap:32px;flex-wrap:wrap;'>
            <div>
                <div style='font-size:0.72rem;color:#64748B;text-transform:uppercase;'>Age</div>
                <div style='font-weight:700;color:#F1F5F9;'>{age} yrs</div>
            </div>
            <div>
                <div style='font-size:0.72rem;color:#64748B;text-transform:uppercase;'>Gender</div>
                <div style='font-weight:700;color:#F1F5F9;'>{gender}</div>
            </div>
            <div>
                <div style='font-size:0.72rem;color:#64748B;text-transform:uppercase;'>Weight</div>
                <div style='font-weight:700;color:#F1F5F9;'>{weight} kg</div>
            </div>
            <div>
                <div style='font-size:0.72rem;color:#64748B;text-transform:uppercase;'>Height</div>
                <div style='font-weight:700;color:#F1F5F9;'>{height} cm</div>
            </div>
            <div>
                <div style='font-size:0.72rem;color:#64748B;text-transform:uppercase;'>BMI</div>
                <div style='font-weight:700;color:{bmi_clr};'>{bmi} — {bmi_cat}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    elif not selected and predict_btn:
        st.warning("Please select at least one symptom before analysing.")
