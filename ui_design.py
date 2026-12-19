import streamlit as st
import plotly.graph_objects as go

def apply_theme():
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = False

    col_space, col_btn = st.columns((4, 1))
    with col_btn:
        btn_label = "☀️ الوضع النهاري (أبيض)" if st.session_state.dark_mode else "🌙 الوضع الليلي (أسود)"
        if st.button(btn_label, key="main_theme_toggle", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

    if st.session_state.dark_mode:
        bg = "#070b14"
        grid_color = "rgba(0, 212, 255, 0.12)"
        sidebar_bg = "#0d1321"
        txt = "#f8fafc"
        input_bg = "#1e293b"
        card = "#111827"
        alert_bg = "#1e293b"
        brd = "#00d4ff"
        grad = "linear-gradient(135deg, #000428 0%, #004e92 100%)"
        tpl = "plotly_dark"
    else:
        bg = "#f0f4f8"
        grid_color = "rgba(47, 128, 237, 0.10)"
        sidebar_bg = "#e2e8f0"
        txt = "#0f172a"
        input_bg = "#ffffff"
        card = "#ffffff"
        alert_bg = "#dbeafe"
        brd = "#2f80ed"
        grad = "linear-gradient(135deg, #091e3a 0%, #2f80ed 100%)"
        tpl = "plotly_white"

    st.markdown(f"""
        <style>
        @import url('https://googleapis.com');
        @keyframes moveGrid {{ 0% {{ background-position: 0 0; }} 100% {{ background-position: 50px 50px; }} }}
        @keyframes floatObj {{ 0%, 100% {{ transform: translateY(0px) rotate(0deg); }} 50% {{ transform: translateY(-25px) rotate(180deg); }} }}
        @keyframes floatHeader {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-5px); }} }}
        .floating-shapes {{ position: fixed; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; z-index: 0; }}
        .shape {{ position: absolute; border: 2px solid {brd}; opacity: 0.25; animation: floatObj 8s infinite ease-in-out; }}
        .s1 {{ width: 90px; height: 90px; border-radius: 50%; top: 15%; left: 10%; }}
        .s2 {{ width: 70px; height: 70px; border-radius: 15px; top: 65%; left: 20%; animation-duration: 10s; }}
        .s3 {{ width: 110px; height: 110px; border-radius: 50%; top: 45%; right: 25%; animation-duration: 12s; }}
        .stApp {{
            background-color: {bg} !important;
            background-image: linear-gradient({grid_color} 1.5px, transparent 1.5px), linear-gradient(90deg, {grid_color} 1.5px, transparent 1.5px) !important;
            background-size: 50px 50px !important;
            animation: moveGrid 5s linear infinite !important;
            color: {txt} !important;
            font-family: 'Cairo', sans-serif !important;
            direction: rtl;
            text-align: right;
        }}
        section[data-testid="stSidebar"] {{ background-color: {sidebar_bg} !important; }}
        section[data-testid="stSidebar"] * {{ color: {txt} !important; }}
        div[data-testid="stAlert"] {{ background-color: {alert_bg} !important; border: 1px solid {brd} !important; }}
        div[data-testid="stAlert"] * {{ color: {txt} !important; }}
        input, textarea {{ background-color: {input_bg} !important; color: {txt} !important; border: 2px solid {brd} !important; border-radius: 10px !important; }}
                div[data-baseweb="input"], div[data-baseweb="base-input"] {{ background-color: {input_bg} !important; border-radius: 10px !important; }}
        div[data-baseweb="input"] button, button[aria-label*="password"], button[title*="password"] {{ background: transparent !important; border: none !important; box-shadow: none !important; }}
        div[data-baseweb="input"] svg, button[aria-label*="password"] svg {{ fill: {txt} !important; color: {txt} !important; }}

        p, h1, h2, h3, h4, label, span {{ color: {txt} !important; direction: rtl; text-align: right; }}
        .main-header {{ background: {grad} !important; padding: 28px; border-radius: 18px; text-align: center; margin-bottom: 25px; animation: floatHeader 4s ease-in-out infinite !important; }}
        .main-header h1, .main-header h2, .main-header p, .main-header span {{ color: #ffffff !important; text-align: center !important; }}
        .feature-card {{ background-color: {card} !important; border-right: 5px solid {brd}; padding: 18px; border-radius: 12px; margin-bottom: 15px; transition: transform 0.3s ease; }}
        .feature-card:hover {{ transform: translateY(-6px) scale(1.01); }}
        .stButton>button {{ background: linear-gradient(90deg, #11998e 0%, #38ef7d 100%) !important; color: #091e3a !important; border-radius: 10px !important; font-weight: bold !important; border: none !important; }}
        </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="floating-shapes"><div class="shape s1"></div><div class="shape s2"></div><div class="shape s3"></div></div>', unsafe_allow_html=True)
    return tpl

def draw_gauge(score, tpl):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={'text': "نسبة الخطورة (%)", 'font': {'size': 18, 'family': 'Cairo'}},
        gauge={
            'axis': {'range': (0, 100)},
            'bar': {'color': "#00d4ff"},
            'steps': [
                {'range': (0, 40), 'color': "#2ecc71"},
                {'range': (40, 75), 'color': "#f1c40f"},
                {'range': (75, 100), 'color': "#e74c3c"}
            ]
        }
    ))
    fig.update_layout(height=250, margin=dict(l=10, r=10, t=40, b=10), template=tpl)
    st.plotly_chart(fig, use_container_width=True)
