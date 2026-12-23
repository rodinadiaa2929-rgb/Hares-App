import streamlit as st
import plotly.graph_objects as go
import os, base64

def get_img_b64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

def apply_hares_style():
    st.markdown("""<style>
    @import url('https://googleapis.com');
    @keyframes smoothFade { 0% { opacity: 0; transform: scale(0.95); } 20% { opacity: 1; transform: scale(1); } 80% { opacity: 1; } 100% { opacity: 0; } }
    .stApp { background-color: #040b1a !important; color: #ffffff !important; font-family: 'Cairo', sans-serif !important; }
    section[data-testid="stSidebar"], button[data-testid="collapsedControl"] { display: none !important; }
    p, label, span, li, div { color: #e2e8f0 !important; font-family: 'Cairo', sans-serif !important; }
    h1, h2, h3, h4 { color: #ffffff !important; font-family: 'Cairo', sans-serif !important; font-weight: 900 !important; }

    .splash-wrap { text-align: center; padding-top: 8vh; animation: smoothFade 2.1s ease-in-out forwards; }
    .shield-header { text-align: center; padding: 10px 0 8px 0; }
    .brand-logo { width: 115px; height: 115px; border-radius: 24px; object-fit: cover; box-shadow: 0 0 22px rgba(0, 210, 255, 0.5); margin-bottom: 8px; }
    .brand-title { font-size: 2.1rem; font-weight: 900; color: #ffffff !important; text-shadow: 0 0 15px rgba(0, 210, 255, 0.7); margin: 0; }
    .brand-sub { font-size: 1.3rem; font-weight: 700; color: #38bdf8 !important; margin: 2px 0 10px 0; }
    .mission-pill { display: inline-block; border: 1.5px solid #00d2ff; background: rgba(0, 210, 255, 0.12); padding: 8px 28px; border-radius: 30px; box-shadow: 0 0 15px rgba(0, 210, 255, 0.25); margin-bottom: 18px; font-size: 1.05rem; font-weight: 800; color: #ffffff !important; }

    div[data-baseweb="input"], div[data-baseweb="base-input"] {
        background-color: #09152b !important; border: 1.5px solid #00d2ff !important;
        border-radius: 25px !important; padding: 2px 12px !important;
    }
    input, textarea { background-color: #09152b !important; color: #ffffff !important; }
    /* إخفاء زر العين المقطوع والمربع الأبيض نهائياً */
    div[data-baseweb="input"] button, [data-testid="stTextInput"] button { display: none !important; }

    .stButton>button {
        background: linear-gradient(90deg, #0072ff 0%, #00d2ff 100%) !important;
        color: #ffffff !important; border-radius: 25px !important; font-weight: 800 !important;
        border: none !important; padding: 10px 24px !important; box-shadow: 0 0 18px rgba(0, 210, 255, 0.45) !important;
    }
    .stButton>button p { color: #ffffff !important; font-weight: 800 !important; }
    .cyber-card { background: #09152b !important; border: 1px solid #00d2ff; border-radius: 18px; padding: 18px; margin-bottom: 14px; }
    </style>""", unsafe_allow_html=True)

def render_brand_banner():
    b64 = get_img_b64("poster.png")
    img_tag = f'<img src="data:image/png;base64,{b64}" class="brand-logo">' if b64 else '<div style="font-size:4rem;">🛡️</div>'
    st.markdown(f"""
        <div class="shield-header">
            {img_tag}
            <div class="brand-title">Hares Shield</div>
            <div class="brand-sub">حارس شيلد</div>
            <div class="mission-pill">حمايتك الرقمية مسؤوليتنا</div>
        </div>
    """, unsafe_allow_html=True)

def draw_gauge(score):
    col = "#10b981" if score < 35 else ("#f59e0b" if score < 70 else "#ef4444")
    fig = go.Figure(go.Indicator(mode="gauge+number", value=score,
        title={'text': "مؤشر الخطورة (%)", 'font': {'size': 18, 'family': 'Cairo', 'color': '#fff'}},
        gauge={'axis': {'range': (0, 100)}, 'bar': {'color': col},
               'steps': ({'range': (0, 35), 'color': "rgba(16,185,129,0.2)"},
                         {'range': (35, 70), 'color': "rgba(245,158,11,0.2)"},
                         {'range': (70, 100), 'color': "rgba(239,68,68,0.2)"})}))
    fig.update_layout(height=230, margin=dict(l=15, r=15, t=40, b=15), template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

st.session_state.setdefault('splash', False)
st.session_state.setdefault('logged_in', False)
