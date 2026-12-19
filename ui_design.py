import streamlit as st
import plotly.graph_objects as go

def apply_theme():
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = False

    if st.session_state.dark_mode:
        bg, grid_color, txt = "#070b14", "rgba(0, 212, 255, 0.12)", "#f8fafc"
        input_bg, card, alert_bg, brd = "#1e293b", "#111827", "#1e293b", "#00d4ff"
        grad = "linear-gradient(135deg, #000428 0%, #004e92 100%)"
        tpl = "plotly_dark"
    else:
        bg, grid_color, txt = "#f0f4f8", "rgba(47, 128, 237, 0.10)", "#0f172a"
        input_bg, card, alert_bg, brd = "#ffffff", "#ffffff", "#dbeafe", "#2f80ed"
        grad = "linear-gradient(135deg, #091e3a 0%, #2f80ed 100%)"
        tpl = "plotly_white"

    st.markdown(f"""
        <style>
        @import url('https://googleapis.com');
        @keyframes moveGrid {{ 0% {{ background-position: 0 0; }} 100% {{ background-position: 50px 50px; }} }}
        @keyframes floatObj {{ 0%, 100% {{ transform: translateY(0px) rotate(0deg); }} 50% {{ transform: translateY(-20px) rotate(180deg); }} }}

        .floating-shapes {{ position: fixed; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; z-index: 0; }}
        .shape {{ position: absolute; border: 2px solid {brd}; opacity: 0.2; animation: floatObj 8s infinite ease-in-out; }}
        .s1 {{ width: 70px; height: 70px; border-radius: 50%; top: 15%; left: 10%; }}
        .s2 {{ width: 50px; height: 50px; border-radius: 12px; top: 65%; left: 20%; }}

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

        /* إخفاء الشريط الجانبي تماماً لمنع تداخل الكلام على الموبايل */
        section[data-testid="stSidebar"], button[data-testid="collapsedControl"] {{ display: none !important; }}

        div[data-testid="stAlert"] {{ background-color: {alert_bg} !important; border: 1px solid {brd} !important; }}
        div[data-testid="stAlert"] * {{ color: {txt} !important; }}

        div[data-baseweb="input"], div[data-baseweb="base-input"] {{ background-color: {input_bg} !important; border-radius: 10px !important; }}
        input, textarea {{ background-color: {input_bg} !important; color: {txt} !important; border: 2px solid {brd} !important; border-radius: 10px !important; }}
        div[data-baseweb="input"] button, button[aria-label*="password"] {{ background: transparent !important; border: none !important; }}
        div[data-baseweb="input"] svg, button[aria-label*="password"] svg {{ fill: {txt} !important; color: {txt} !important; }}

        p, h1, h2, h3, h4, label, span {{ color: {txt} !important; direction: rtl; text-align: right; word-wrap: break-word !important; }}
        .main-header {{ background: {grad} !important; padding: 20px; border-radius: 15px; text-align: center; margin-bottom: 15px; }}
        .main-header h1, .main-header h2, .main-header p {{ color: #ffffff !important; text-align: center !important; }}
        .feature-card {{ background-color: {card} !important; border-right: 5px solid {brd}; padding: 15px; border-radius: 12px; margin-bottom: 12px; }}
        .stButton>button {{ background: linear-gradient(90deg, #11998e 0%, #38ef7d 100%) !important; color: #091e3a !important; border-radius: 10px !important; font-weight: bold !important; border: none !important; }}

        @media (max-width: 768px) {{
            .main-header h1 {{ font-size: 1.35rem !important; }}
            .main-header h2 {{ font-size: 1.15rem !important; }}
            .main-header p {{ font-size: 0.85rem !important; }}
            .block-container {{ padding: 1rem 0.7rem !important; }}
            button[data-baseweb="tab"] {{ font-size: 0.8rem !important; padding: 6px 8px !important; }}
        }}
        </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="floating-shapes"><div class="shape s1"></div><div class="shape s2"></div></div>', unsafe_allow_html=True)
    return tpl

def draw_gauge(score, tpl):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=score,
        title={'text': "نسبة الخطورة (%)", 'font': {'size': 16, 'family': 'Cairo'}},
        gauge={'axis': {'range': (0, 100)}, 'bar': {'color': "#00d4ff"},
               'steps': [{'range': (0, 40), 'color': "#2ecc71"}, {'range': (40, 75), 'color': "#f1c40f"}, {'range': (75, 100), 'color': "#e74c3c"}]}
    ))
    fig.update_layout(height=230, margin=dict(l=10, r=10, t=35, b=10), template=tpl)
    st.plotly_chart(fig, use_container_width=True)
