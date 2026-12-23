import streamlit as st
import plotly.graph_objects as go

def setup_ui(lang="ar"):
    dark = st.session_state.get("dark_mode", True)
    bg = "#060b16" if dark else "#f4f7fb"
    txt = "#f8fafc" if dark else "#0f172a"
    card = "#111827" if dark else "#ffffff"
    inp = "#1e293b" if dark else "#ffffff"
    brd = "#00d4ff" if dark else "#2563eb"
    grad = "linear-gradient(135deg, #091e3a 0%, #0284c7 100%)" if dark else "linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%)"

    st.markdown(f"""<style>
    @import url('https://googleapis.com');
    .stApp {{ background-color: {bg} !important; color: {txt} !important; font-family: 'Cairo', sans-serif !important; direction: {'rtl' if lang=='ar' else 'ltr'}; text-align: {'right' if lang=='ar' else 'left'}; }}
    section[data-testid="stSidebar"], button[data-testid="collapsedControl"] {{ display: none !important; }}
    p, label, span, li {{ color: {txt} !important; font-family: 'Cairo', sans-serif !important; }}
    h1, h2, h3, h4 {{ color: {txt} !important; font-family: 'Cairo', sans-serif !important; font-weight: 800 !important; }}
    .hero-box {{ background: {grad} !important; padding: 28px; border-radius: 20px; text-align: center; margin-bottom: 22px; box-shadow: 0 10px 25px rgba(0,0,0,0.2); }}
    .hero-box h1, .hero-box h2, .hero-box h3, .hero-box p {{ color: #ffffff !important; text-align: center !important; }}
    .pro-card {{ background-color: {card} !important; border: 1px solid {brd}; border-top: 4px solid {brd}; padding: 18px; border-radius: 16px; margin-bottom: 14px; }}
    div[data-baseweb="input"], div[data-baseweb="base-input"] {{ background-color: {inp} !important; border-radius: 10px !important; }}
    input, textarea {{ background-color: {inp} !important; color: {txt} !important; }}
    .stButton>button {{ background: linear-gradient(90deg, #00d4ff 0%, #3b82f6 100%) !important; color: #ffffff !important; border-radius: 12px !important; font-weight: 700 !important; border: none !important; padding: 10px 20px !important; }}
    .stButton>button p {{ color: #ffffff !important; font-weight: 700 !important; }}
    .admin-dark {{ background-color: #050811 !important; border: 2px solid #00d4ff; border-radius: 18px; padding: 20px; margin-bottom: 16px; }}
    .admin-dark h3, .admin-dark p {{ color: #ffffff !important; }}
    </style>""", unsafe_allow_html=True)
    return "plotly_dark" if dark else "plotly_white"

def draw_gauge(score, tpl, lang="ar"):
    col = "#10b981" if score < 35 else ("#f59e0b" if score < 70 else "#ef4444")
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=score,
        title={'text': "🛡️ مؤشر الخطورة (%)" if lang=='ar' else "Risk Score (%)", 'font': {'size': 18, 'family': 'Cairo'}},
        gauge={'axis': {'range': (0, 100)}, 'bar': {'color': col},
               'steps': ({'range': (0, 35), 'color': "rgba(16,185,129,0.2)"},
                         {'range': (35, 70), 'color': "rgba(245,158,11,0.2)"},
                         {'range': (70, 100), 'color': "rgba(239,68,68,0.2)"})}
    ))
    fig.update_layout(height=240, margin=dict(l=15, r=15, t=40, b=15), template=tpl, paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
