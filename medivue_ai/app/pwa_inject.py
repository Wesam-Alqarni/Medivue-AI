"""
Medivue AI — PWA Injector
Injects manifest + service worker registration into every Streamlit page.
Call inject_pwa() at the top of streamlit_app.py.
"""
import streamlit as st
import base64
import os

STATIC = os.path.join(os.path.dirname(__file__), "static")


def _img_b64(filename: str, mime: str) -> str:
    path = os.path.join(STATIC, filename)
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f"data:{mime};base64,{data}"


def inject_pwa():
    """Inject PWA head tags + install banner into the Streamlit page."""

    # Read SW and manifest as inline data URIs so they work on any host
    sw_path  = os.path.join(STATIC, "sw.js")
    with open(sw_path) as f:
        sw_code = f.read()

    icon192 = _img_b64("icon-192.png", "image/png")
    icon512 = _img_b64("icon-512.png", "image/png")

    # Manifest as data URI
    import json
    manifest = {
        "name": "Medivue AI",
        "short_name": "Medivue AI",
        "description": "Intelligent Health Insight System",
        "start_url": "/",
        "display": "standalone",
        "orientation": "portrait",
        "background_color": "#0F172A",
        "theme_color": "#38BDF8",
        "icons": [
            {"src": icon192, "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": icon512, "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ]
    }
    manifest_json = json.dumps(manifest)
    manifest_b64  = base64.b64encode(manifest_json.encode()).decode()
    manifest_uri  = f"data:application/json;base64,{manifest_b64}"

    st.markdown(f"""
    <link rel="manifest" href="{manifest_uri}">
    <meta name="theme-color" content="#38BDF8">
    <meta name="mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="apple-mobile-web-app-title" content="Medivue AI">
    <link rel="apple-touch-icon" href="{icon192}">
    <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1">

    <script>
    // Register Service Worker
    if ('serviceWorker' in navigator) {{
        const swBlob = new Blob([`{sw_code.replace("`", "\\`")}`],
                                 {{type: 'application/javascript'}});
        const swUrl  = URL.createObjectURL(swBlob);
        navigator.serviceWorker.register(swUrl).then(() => {{
            console.log('[Medivue AI] Service Worker registered');
        }});
    }}

    // PWA Install Banner
    let deferredPrompt;
    window.addEventListener('beforeinstallprompt', (e) => {{
        e.preventDefault();
        deferredPrompt = e;
        document.getElementById('pwa-banner').style.display = 'flex';
    }});
    function installApp() {{
        if (deferredPrompt) {{
            deferredPrompt.prompt();
            deferredPrompt.userChoice.then(() => {{
                document.getElementById('pwa-banner').style.display = 'none';
                deferredPrompt = null;
            }});
        }}
    }}
    </script>

    <!-- Install Banner -->
    <div id="pwa-banner" style="
        display:none; position:fixed; bottom:20px; left:50%; transform:translateX(-50%);
        background:#1E293B; border:1px solid #38BDF8; border-radius:14px;
        padding:12px 20px; z-index:9999; align-items:center; gap:14px;
        box-shadow:0 8px 32px rgba(0,0,0,0.5); max-width:340px; width:90%;
    ">
        <span style="font-size:1.5rem;">🩺</span>
        <div style="flex:1;">
            <div style="color:#F1F5F9;font-weight:700;font-size:0.9rem;">تثبيت Medivue AI</div>
            <div style="color:#94A3B8;font-size:0.78rem;">أضفه لشاشتك الرئيسية</div>
        </div>
        <button onclick="installApp()" style="
            background:linear-gradient(135deg,#38BDF8,#6366F1);
            color:#fff;border:none;border-radius:8px;
            padding:8px 16px;font-weight:700;cursor:pointer;font-size:0.85rem;
        ">تثبيت</button>
        <button onclick="document.getElementById('pwa-banner').style.display='none'" style="
            background:transparent;color:#94A3B8;border:none;cursor:pointer;font-size:1.1rem;
        ">✕</button>
    </div>
    """, unsafe_allow_html=True)
