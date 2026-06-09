"""
Medivue AI — Login Page
Simple demo login (username + password stored in session state).
"""

import streamlit as st


# Demo credentials (in production: connect to a database / Auth provider)
DEMO_USERS = {
    "demo":  "medivue2024",
    "admin": "admin123",
    "guest": "guest",
}


def render_login():
    # Centre the card
    col1, col2, col3 = st.columns([1, 1.4, 1])
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)

        # Logo / header
        st.markdown("""
        <div style='text-align:center; margin-bottom:28px;'>
            <div style='font-size:3.2rem; margin-bottom:6px;'>🩺</div>
            <h1 style='font-size:2rem; font-weight:800; color:#38BDF8;
                       letter-spacing:0.04em; margin:0;'>Medivue AI</h1>
            <p style='color:#94A3B8; font-size:0.92rem; margin-top:6px;'>
                Intelligent Health Insight System
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Disclaimer
        st.markdown("""
        <div class='disclaimer'>
            ⚠️ <b>Educational Tool Only</b> — This system is not a substitute for
            professional medical advice, diagnosis, or treatment.
        </div>
        """, unsafe_allow_html=True)

        # Form card
        with st.container():
            st.markdown("<div class='mv-card'>", unsafe_allow_html=True)
            st.markdown("#### Sign In to Continue")

            username = st.text_input("Username", placeholder="e.g. demo", key="login_user")
            password = st.text_input("Password", type="password", placeholder="••••••••",
                                     key="login_pass")

            col_a, col_b = st.columns([1, 1])
            with col_a:
                login_btn = st.button("🔐  Sign In", use_container_width=True)
            with col_b:
                guest_btn = st.button("👤  Guest Access", use_container_width=True)

            st.markdown("</div>", unsafe_allow_html=True)

        # Hint
        st.markdown("""
        <div style='text-align:center; font-size:0.78rem; color:#475569; margin-top:8px;'>
            Demo → username: <code style='color:#38BDF8;'>demo</code>
            &nbsp; password: <code style='color:#38BDF8;'>medivue2024</code>
        </div>
        """, unsafe_allow_html=True)

        # Handle login
        if login_btn:
            if username in DEMO_USERS and DEMO_USERS[username] == password:
                st.session_state.authenticated = True
                st.session_state.username = username
                st.success(f"Welcome back, {username}! Redirecting…")
                st.rerun()
            else:
                st.error("Invalid username or password.")

        if guest_btn:
            st.session_state.authenticated = True
            st.session_state.username = "Guest"
            st.rerun()
