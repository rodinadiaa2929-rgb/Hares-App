import streamlit as st
import plotly.graph_objects as go

def apply_hares_style():
    st.markdown("""<style>
    @import url('https://googleapis.com');
    .stApp { background-color: #040b1a !important; color: #ffffff !important; font-family: 'Cairo', sans-serif !important; }
    section[data-testid="stSidebar"], button[data-testid="collapsedControl"] { display: none !important; }
    p, label, span, li, div { color: #e2e8f0 !important; font-family: 'Cairo', sans-serif !important; }
    h1, h2, h3, h4 { color: #ffffff !important; font-family: 'Cairo', sans-serif !important; font-weight: 900 !important; }

    /* شعار الدرع والقفل المتوهج */
    .shield-header { text-align: center; padding: 15px 0 10px 0; }
    .shield-glow { font-size: 4.2rem; filter: drop-shadow(0 0 18px #00d2ff); display: inline-block; }
    .brand-title { font-size: 2.2rem; font-weight: 900; color: #ffffff !important; text-shadow: 0 0 15px rgba(0, 210, 255, 0.7); margin: 0; }
    .brand-sub { font-size: 1.3rem; font-weight: 700; color: #38bdf8 !important; margin: 2px 0 10px 0; }
    .mission-pill { display: inline-block; border: 1.5px solid #00d2ff; background: rgba(0, 210, 255, 0.1); padding: 6px 24px; border-radius: 30px; box-shadow: 0 0 15px rgba(0, 210, 255, 0.25); margin-bottom: 18px; }

    /* الحقول الدائرية بإطار نيون سماوي مثل الصورة */
    div[data-baseweb="input"], div[data-baseweb="base-input"] {
        background-color: #09152b !important;
        border: 1.5px solid #00d2ff !important;
        border-radius: 25px !important;
        padding: 2px 10px !important;
        box-shadow: 0 0 10px rgba(0, 210, 255, 0.15) !important;
    }
    input, textarea { background-color: #09152b !important; color: #ffffff !important; }
    div[data-baseweb="input"] button { background: transparent !important; border: none !important; }
    div[data-baseweb="input"] svg { fill: #38bdf8 !important; color: #38bdf8 !important; }

    /* الأزرار النيون المتوهجة */
    .stButton>button {
        background: linear-gradient(90deg, #0072ff 0%, #00d2ff 100%) !important;
        color: #ffffff !important;
        border-radius: 25px !important;
        font-weight: 800 !important;
        border: none !important;
        padding: 10px 24px !important;
        box-shadow: 0 0 18px rgba(0, 210, 255, 0.5) !important;
        transition: 0.3s ease !important;
    }
    .stButton>button:hover { transform: scale(1.02) !important; box-shadow: 0 0 25px rgba(0, 210, 255, 0.8) !important; }
    .stButton>button p { color: #ffffff !important; font-weight: 800 !important; }

    /* بطاقات الأدوات الرئيسية */
    .cyber-card {
        background: #09152b !important;
        border: 1px solid #00d2ff;
        border-radius: 18px;
        padding: 18px;
        margin-bottom: 14px;
        box-shadow: 0 0 15px rgba(0, 210, 255, 0.12);
    }
    </style>""", unsafe_allow_html=True)

def render_brand_banner():
    st.markdown("""
        <div class="shield-header">
            <div class="shield-glow">🛡️</div>
            <div class="brand-title">Hares Shield</div>
            <div class="brand-sub">حارس شيلد</div>
            <div class="mission-pill">
                <span style="color:#fff; font-weight:700;">حمايتك الرقمية مسؤوليتنا</span><br>
                <span style="color:#7dd3fc; font-size:0.85rem;">Your Digital Safety, Our Mission</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

def draw_gauge(score):
    col = "#10b981" if score < 35 else ("#f59e0b" if score < 70 else "#ef4444")
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=score,
        title={'text': "مؤشر الخطورة (%)", 'font': {'size': 18, 'family': 'Cairo', 'color': '#fff'}},
        gauge={'axis': {'range': (0, 100)}, 'bar': {'color': col},
               'steps': ({'range': (0, 35), 'color': "rgba(16,185,129,0.2)"},
                         {'range': (35, 70), 'color': "rgba(245,158,11,0.2)"},
                         {'range': (70, 100), 'color': "rgba(239,68,68,0.2)"})}
    ))
    fig.update_layout(height=230, margin=dict(l=15, r=15, t=40, b=15), template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
