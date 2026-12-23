import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import os, base64

st.session_state.setdefault('splash', False)
st.session_state.setdefault('logged_in', False)

def get_img_b64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

def apply_hares_style():
    st.markdown("""<style>
    @import url('https://googleapis.com');
    @keyframes fadeSplash { 0% { opacity: 0; transform: scale(0.95); } 20% { opacity: 1; transform: scale(1); } 85% { opacity: 1; } 100% { opacity: 0; } }
    @keyframes loadBar { 0% { width: 0%; } 100% { width: 100%; } }
    .stApp { background-color: #050a18 !important; color: #ffffff !important; font-family: 'Cairo', sans-serif !important; direction: rtl; text-align: right; }
    section[data-testid="stSidebar"], button[data-testid="collapsedControl"] { display: none !important; }
    p, label, span, li, div { color: #e2e8f0 !important; font-family: 'Cairo', sans-serif !important; }
    h1, h2, h3, h4 { color: #ffffff !important; font-family: 'Cairo', sans-serif !important; font-weight: 900 !important; }

    .splash-box { text-align: center; padding-top: 10vh; animation: fadeSplash 2.2s ease-in-out forwards; }
    .loader-track { width: 220px; height: 6px; background: #0f172a; border-radius: 10px; margin: 15px auto; overflow: hidden; border: 1px solid #00a8ff; }
    .loader-fill { height: 100%; background: linear-gradient(90deg, #0066ff, #00d2ff); animation: loadBar 1.8s ease-out forwards; }

    .shield-header { text-align: center; padding: 8px 0; }
    .brand-logo { width: 105px; height: 105px; border-radius: 22px; object-fit: cover; box-shadow: 0 0 25px rgba(0, 168, 255, 0.6); margin-bottom: 8px; }
    .brand-title { font-size: 2rem; font-weight: 900; color: #ffffff !important; text-shadow: 0 0 15px rgba(0, 168, 255, 0.8); margin: 0; }
    .mission-pill { display: inline-block; border: 1px solid #00a8ff; background: rgba(0, 168, 255, 0.12); padding: 6px 24px; border-radius: 25px; margin: 8px 0 16px 0; font-weight: 700; color: #38bdf8 !important; }

    div[data-baseweb="input"], div[data-baseweb="base-input"], div[data-baseweb="select"] > div {
        background-color: #0b132b !important; border: 1.5px solid #1e3a8a !important; border-radius: 14px !important; padding: 3px 12px !important; color: #ffffff !important;
    }
    input, textarea { background-color: #0b132b !important; color: #ffffff !important; }
    div[data-baseweb="input"] button, [data-testid="stTextInput"] button { display: none !important; }

    .stButton>button {
        background: linear-gradient(90deg, #0066ff 0%, #00d2ff 100%) !important;
        color: #ffffff !important; border-radius: 14px !important; font-weight: 800 !important;
        border: none !important; padding: 11px 22px !important; box-shadow: 0 4px 18px rgba(0, 168, 255, 0.4) !important;
    }
    .stButton>button p { color: #ffffff !important; font-weight: 800 !important; }

    /* بطاقات التحليل المتقدمة المطابقة للصور */
    .cyber-card { background: #0b132b !important; border: 1px solid #1e3a8a; border-radius: 16px; padding: 18px; margin-bottom: 14px; }
    .blue-grad-card { background: linear-gradient(135deg, #0f2547 0%, #1d4ed8 100%) !important; border: 1px solid #38bdf8; border-radius: 16px; padding: 18px; margin-bottom: 14px; }
    .threat-alert-box { background: #0b132b; border: 1.5px solid #ef4444; border-radius: 16px; padding: 20px; margin-bottom: 16px; box-shadow: 0 0 20px rgba(239, 68, 68, 0.25); }
    .safe-alert-box { background: #0b132b; border: 1.5px solid #10b981; border-radius: 16px; padding: 20px; margin-bottom: 16px; box-shadow: 0 0 20px rgba(16, 185, 129, 0.25); }
    .target-bar { background: #050a18; border-right: 4px solid #38bdf8; padding: 8px 14px; border-radius: 8px; font-family: monospace; margin-top: 10px; direction: ltr; text-align: left; }
    </style>""", unsafe_allow_html=True)

def render_brand_banner():
    b64 = get_img_b64("poster.png")
    img_tag = f'<img src="data:image/png;base64,{b64}" class="brand-logo">' if b64 else '<div style="font-size:4rem;">🛡️</div>'
    st.markdown(f'<div class="shield-header">{img_tag}<div class="brand-title">Hares Shield | حارس شيلد</div><div class="mission-pill">حمايتك الرقمية مسؤوليتنا — Smart Cyber Intelligence</div></div>', unsafe_allow_html=True)

def draw_ring_gauge(score, label="THREAT PROBABILITY"):
    col = "#ef4444" if score >= 60 else ("#f59e0b" if score >= 35 else "#10b981")
    fig = go.Figure(go.Pie(values=[score, 100 - score], hole=0.78, marker_colors=[col, "#1e293b"], textinfo="none", sort=False))
    fig.add_annotation(text=f"<b>{score}%</b><br><span style='font-size:11px;color:#94a3b8;'>{label}</span>", x=0.5, y=0.5, showarrow=False, font=dict(size=24, color="#ffffff", family="Cairo"))
    fig.update_layout(height=210, margin=dict(l=10, r=10, t=10, b=10), showlegend=False, paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

def draw_threat_map():
    df_map = pd.DataFrame({
        "Country": ["Egypt", "United States", "Germany", "Brazil", "India", "Saudi Arabia"],
        "Threats": [85, 70, 60, 55, 45, 40],
        "Lat": [26.8, 37.0, 51.1, -14.2, 20.5, 23.8],
        "Lon": [30.8, -95.7, 10.4, -51.9, 78.9, 45.0]
    })
    fig = px.scatter_geo(df_map, lat="Lat", lon="Lon", size="Threats", hover_name="Country", color="Threats",
                         color_continuous_scale=["#00d2ff", "#f59e0b", "#ef4444"], template="plotly_dark", title="🌍 Live Global & Regional Threat Map")
    fig.update_geos(bgcolor="#050a18", landcolor="#0f172a", oceancolor="#050a18", showocean=True, showcountries=True, countrycolor="#1e3a8a")
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=35, b=0), paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
