import streamlit as st
import plotly.graph_objects as go

def apply_theme(lang="ar"):
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = True

    direction = "rtl" if lang == "ar" else "ltr"
    align = "right" if lang == "ar" else "left"

    if st.session_state.dark_mode:
        bg, grid = "#060913", "rgba(0, 242, 254, 0.08)"
        txt, input_bg = "#f8fafc", "#131b2e"
        card_bg, alert_bg = "rgba(19, 27, 46, 0.92)", "#17223b"
        brd = "#00f2fe"
        grad = "linear-gradient(135deg, #091e3a 0%, #005bea 50%, #00c6fb 100%)"
        tpl = "plotly_dark"
    else:
        bg, grid = "#f1f5f9", "rgba(37, 99, 235, 0.08)"
        txt, input_bg = "#0f172a", "#ffffff"
        card_bg, alert_bg = "#ffffff", "#dbeafe"
        brd = "#2563eb"
        grad = "linear-gradient(135deg, #1e3a8a 0%, #2563eb 50%, #0284c7 100%)"
        tpl = "plotly_white"

    st.markdown(f"""
        <style>
        @import url('https://googleapis.com');
        @keyframes moveGrid {{ 0% {{ background-position: 0 0; }} 100% {{ background-position: 60px 60px; }} }}
        @keyframes pulseShield {{ 0%, 100% {{ transform: scale(1); }} 50% {{ transform: scale(1.15); }} }}
        @keyframes spinRadar {{ 0% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(360deg); }} }}
        @keyframes floatOrb {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-25px); }} }}
        @keyframes slideUp {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: translateY(0); }} }}

        .cyber-orbs {{ position: fixed; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; z-index: 0; }}
        .orb {{ position: absolute; border-radius: 50%; filter: blur(45px); opacity: 0.2; animation: floatOrb 8s infinite ease-in-out; }}
        .o1 {{ width: 240px; height: 240px; background: {brd}; top: 10%; left: 5%; }}
        .o2 {{ width: 280px; height: 280px; background: #10b981; bottom: 10%; right: 5%; animation-duration: 11s; }}

        .stApp {{
            background-color: {bg} !important;
            background-image: linear-gradient({grid} 1.5px, transparent 1.5px), linear-gradient(90deg, {grid} 1.5px, transparent 1.5px) !important;
            background-size: 60px 60px !important;
            animation: moveGrid 6s linear infinite !important;
            color: {txt} !important;
            font-family: 'Cairo', sans-serif !important;
            direction: {direction};
            text-align: {align};
        }}

        section[data-testid="stSidebar"], button[data-testid="collapsedControl"] {{ display: none !important; }}
        p, label, span, div, li {{ color: {txt} !important; font-family: 'Cairo', sans-serif !important; }}
        h1, h2, h3, h4 {{ color: {txt} !important; font-weight: 800 !important; }}

        .hero-box {{
            background: {grad} !important;
            padding: 28px 20px;
            border-radius: 20px;
            text-align: center;
            margin-bottom: 20px;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.22);
            animation: slideUp 0.6s ease-out;
        }}
        .hero-box h1, .hero-box h2, .hero-box h3, .hero-box p, .hero-box span {{ color: #ffffff !important; text-align: center !important; }}
        .hero-icon {{ display: inline-block; font-size: 2.8rem; animation: pulseShield 2.5s infinite ease-in-out; }}

        .pro-card {{
            background: {card_bg} !important;
            border: 1px solid {brd};
            border-top: 5px solid {brd};
            padding: 18px;
            border-radius: 16px;
            margin-bottom: 14px;
            box-shadow: 0 6px 18px rgba(0,0,0,0.08);
            transition: transform 0.3s ease;
            animation: slideUp 0.7s ease-out;
        }}
        .pro-card:hover {{ transform: translateY(-6px); }}
        .anim-icon {{ display: inline-block; font-size: 1.7rem; animation: pulseShield 2.8s infinite; }}
        .radar-spin {{ display: inline-block; font-size: 1.7rem; animation: spinRadar 4s linear infinite; }}

        div[data-baseweb="input"], div[data-baseweb="base-input"] {{ background-color: {input_bg} !important; border-radius: 12px !important; }}
        input, textarea {{ background-color: {input_bg} !important; color: {txt} !important; border: 2px solid {brd} !important; border-radius: 12px !important; }}
        div[data-baseweb="input"] button, button[aria-label*="password"] {{ background: transparent !important; border: none !important; }}
        div[data-baseweb="input"] svg, button[aria-label*="password"] svg {{ fill: {txt} !important; color: {txt} !important; }}

        div[data-testid="stAlert"] {{ background-color: {alert_bg} !important; border: 1px solid {brd} !important; border-radius: 12px !important; }}
        div[data-testid="stAlert"] * {{ color: {txt} !important; }}

        .stButton>button {{
            background: linear-gradient(90deg, #00b09b 0%, #96c93d 100%) !important;
            color: #060913 !important;
            border-radius: 12px !important;
            font-weight: 800 !important;
            border: none !important;
            padding: 10px 20px !important;
        }}
        .stButton>button p {{ color: #060913 !important; font-weight: 800 !important; }}

        .status-badge {{
            display: inline-block;
            background: rgba(16, 185, 129, 0.15);
            border: 1px solid #10b981;
            color: #10b981 !important;
            padding: 5px 14px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: bold;
        }}
        </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="cyber-orbs"><div class="orb o1"></div><div class="orb o2"></div></div>', unsafe_allow_html=True)
    return tpl

def draw_gauge(score, tpl, lang="ar"):
    title_txt = "مؤشر الخطورة (%)" if lang == "ar" else "Cyber Risk Score (%)"
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=score,
        title={'text': title_txt, 'font': {'size': 18, 'family': 'Cairo'}},
        gauge={
            'axis': {'range': (0, 100)},
            'bar': {'color': "#00f2fe"},
            'steps': [
                {'range': (0, 35), 'color': "#10b981"},
                {'range': (35, 70), 'color': "#f59e0b"},
                {'range': (70, 100), 'color': "#ef4444"}
            ]
        }
    ))
    fig.update_layout(height=240, margin=dict(l=15, r=15, t=40, b=15), template=tpl)
    st.plotly_chart(fig, use_container_width=True)
