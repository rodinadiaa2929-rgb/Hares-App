import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import os, base64

st.session_state.setdefault('splash', False)
st.session_state.setdefault('logged_in', False)
st.session_state.setdefault('dark_mode', True)
st.session_state.setdefault('lang', 'ar')

def get_img_b64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

def apply_hares_style():
    dark = st.session_state.dark_mode
    lang = st.session_state.lang
    direction = "rtl" if lang == "ar" else "ltr"
    align = "right" if lang == "ar" else "left"

    bg = "#040916" if dark else "#f0f4f8"
    grid = "rgba(0, 210, 255, 0.08)" if dark else "rgba(37, 99, 235, 0.08)"
    txt = "#ffffff" if dark else "#0f172a"
    sub = "#cbd5e1" if dark else "#334155"
    card = "rgba(11, 19, 43, 0.88)" if dark else "rgba(255, 255, 255, 0.95)"
    inp = "#0b132b" if dark else "#ffffff"
    brd = "#00d2ff" if dark else "#2563eb"

    st.markdown(f"""<style>
    @import url('https://googleapis.com');
    @keyframes moveGrid {{ 0% {{ background-position: 0 0; }} 100% {{ background-position: 50px 50px; }} }}
    @keyframes floatOrb {{ 0%, 100% {{ transform: translate(0, 0) scale(1); }} 50% {{ transform: translate(25px, -30px) scale(1.1); }} }}
    @keyframes fadeSplash {{ 0% {{ opacity: 0; transform: scale(0.95); }} 20% {{ opacity: 1; transform: scale(1); }} 85% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
    @keyframes loadBar {{ 0% {{ width: 0%; }} 100% {{ width: 100%; }} }}

    .cyber-bg {{ position: fixed; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; z-index: 0; overflow: hidden; }}
    .orb {{ position: absolute; border-radius: 50%; filter: blur(55px); opacity: 0.25; animation: floatOrb 9s infinite ease-in-out; }}
    .orb-1 {{ width: 280px; height: 280px; background: #00d2ff; top: 8%; left: 5%; }}
    .orb-2 {{ width: 320px; height: 320px; background: #3b82f6; bottom: 8%; right: 5%; animation-duration: 12s; }}
    .orb-3 {{ width: 200px; height: 200px; background: #10b981; top: 45%; left: 45%; animation-duration: 15s; }}

    .stApp {{
        background-color: {bg} !important;
        background-image: linear-gradient({grid} 1.5px, transparent 1.5px), linear-gradient(90deg, {grid} 1.5px, transparent 1.5px) !important;
        background-size: 50px 50px !important;
        animation: moveGrid 5s linear infinite !important;
        color: {txt} !important; font-family: 'Cairo', sans-serif !important;
        direction: {direction}; text-align: {align};
    }}
    section[data-testid="stSidebar"], button[data-testid="collapsedControl"] {{ display: none !important; }}
    p, label, span, li, div {{ color: {sub} !important; font-family: 'Cairo', sans-serif !important; }}
    h1, h2, h3, h4 {{ color: {txt} !important; font-family: 'Cairo', sans-serif !important; font-weight: 900 !important; }}

    .splash-box {{ text-align: center; padding-top: 10vh; animation: fadeSplash 2.2s ease-in-out forwards; }}
    .loader-track {{ width: 220px; height: 6px; background: #0f172a; border-radius: 10px; margin: 15px auto; overflow: hidden; border: 1px solid #00a8ff; }}
    .loader-fill {{ height: 100%; background: linear-gradient(90deg, #0066ff, #00d2ff); animation: loadBar 1.8s ease-out forwards; }}

    .shield-header {{ text-align: center; padding: 8px 0; }}
    .brand-logo {{ width: 105px; height: 105px; border-radius: 22px; object-fit: cover; box-shadow: 0 0 25px rgba(0, 168, 255, 0.6); margin-bottom: 8px; }}
    .brand-title {{ font-size: 2rem; font-weight: 900; color: {txt} !important; text-shadow: 0 0 15px rgba(0, 168, 255, 0.5); margin: 0; }}
    .mission-pill {{ display: inline-block; border: 1.5px solid {brd}; background: rgba(0, 168, 255, 0.12); padding: 6px 24px; border-radius: 25px; margin: 8px 0 16px 0; font-weight: 800; color: {txt} !important; }}

    div[data-baseweb="input"], div[data-baseweb="base-input"], div[data-baseweb="select"] > div {{
        background-color: {inp} !important; border: 1.5px solid {brd} !important; border-radius: 14px !important; padding: 3px 12px !important; color: {txt} !important;
    }}
    input, textarea {{ background-color: {inp} !important; color: {txt} !important; }}
    div[data-baseweb="input"] button, [data-testid="stTextInput"] button {{ display: none !important; }}

    .stButton>button {{
        background: linear-gradient(90deg, #0066ff 0%, #00d2ff 100%) !important;
        color: #ffffff !important; border-radius: 14px !important; font-weight: 800 !important;
        border: none !important; padding: 10px 20px !important; box-shadow: 0 4px 18px rgba(0, 168, 255, 0.4) !important;
    }}
    .stButton>button p {{ color: #ffffff !important; font-weight: 800 !important; }}

    .cyber-card {{ background: {card} !important; backdrop-filter: blur(10px); border: 1px solid {brd}; border-radius: 16px; padding: 18px; margin-bottom: 14px; }}
    .blue-grad-card {{ background: linear-gradient(135deg, #0f2547 0%, #1d4ed8 100%) !important; border: 1px solid #38bdf8; border-radius: 16px; padding: 18px; margin-bottom: 14px; }}
    .blue-grad-card p, .blue-grad-card h1, .blue-grad-card small {{ color: #ffffff !important; }}
    .threat-alert-box {{ background: {card}; border: 2px solid #ef4444; border-radius: 16px; padding: 18px; margin-bottom: 14px; }}
    .safe-alert-box {{ background: {card}; border: 2px solid #10b981; border-radius: 16px; padding: 18px; margin-bottom: 14px; }}
    </style>""", unsafe_allow_html=True)
    st.markdown('<div class="cyber-bg"><div class="orb orb-1"></div><div class="orb orb-2"></div><div class="orb orb-3"></div></div>', unsafe_allow_html=True)
    return "plotly_dark" if dark else "plotly_white"

def render_brand_banner(slogan):
    b64 = get_img_b64("poster.png")
    img_tag = f'<img src="data:image/png;base64,{b64}" class="brand-logo">' if b64 else '<div style="font-size:4rem;">🛡️</div>'
    st.markdown(f'<div class="shield-header">{img_tag}<div class="brand-title">حارس شيلد | Hares Shield</div><div class="mission-pill">{slogan}</div></div>', unsafe_allow_html=True)

def draw_ring_gauge(score, label, tpl):
    col = "#ef4444" if score >= 60 else ("#f59e0b" if score >= 35 else "#10b981")
    txt_c = "#ffffff" if st.session_state.dark_mode else "#0f172a"
    fig = go.Figure(go.Pie(values=[score, 100 - score], hole=0.78, marker_colors=[col, "#334155"], textinfo="none", sort=False))
    fig.add_annotation(text=f"<b>{score}%</b><br><span style='font-size:11px;'>{label}</span>", x=0.5, y=0.5, showarrow=False, font=dict(size=22, color=txt_c, family="Cairo"))
    fig.update_layout(height=210, margin=dict(l=10, r=10, t=10, b=10), showlegend=False, paper_bgcolor="rgba(0,0,0,0)", template=tpl)
    st.plotly_chart(fig, use_container_width=True)

def draw_threat_map(tpl, title):
    df_map = pd.DataFrame({
        "Country": ("Egypt", "Saudi Arabia", "UAE", "USA", "Germany", "Brazil", "India"),
        "Threats": (95, 75, 65, 90, 60, 50, 80),
        "Lat": (26.8, 23.8, 23.4, 37.0, 51.1, -14.2, 20.5),
        "Lon": (30.8, 45.0, 53.8, -95.7, 10.4, -51.9, 78.9)
    })
    fig = px.scatter_geo(df_map, lat="Lat", lon="Lon", size="Threats", hover_name="Country", color="Threats",
                         color_continuous_scale=("#00d2ff", "#f59e0b", "#ef4444"), template=tpl, title=title)
    fig.update_layout(height=290, margin=dict(l=0, r=0, t=35, b=0), paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
