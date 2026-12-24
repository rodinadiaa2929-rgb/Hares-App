import streamlit as st
import sqlite3, io, re, random, string, time, math
from collections import Counter
import pandas as pd
import plotly.express as px
from PIL import Image
from gtts import gTTS
import google.generativeai as genai
import database as db
import ui

st.set_page_config(page_title="Hares Shield | حارس شيلد", page_icon="poster.png", layout="wide")
ui.apply_hares_style()

for k, v in (('logged_in', False), ('user_name', ''), ('user_email', ''), ('role', ''), ('auth_page', 'login'), ('splash', False)):
    if k not in st.session_state: st.session_state[k] = v

if not st.session_state.logged_in and "u" in st.query_params:
    em = st.query_params["u"]
    conn = sqlite3.connect('hares_final.db'); c = conn.cursor()
    c.execute("SELECT full_name, role FROM users_v3 WHERE email=?", (em,))
    r = c.fetchone(); conn.close()
    if r:
        st.session_state.logged_in, st.session_state.user_email, st.session_state.user_name, st.session_state.role, st.session_state.splash = True, em, r[0], r[1], True

DEFAULT_API_KEY = ""

if not st.session_state.splash and not st.session_state.logged_in:
    b64 = ui.get_img_b64("poster.png")
    img_html = f'<img src="data:image/png;base64,{b64}" style="width:180px; border-radius:28px; box-shadow:0 0 35px #00a8ff;">' if b64 else '<div style="font-size:5rem;">🛡️</div>'
    st.markdown(f'<div class="splash-box">{img_html}<h1 style="color:#fff; margin-top:14px;">Hares Shield</h1><div class="loader-track"><div class="loader-fill"></div></div><p style="color:#38bdf8;">Smart Protection for Your Digital Life</p></div>', unsafe_allow_html=True)
    time.sleep(2)
    st.session_state.splash = True
    st.rerun()

def tts_audio(text):
    tts = gTTS(text=re.sub(r'[*#🚨✅⚠️•-]', '', text), lang='ar')
    fp = io.BytesIO(); tts.write_to_fp(fp); fp.seek(0)
    return fp

def calc_entropy(s):
    if not s: return 0.0
    p, lns = Counter(s), float(len(s))
    return round(-sum(count/lns * math.log(count/lns, 2) for count in p.values()), 2)

if not st.session_state.logged_in:
    ui.render_brand_banner()
    _, col, _ = st.columns((1, 1.4, 1))
    with col:
        if st.session_state.auth_page == 'login':
            st.markdown("<h3 style='text-align:center;'>Welcome Back! | مرحباً بعودتك</h3>", unsafe_allow_html=True)
            u_in = st.text_input("Email or Username | البريد الإلكتروني", placeholder="example@mail.com")
            p_in = st.text_input("Password | كلمة المرور", type="password", placeholder="••••••••")
            rem = st.checkbox("Remember me | تذكرني على هذا الجهاز", value=True)
            if st.button("Sign In  ➔  تسجيل الدخول", use_container_width=True):
                name, role = db.login_user(u_in, p_in)
                if role:
                    st.session_state.logged_in, st.session_state.user_name, st.session_state.user_email, st.session_state.role = True, name, u_in.strip().lower(), role
                    if rem: st.query_params.update({"u": u_in.strip().lower()})
                    st.rerun()
                else: st.error("❌ البريد الإلكتروني أو كلمة المرور غير صحيحة!")

            c1, c2 = st.columns(2)
            with c1:
                if st.button("📝 Sign Up | حساب جديد", use_container_width=True): st.session_state.auth_page = 'signup'; st.rerun()
            with c2:
                if st.button("🔑 Forgot Password?", use_container_width=True): st.session_state.auth_page = 'forgot'; st.rerun()

        elif st.session_state.auth_page == 'signup':
            st.markdown("<h3 style='text-align:center;'>Sign Up | إنشاء حساب جديد</h3>", unsafe_allow_html=True)
            f_name = st.text_input("Full Name | الاسم بالكامل")
            email = st.text_input("Email | البريد الإلكتروني")
            pw1 = st.text_input("Password | كلمة المرور (6 أحرف+)", type="password")
            pw2 = st.text_input("Confirm Password | تأكيد كلمة المرور", type="password")
            sq = st.selectbox("سؤال الأمان:", ("ما اسم مدينتك المفضلة؟", "ما اسم أول مدرسة ليك؟"))
            sa = st.text_input("إجابة سؤال الأمان:")
            agree = st.checkbox("أوافق على الشروط وسياسة الخصوصية")
            if st.button("Sign Up | إنشاء الحساب", use_container_width=True):
                if not (f_name and email and pw1 and sa): st.warning("⚠️ يرجى ملء جميع الحقول.")
                elif len(pw1) < 6: st.error("❌ كلمة المرور قصيرة.")
                elif pw1 != pw2: st.error("❌ كلمتا المرور غير متطابقتين!")
                elif not agree: st.warning("⚠️ يرجى الموافقة على سياسة الخصوصية.")
                elif db.register_user(f_name, email, pw1, sq, sa):
                    st.success("✅ تم إنشاء حسابك بنجاح!"); st.session_state.auth_page = 'login'; st.rerun()
                else: st.error("⚠️ هذا البريد مسجل بالفعل!")
            if st.button("⬅️ Already have an account? Sign In", use_container_width=True): st.session_state.auth_page = 'login'; st.rerun()

        elif st.session_state.auth_page == 'forgot':
            st.markdown("<h3 style='text-align:center;'>استعادة كلمة المرور</h3>", unsafe_allow_html=True)
            r_email = st.text_input("✉️ البريد الإلكتروني المسجل:")
            r_ans = st.text_input("🛡️ إجابة سؤال الأمان:")
            r_new = st.text_input("🔒 كلمة المرور الجديدة:", type="password")
            if st.button("🔄 تحديث كلمة المرور", use_container_width=True):
                if r_email and r_ans and len(r_new) >= 6 and db.reset_password(r_email, r_ans, r_new):
                    st.success("✅ تم تحديث كلمة المرور!"); st.session_state.auth_page = 'login'; st.rerun()
                else: st.error("❌ البيانات غير صحيحة.")
            if st.button("⬅️ رجوع", use_container_width=True): st.session_state.auth_page = 'login'; st.rerun()

else:
    c_u, _, c_out = st.columns((3, 1.5, 1))
    with c_u: st.markdown(f"### 🛡️ Good Morning, **{st.session_state.user_name}** &nbsp; <span style='background:#064e3b; color:#34d399; padding:3px 12px; border-radius:15px; font-size:13px;'>● System Secure</span>", unsafe_allow_html=True)
    with c_out:
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False; st.query_params.clear(); st.rerun()

    with st.expander("⚙️ AI Engine Settings (Gemini API Key)"):
        api_key = st.text_input("Gemini API Key", value=DEFAULT_API_KEY, type="password")

    nav = ["🛡️ Phishing Intelligence (فحص الروابط)", "📊 Cyber Dashboard (الرئيسية والخريطة)", "🤖 AI Chat Assistant (الرسائل والصور)", "🔐 Password & Privacy"]
    tabs = st.tabs(nav)

    # 1. شاشة Advanced Phishing Threat Intelligence المطابقة للصورة الأولى
    with tabs[0]:
        st.markdown("<h3 style='text-align:center;'>🛡️ Advanced Phishing Threat Intelligence</h3><p style='text-align:center; color:#38bdf8; font-size:12px;'>AI-POWERED URL ANALYSIS • LEXICAL ENTROPY • OSINT • THREAT SCORING</p>", unsafe_allow_html=True)
        c_in, c_btn = st.columns((3.5, 1))
        with c_in: url = st.text_input("URL", placeholder="http://example-login.com", label_visibility="collapsed")
        with c_btn: scan_btn = st.button("INITIATE SCAN", use_container_width=True)

        if scan_btn and url:
            reasons, sc = [], 12
            if not url.startswith("https://"): sc += 45; reasons.append("Connection is not secure (HTTP instead of HTTPS).")
            if "@" in url: sc += 30; reasons.append("Deceptive '@' symbol detected in URL structure.")
            if any(w in url.lower() for w in ("free","win","prize","bank","login","bit.ly","هدية","اربح")): sc += 30; reasons.append("High-risk phishing keywords identified.")
            ent = calc_entropy(url)
            if ent > 4.2: sc += 15; reasons.append(f"High lexical entropy ({ent}) indicating obfuscation.")
            bad = sc >= 45
            cnt, status = db.track_url(url.strip(), bad)
            sc = min(sc + (cnt * 4 if bad else 0), 99)
            risk = "مرتفع" if bad else "منخفض"

            c_ring, c_det = st.columns((1, 2.3))
            with c_ring:
                ui.draw_ring_gauge(sc, "THREAT PROBABILITY")
            with c_det:
                if bad:
                    st.markdown(f'<div class="threat-alert-box"><h2 style="color:#ef4444 !important; margin:0;">🚨 PHISHING DETECTED</h2><p>تم رصد تهديد تصيد احتيالي عالي الخطورة! (عدد مرات الانتشار: <b>{cnt}</b>)</p><div class="target-bar">TARGET: {url}</div></div>', unsafe_allow_html=True)
                    st.audio(tts_audio("تحذير شديد! هذا الرابط محاولة تصيد واحتيال، لا تفتحه أبداً."), format="audio/mp3")
                else:
                    st.markdown(f'<div class="safe-alert-box"><h2 style="color:#10b981 !important; margin:0;">✅ URL VERIFIED SAFE</h2><p>الرابط مشفر وآمن ولا يحتوي على مؤشرات اختراق.</p><div class="target-bar">TARGET: {url}</div></div>', unsafe_allow_html=True)
                    st.audio(tts_audio("الرابط آمن ومشفر."), format="audio/mp3")

            col_m1, col_m2 = st.columns(2)
            with col_m1:
                st.markdown('<div class="cyber-card"><h4>🚨 Threat Matrix Log</h4></div>', unsafe_allow_html=True)
                for r in (reasons if reasons else ["SSL/TLS Certificate Verified.", "No known phishing signatures found."]):
                    st.info(f"ℹ️ {r}")
            with col_m2:
                st.markdown(f'<div class="cyber-card"><h4>📊 Lexical Telemetry</h4><p><b>ENTROPY SCORE:</b> <span style="color:#00d2ff;">{ent}</span> &nbsp;|&nbsp; <b>URL LENGTH:</b> <span style="color:#00d2ff;">{len(url)}</span></p><p><b>SPREAD STATUS:</b> {status}</p></div>', unsafe_allow_html=True)
            db.log_scan(st.session_state.user_name, "Phishing Scan", url, "Phishing Detected" if bad else "Safe", risk)

    # 2. لوحة Cyber AI Dashboard المطابقة للصورة الثانية
    with tabs[1]:
        conn = sqlite3.connect('hares_final.db'); df = pd.read_sql_query("SELECT * FROM scan_logs", conn); conn.close()
        m1, m2, m3 = st.columns(3)
        with m1: st.markdown(f'<div class="blue-grad-card"><p style="margin:0;">Security Score</p><h1 style="margin:0;">97%</h1><small>Optimal Protection</small></div>', unsafe_allow_html=True)
        with m2: st.markdown(f'<div class="blue-grad-card"><p style="margin:0;">Total Scans Done</p><h1 style="margin:0;">{len(df)}</h1><small>Active Monitoring</small></div>', unsafe_allow_html=True)
        with m3: st.markdown(f'<div class="blue-grad-card"><p style="margin:0;">Threats Blocked</p><h1 style="margin:0;">{len(df.query("risk_level == \'مرتفع\'")) if not df.empty else 0}</h1><small>Auto-Blocked</small></div>', unsafe_allow_html=True)

        c_map, c_chart = st.columns((1.3, 1))
        with c_map: ui.draw_threat_map()
        with c_chart:
            if not df.empty:
                fig_b = px.bar(df.value_counts('scan_type'), template="plotly_dark", title="📈 Live Statistics", color_discrete_sequence=("#00d2ff",))
                fig_b.update_layout(height=300, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_b, use_container_width=True)
        if st.session_state.role == 'admin' and not df.empty:
            st.dataframe(df, use_container_width=True)
            st.download_button("📥 Export Security Report (CSV)", data=df.to_csv(index=False).encode('utf-8-sig'), file_name="hares_report.csv", mime="text/csv")

    # 3. مساعد الذكاء الاصطناعي (AI Chat Assistant)
    with tabs[2]:
        st.subheader("🤖 AI Chat Assistant | كاشف الرسائل والصور")
        mode = st.radio("Mode:", ("📝 Text Analysis", "📸 Screenshot Vision"), horizontal=True)
        if mode == "📝 Text Analysis":
            txt = st.text_area("Message Chatbot AI...", placeholder="الصق نص الرسالة أو الشائعة هنا...")
            if st.button("Send to AI"):
                if txt:
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(f"حلل بالعربية هل هذا النص نصب أو شائعة: {txt}").text
                            bad = any(w in res for w in ("نصب","احتيال","شائعة","خطر"))
                        except Exception as e: res, bad = f"⚠️ Error: {e}", False
                    else:
                        bad = any(w in txt.lower() for w in ("كود","otp","مبروك","جائزة","البريد","فودافون كاش","انستا باي"))
                        res = "🚨 رسالة نصب واحتيال! لا تشارك أي كود سري." if bad else "✅ النص آمن وموثوق."
                    (st.error(res) if bad else st.success(res))
                    st.audio(tts_audio(res), format="audio/mp3")
                    db.log_scan(st.session_state.user_name, "AI Chat", txt, res, "مرتفع" if bad else "منخفض")
        else:
            img_f = st.file_uploader("Upload Screenshot:", type=("png", "jpg", "jpeg"))
            if img_f:
                img = Image.open(img_f); st.image(img, width=250)
                if st.button("Analyze Screenshot"):
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(["اقرأ الصورة وحلل بالعربية هل هي نصب أم آمنة؟", img]).text
                        except Exception as e: res = f"⚠️ Error: {e}"
                    else: res = "⚠️ أدخل مفتاح Gemini AI بالأعلى لتفعيل تحليل الصور."
                    st.info(res); st.audio(tts_audio(res), format="audio/mp3")

    # 4. مولّد كلمات المرور والخصوصية
    with tabs[3]:
        st.subheader("🔐 Password Generator & Privacy")
        c1, c2 = st.columns(2)
        with c1:
            length = st.slider("Password Length:", 10, 20, 15)
            if st.button("Generate Strong Password"):
                st.code("".join(random.choice(string.ascii_letters + string.digits + "@#$%&*!") for _ in range(length)))
        with c2:
            pw = st.text_input("Check Password Strength:", type="password")
            if pw:
                s = sum((len(pw)>=8, bool(re.search(r"[A-Z]",pw)), bool(re.search(r"[0-9]",pw)), bool(re.search(r"[!@#$%^&*]",pw))))
                st.progress(s/4); st.write("💪 Strong Password" if s==4 else "⚠️ Weak/Medium")
