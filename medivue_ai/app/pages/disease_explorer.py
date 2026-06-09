"""
Medivue AI — Disease Explorer Page
Browse all 41 diseases, their descriptions, precautions, and associated symptoms.
"""

import os
import sys
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import streamlit as st


@st.cache_data
def load_all_data():
    raw = os.path.join(ROOT, "data", "raw")
    dataset  = pd.read_csv(os.path.join(raw, "dataset.csv"))
    desc_df  = pd.read_csv(os.path.join(raw, "symptom_description.csv"))
    prec_df  = pd.read_csv(os.path.join(raw, "symptom_precaution.csv"))

    # Clean disease names
    for df in [dataset, desc_df, prec_df]:
        df["Disease"] = df["Disease"].str.strip()

    return dataset, desc_df, prec_df


def get_disease_symptoms(dataset: pd.DataFrame, disease: str) -> list:
    """Return unique symptom list for a given disease."""
    rows = dataset[dataset["Disease"] == disease]
    symptom_cols = [c for c in dataset.columns if c.startswith("Symptom_")]
    syms = set()
    for _, row in rows.iterrows():
        for col in symptom_cols:
            val = row[col]
            if isinstance(val, str) and val.strip():
                syms.add(val.strip().replace("_", " ").title())
    return sorted(syms)


def render_disease_explorer():
    dataset, desc_df, prec_df = load_all_data()
    all_diseases = sorted(dataset["Disease"].unique().tolist())

    st.markdown("""
    <h2 style='color:#38BDF8; font-size:1.6rem; font-weight:700; margin-bottom:4px;'>
        📖 Disease Explorer
    </h2>
    <p style='color:#94A3B8; font-size:0.88rem; margin-bottom:18px;'>
        Browse the 41 conditions in the Medivue knowledge base. Search or browse alphabetically.
    </p>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1.8], gap="large")

    # ── Left: Search + Disease list ──────────────────────────────────────────
    with col1:
        search = st.text_input("🔍 Search disease", placeholder="e.g. Diabetes, Malaria…")
        filtered = [d for d in all_diseases
                    if search.lower() in d.lower()] if search else all_diseases

        st.markdown(f"""
        <div style='font-size:0.78rem;color:#64748B;margin-bottom:8px;'>
            {len(filtered)} condition{"s" if len(filtered)!=1 else ""} found
        </div>
        """, unsafe_allow_html=True)

        # Highlight selected
        if "explorer_disease" not in st.session_state:
            st.session_state.explorer_disease = filtered[0] if filtered else None

        for d in filtered:
            is_sel = d == st.session_state.explorer_disease
            bg     = "rgba(56,189,248,0.12)" if is_sel else "transparent"
            border = "#38BDF8" if is_sel else "transparent"
            color  = "#38BDF8" if is_sel else "#94A3B8"
            if st.button(d, key=f"dis_{d}", use_container_width=True):
                st.session_state.explorer_disease = d

    # ── Right: Disease detail ──────────────────────────────────────────────
    with col2:
        selected_disease = st.session_state.get("explorer_disease")
        if not selected_disease:
            st.info("Select a disease from the list on the left.")
            return

        desc_row = desc_df[desc_df["Disease"] == selected_disease]
        prec_row = prec_df[prec_df["Disease"] == selected_disease]
        symptoms = get_disease_symptoms(dataset, selected_disease)

        desc_text = (desc_row["Description"].values[0]
                     if len(desc_row) else "No description available.")

        if len(prec_row):
            prec_cols = [c for c in prec_df.columns if c.startswith("Precaution")]
            precs = [str(prec_row[c].values[0]) for c in prec_cols
                     if pd.notna(prec_row[c].values[0]) and str(prec_row[c].values[0]).strip()]
        else:
            precs = ["Consult a healthcare professional."]

        # Header
        st.markdown(f"""
        <div style='background:#1E293B;border:1px solid rgba(56,189,248,0.3);
             border-radius:14px;padding:20px 24px;margin-bottom:18px;'>
            <div style='font-size:0.72rem;color:#64748B;text-transform:uppercase;
                        letter-spacing:0.1em;margin-bottom:6px;'>Selected Condition</div>
            <h2 style='color:#38BDF8;font-size:1.5rem;font-weight:800;margin:0;'>
                {selected_disease}
            </h2>
        </div>
        """, unsafe_allow_html=True)

        tab1, tab2, tab3 = st.tabs(["📋 Description", "🛡️ Precautions", "🩺 Symptoms"])

        with tab1:
            st.markdown(f"""
            <div class='mv-card'>
                <h3>About {selected_disease}</h3>
                <p style='color:#94A3B8;font-size:0.95rem;line-height:1.7;'>
                    {desc_text}
                </p>
            </div>
            """, unsafe_allow_html=True)

        with tab2:
            st.markdown("<div class='mv-card'><h3>Recommended Precautions</h3>",
                        unsafe_allow_html=True)
            prec_icons = ["🧼", "💊", "🥗", "😴", "🚰", "🏃", "🩺", "🧘"]
            for idx, pr in enumerate(precs):
                icon = prec_icons[idx % len(prec_icons)]
                st.markdown(f"""
                <div style='display:flex;align-items:flex-start;gap:12px;
                     background:rgba(56,189,248,0.05);border-radius:8px;
                     padding:10px 14px;margin-bottom:8px;'>
                    <span style='font-size:1.2rem;'>{icon}</span>
                    <span style='color:#E2E8F0;font-size:0.92rem;'>{pr.strip().capitalize()}</span>
                </div>
                """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with tab3:
            if symptoms:
                st.markdown(f"""
                <div class='mv-card'>
                    <h3>Associated Symptoms ({len(symptoms)} total)</h3>
                    <p style='color:#64748B;font-size:0.82rem;margin-bottom:14px;'>
                        Symptoms observed in patients with {selected_disease} in the dataset.
                    </p>
                """, unsafe_allow_html=True)
                # Display as pill tags
                tags = " ".join([
                    f"<span style='display:inline-block;background:rgba(56,189,248,0.1);"
                    f"color:#7DD3FC;border:1px solid rgba(56,189,248,0.2);border-radius:99px;"
                    f"padding:4px 14px;margin:3px;font-size:0.8rem;'>{s}</span>"
                    for s in symptoms
                ])
                st.markdown(tags, unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.info("No symptom data available for this disease.")

        # ── Stats strip ────────────────────────────────────────────────────
        n_records = len(dataset[dataset["Disease"] == selected_disease])
        n_syms    = len(symptoms)
        st.markdown(f"""
        <div style='display:flex;gap:18px;margin-top:14px;flex-wrap:wrap;'>
            <div style='background:#1E293B;border:1px solid #334155;border-radius:10px;
                 padding:12px 20px;flex:1;text-align:center;'>
                <div style='font-size:1.6rem;font-weight:800;color:#38BDF8;'>{n_records}</div>
                <div style='font-size:0.78rem;color:#64748B;'>Dataset Records</div>
            </div>
            <div style='background:#1E293B;border:1px solid #334155;border-radius:10px;
                 padding:12px 20px;flex:1;text-align:center;'>
                <div style='font-size:1.6rem;font-weight:800;color:#22C55E;'>{n_syms}</div>
                <div style='font-size:0.78rem;color:#64748B;'>Unique Symptoms</div>
            </div>
            <div style='background:#1E293B;border:1px solid #334155;border-radius:10px;
                 padding:12px 20px;flex:1;text-align:center;'>
                <div style='font-size:1.6rem;font-weight:800;color:#F59E0B;'>{len(precs)}</div>
                <div style='font-size:0.78rem;color:#64748B;'>Precautions</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
