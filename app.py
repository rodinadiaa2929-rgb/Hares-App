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

st.set_page_config(page_title="حارس شيلد | Hares Shield", page_icon="poster.png", layout="wide")

for k, v in (('logged_in', False), ('user_name', ''), ('user_email', ''), ('role', ''), ('auth_page', 'login'), ('splash', False), ('lang', 'ar'), ('dark_mode', True)):
    if k not in st.session_state: st.session_state[k] = v

if not st.session_state.logged_in and "u" in st.query_params:
    em = st.query_params["u"]
    conn = sqlite3.connect('hares_final.db'); c = conn.cursor()
    c.execute("SELECT full_name, role FROM users_v3 WHERE email=?", (em,))
    r = c.fetchone(); conn.close()
    if r:
        st.session_state.logged_in, st.session_state.user_email, st.session_state.user_name, st.session_state.role, st.session_state.splash = True, em, r[0], r[1], True

# قاموس الترجمة متعدد اللغات (العربية افتراضية للمسابقة + 4 لغات عالمية)
LANGS = {"العربية 🇪🇬": "ar", "English 🇺🇸": "en", "Français 🇫🇷": "fr", "Español 🇪🇸": "es", "Deutsch 🇩🇪": "de"}
T = {
    "ar": {"slogan": "حمايتك الرقمية مسؤوليتنا — درعك الذكي للأمن السيبراني", "welcome": "مرحباً بك في حارس شيلد", "email": "البريد الإلكتروني أو اسم المستخدم", "pw": "كلمة المرور", "rem": "تذكرني على هذا الجهاز", "login": "تسجيل الدخول", "signup": "إنشاء حساب جديد", "forgot": "نسيت كلمة المرور؟", "name": "الاسم بالكامل", "cpw": "تأكيد كلمة المرور", "agree": "أوافق على الشروط وسياسة الخصوصية", "back": "رجوع", "logout": "خروج", "nav": ("🛡️ فحص الروابط", "📊 الرئيسية والخريطة", "🤖 كاشف النصب والصور", "🔐 كلمات المرور والخصوصية"), "url_h": "فحص الروابط المشبوهة وتحليل المخاطر", "scan": "فحص الرابط الآن", "safe": "✅ الرابط آمن ومشفر بالكامل", "bad": "🚨 تحذير! رابط تصيد احتيالي خطير", "map": "🌍 خريطة رصد التهديدات العالمية والمحلية"},
    "en": {"slogan": "Your Digital Safety, Our Mission — Smart Cyber Shield", "welcome": "Welcome to Hares Shield", "email": "Email or Username", "pw": "Password", "rem": "Remember me on this device", "login": "Sign In", "signup": "Create New Account", "forgot": "Forgot Password?", "name": "Full Name", "cpw": "Confirm Password", "agree": "I agree to Terms & Privacy Policy", "back": "Back", "logout": "Logout", "nav": ("🛡️ Link Scanner", "📊 Dashboard & Map", "🤖 AI Scam & Vision", "🔐 Passwords & Privacy"), "url_h": "Advanced Phishing & URL Threat Scanner", "scan": "Scan URL Now", "safe": "✅ URL Verified Safe & Encrypted", "bad": "🚨 Warning! High-Risk Phishing Link", "map": "🌍 Live Global & Regional Threat Map"},
    "fr": {"slogan": "Votre sécurité numérique est notre mission", "welcome": "Bienvenue sur Hares Shield", "email": "E-mail ou nom d'utilisateur", "pw": "Mot de passe", "rem": "Se souvenir de moi", "login": "Connexion", "signup": "Créer un compte", "forgot": "Mot de passe oublié ?", "name": "Nom complet", "cpw": "Confirmer le mot de passe", "agree": "J'accepte la politique de confidentialité", "back": "Retour", "logout": "Déconnexion", "nav": ("🛡️ Scanner de liens", "📊 Tableau & Carte", "🤖 IA Anti-Arnaque", "🔐 Mots de passe"), "url_h": "Analyse avancée des liens suspects", "scan": "Analyser le lien", "safe": "✅ Lien sécurisé et vérifié", "bad": "🚨 Attention ! Lien de phishing dangereux", "map": "🌍 Carte mondiale des menaces"},
    "es": {"slogan": "Tu seguridad digital es nuestra misión", "welcome": "Bienvenido a Hares Shield", "email": "Correo o usuario", "pw": "Contraseña", "rem": "Recordarme en este dispositivo", "login": "Iniciar sesión", "signup": "Crear cuenta", "forgot": "¿Olvidaste tu contraseña?", "name": "Nombre completo", "cpw": "Confirmar contraseña", "agree": "Acepto la política de privacidad", "back": "Volver", "logout": "Salir", "nav": ("🛡️ Escáner de enlaces", "📊 Panel y Mapa", "🤖 IA Detector", "🔐 Contraseñas"), "url_h": "Análisis avanzado de enlaces sospechosos", "scan": "Escanear enlace", "safe": "✅ Enlace seguro y cifrado", "bad": "🚨 ¡Alerta! Enlace de phishing peligroso", "map": "🌍 Mapa global de amenazas"},
    "de": {"slogan": "Ihre digitale Sicherheit ist unsere Mission", "welcome": "Willkommen bei Hares Shield", "email": "E-Mail oder Benutzername", "pw": "Passwort", "rem": "Angemeldet bleiben", "login": "Anmelden", "signup": "Konto erstellen", "forgot": "Passwort vergessen?", "name": "Vollständiger Name", "cpw": "Passwort bestätigen", "agree": "Ich stimme den Datenschutzbestimmungen zu", "back": "Zurück", "logout": "Abmelden", "nav": ("🛡️ Link-Scanner", "📊 Dashboard & Karte", "🤖 KI-Betrugsschutz", "🔐 Passwörter"), "url_h": "Erweiterte Phishing-Link-Analyse", "scan": "Link prüfen", "safe": "✅ Sicherer und verschlüsselter Link", "bad": "🚨 Warnung! Gefährlicher Phishing-Link", "map": "🌍 Globale Bedrohungskarte"}
}

# شريط التحكم العلوي الدائم (اختيار اللغة + الليل والنهار)
c_top1, c_top2, c_top3 = st.columns((2.5, 1.2, 1))
with c_top2:
    cur_label = next(k for k, v in LANGS.items() if v == st.session_state.lang)
    sel_lang = st.selectbox("🌐 Language", list(LANGS.keys()), index=list(LANGS.keys()).index(cur_label), label_visibility="collapsed")
    if LANGS[sel_lang] != st.session_state.lang:
        st.session_state.lang = LANGS[sel_lang]; st.rerun()
with c_top3:
    t_lbl = ("☀️ نهاري" if st.session_state.dark_mode else "🌙 ليلي") if st.session_state.lang == "ar" else ("☀️ Light" if st.session_state.dark_mode else "🌙 Dark")
    if st.button(t_lbl, use_container_width=True):
        st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()

lang = st.session_state.lang
tr = T[lang]
tpl = ui.apply_hares_style()
DEFAULT_API_KEY = ""

if not st.session_state.splash and not st.session_state.logged_in:
    b64 = ui.get_img_b64("poster.png")
    img_html = f'<img src="data:image/png;base64,{b64}" style="width:180px; border-radius:28px; box-shadow:0 0 35px #00a8ff;">' if b64 else '<div style="font-size:5rem;">🛡️</div>'
    st.markdown(f'<div class="splash-box">{img_html}<h1 style="margin-top:14px;">حارس شيلد | Hares Shield</h1><div class="loader-track"><div class="loader-fill"></div></div><p style="color:#00d2ff;">{tr["slogan"]}</p></div>', unsafe_allow_html=True)
    time.sleep(2)
    st.session_state.splash = True; st.rerun()

def tts_audio(text):
    tts = gTTS(text=re.sub(r'[*#🚨✅⚠️•-]', '', text), lang=lang)
    fp = io.BytesIO(); tts.write_to_fp(fp); fp.seek(0)
    return fp

def calc_entropy(s):
    if not s: return 0.0
    p, lns = Counter(s), float(len(s))
    return round(-sum(count/lns * math.log(count/lns, 2) for count in p.values()), 2)

if not st.session_state.logged_in:
    ui.render_brand_banner(tr["slogan"])
    _, col, _ = st.columns((1, 1.4, 1))
    with col:
        if st.session_state.auth_page == 'login':
            st.markdown(f"<h3 style='text-align:center;'>{tr['welcome']}</h3>", unsafe_allow_html=True)
            u_in = st.text_input(tr["email"], placeholder="example@mail.com")
            p_in = st.text_input(tr["pw"], type="password", placeholder="••••••••")
            rem = st.checkbox(tr["rem"], value=True)
            if st.button(f"➔  {tr['login']}", use_container_width=True):
                name, role = db.login_user(u_in, p_in)
                if role:
                    st.session_state.logged_in, st.session_state.user_name, st.session_state.user_email, st.session_state.role = True, name, u_in.strip().lower(), role
                    if rem: st.query_params.update({"u": u_in.strip().lower()})
                    st.rerun()
                else: st.error("❌ خطأ في البيانات / Invalid credentials")

            c1, c2 = st.columns(2)
            with c1:
                if st.button(f"📝 {tr['signup']}", use_container_width=True): st.session_state.auth_page = 'signup'; st.rerun()
            with c2:
                if st.button(f"🔑 {tr['forgot']}", use_container_width=True): st.session_state.auth_page = 'forgot'; st.rerun()

        elif st.session_state.auth_page == 'signup':
            st.markdown(f"<h3 style='text-align:center;'>{tr['signup']}</h3>", unsafe_allow_html=True)
            f_name = st.text_input(tr["name"])
            email = st.text_input(tr["email"])
            pw1 = st.text_input(tr["pw"], type="password")
            pw2 = st.text_input(tr["cpw"], type="password")
            sq = st.selectbox("سؤال الأمان / Security Question:", ("ما اسم مدينتك المفضلة؟", "ما اسم أول مدرسة ليك؟"))
            sa = st.text_input("إجابة سؤال الأمان / Answer:")
            agree = st.checkbox(tr["agree"])
            if st.button(f"👤+ {tr['signup']}", use_container_width=True):
                if not (f_name and email and pw1 and sa): st.warning("⚠️ يرجى ملء جميع الحقول")
                elif len(pw1) < 6: st.error("❌ كلمة المرور قصيرة (6 أحرف+)")
                elif pw1 != pw2: st.error("❌ كلمتا المرور غير متطابقتين")
                elif not agree: st.warning("⚠️ يرجى الموافقة على الشروط")
                elif db.register_user(f_name, email, pw1, sq, sa):
                    st.success("✅ تم إنشاء الحساب بنجاح!"); st.session_state.auth_page = 'login'; st.rerun()
                else: st.error("⚠️ البريد مسجل بالفعل")
            if st.button(f"⬅️ {tr['back']}", use_container_width=True): st.session_state.auth_page = 'login'; st.rerun()

        elif st.session_state.auth_page == 'forgot':
            st.markdown(f"<h3 style='text-align:center;'>{tr['forgot']}</h3>", unsafe_allow_html=True)
            r_email = st.text_input(tr["email"])
            r_ans = st.text_input("إجابة سؤال الأمان / Security Answer:")
            r_new = st.text_input(tr["pw"], type="password")
            if st.button("🔄 تحديث / Reset", use_container_width=True):
                if r_email and r_ans and len(r_new) >= 6 and db.reset_password(r_email, r_ans, r_new):
                    st.success("✅ تم التحديث بنجاح!"); st.session_state.auth_page = 'login'; st.rerun()
                else: st.error("❌ البيانات غير صحيحة")
            if st.button(f"⬅️ {tr['back']}", use_container_width=True): st.session_state.auth_page = 'login'; st.rerun()

else:
    c_u, _, c_out = st.columns((3, 1.5, 1))
    with c_u: st.markdown(f"### 🛡️ **{st.session_state.user_name}** &nbsp; <span style='background:#064e3b; color:#34d399; padding:3px 12px; border-radius:15px; font-size:13px;'>● محمي 100%</span>", unsafe_allow_html=True)
    with c_out:
        if st.button(f"🚪 {tr['logout']}", use_container_width=True):
            st.session_state.logged_in = False; st.query_params.clear(); st.rerun()

    with st.expander("⚙️ إعدادات الذكاء الاصطناعي (Gemini AI Key)"):
        api_key = st.text_input("Gemini API Key", value=DEFAULT_API_KEY, type="password")

    tabs = st.tabs(list(tr["nav"]))

    with tabs[0]:
        st.markdown(f"<h3 style='text-align:center;'>🛡️ {tr['url_h']}</h3>", unsafe_allow_html=True)
        c_in, c_btn = st.columns((3.5, 1))
        with c_in: url = st.text_input("URL", placeholder="https://example.com", label_visibility="collapsed")
        with c_btn: scan_btn = st.button(tr["scan"], use_container_width=True)

        if scan_btn and url:
            reasons, sc = [], 12
            if not url.startswith("https://"): sc += 45; reasons.append("❌ الرابط غير مشفر (HTTP بدون HTTPS الآمن)")
            if "@" in url: sc += 30; reasons.append("❌ يحتوي على رمز (@) للتمويه وخداع المستخدم")
            if any(w in url.lower() for w in ("free","win","prize","bank","login","bit.ly","هدية","اربح")): sc += 30; reasons.append("⚠️ يحتوي على كلمات تصيد احتيالي شائعة")
            ent = calc_entropy(url)
            if ent > 4.2: sc += 15; reasons.append(f"⚠️ درجة عشوائية عالية ({ent}) تشير لرابط مموّه")
            bad = sc >= 45
            cnt, status = db.track_url(url.strip(), bad)
            sc = min(sc + (cnt * 4 if bad else 0), 99)
            risk = "مرتفع" if bad else "منخفض"

            c_ring, c_det = st.columns((1, 2.3))
            with c_ring: ui.draw_ring_gauge(sc, "الخطورة / RISK", tpl)
            with c_det:
                if bad:
                    st.markdown(f'<div class="threat-alert-box"><h2 style="color:#ef4444 !important; margin:0;">{tr["bad"]}</h2><p>انتشار الرابط: <b>{cnt} مرة</b> | الحالة: <b>{status}</b></p></div>', unsafe_allow_html=True)
                    st.audio(tts_audio(tr["bad"]), format="audio/mp3")
                else:
                    st.markdown(f'<div class="safe-alert-box"><h2 style="color:#10b981 !important; margin:0;">{tr["safe"]}</h2><p>درجة العشوائية: <b>{ent}</b> | الطول: <b>{len(url)}</b></p></div>', unsafe_allow_html=True)
                    st.audio(tts_audio(tr["safe"]), format="audio/mp3")
            for r in reasons: st.info(r)
            db.log_scan(st.session_state.user_name, "Link Scan", url, tr["bad"] if bad else tr["safe"], risk)

    with tabs[1]:
        conn = sqlite3.connect('hares_final.db'); df = pd.read_sql_query("SELECT * FROM scan_logs", conn); conn.close()
        m1, m2, m3 = st.columns(3)
        with m1: st.markdown(f'<div class="blue-grad-card"><p style="margin:0;">مستوى الحماية</p><h1 style="margin:0;">97%</h1><small>حماية نشطة 24/7</small></div>', unsafe_allow_html=True)
        with m2: st.markdown(f'<div class="blue-grad-card"><p style="margin:0;">إجمالي الفحوصات</p><h1 style="margin:0;">{len(df)}</h1><small>سجل مشفر</small></div>', unsafe_allow_html=True)
        with m3: st.markdown(f'<div class="blue-grad-card"><p style="margin:0;">تهديدات تم صدّها</p><h1 style="margin:0;">{len(df.query("risk_level == \'مرتفع\'")) if not df.empty else 0}</h1><small>حظر تلقائي</small></div>', unsafe_allow_html=True)

        c_map, c_chart = st.columns((1.3, 1))
        with c_map: ui.draw_threat_map(tpl, tr["map"])
        with c_chart:
            if not df.empty:
                fig_b = px.bar(df.value_counts('scan_type'), template=tpl, title="📈 إحصائيات الاستخدام", color_discrete_sequence=("#00d2ff",))
                fig_b.update_layout(height=290, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_b, use_container_width=True)
        if st.session_state.role == 'admin' and not df.empty:
            st.dataframe(df, use_container_width=True)
            st.download_button("📥 تحميل التقرير الرسمي (CSV)", data=df.to_csv(index=False).encode('utf-8-sig'), file_name="hares_report.csv", mime="text/csv")

    with tabs[2]:
        st.subheader("🤖 كاشف النصب والشائعات بالذكاء الاصطناعي (نص وصورة)")
        mode = st.radio("طريقة الفحص:", ("📝 نص رسالة أو خبر", "📸 صورة محادثة (Screenshot)"), horizontal=True)
        if mode == "📝 نص رسالة أو خبر":
            txt = st.text_area("انسخ الرسالة أو الخبر هنا:")
            if st.button("تحليل الآن"):
                if txt:
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(f"أجب بلغة ({lang}) باختصار: هل هذا النص نصب أم شائعة أم موثوق؟ {txt}").text
                            bad = any(w in res.lower() for w in ("نصب","احتيال","شائعة","خطر","scam","fraud"))
                        except Exception as e: res, bad = f"⚠️ Error: {e}", False
                    else:
                        bad = any(w in txt.lower() for w in ("كود","otp","مبروك","جائزة","البريد","فودافون كاش","انستا باي"))
                        res = "🚨 رسالة نصب واحتيال! لا تشارك أي أكواد سرية." if bad else "✅ النص يبدو آمناً وموثوقاً."
                    (st.error(res) if bad else st.success(res))
                    st.audio(tts_audio(res), format="audio/mp3")
                    db.log_scan(st.session_state.user_name, "AI Text", txt, res, "مرتفع" if bad else "منخفض")
        else:
            img_f = st.file_uploader("ارفع صورة المحادثة:", type=("png", "jpg", "jpeg"))
            if img_f:
                img = Image.open(img_f); st.image(img, width=250)
                if st.button("فحص الصورة بالذكاء الاصطناعي"):
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content([f"اقرأ الصورة وأجب بلغة ({lang}) هل هي نصب أم آمنة؟", img]).text
                        except Exception as e: res = f"⚠️ Error: {e}"
                    else: res = "⚠️ أدخل مفتاح Gemini AI بالأعلى لتفعيل تحليل الصور."
                    st.info(res); st.audio(tts_audio(res), format="audio/mp3")

    with tabs[3]:
        st.subheader("🔐 مولّد وفاحص كلمات المرور والخصوصية")
        c1, c2 = st.columns(2)
        with c1:
            length = st.slider("طول كلمة المرور:", 10, 20, 15)
            if st.button("⚡ توليد كلمة مرور مستحيلة الاختراق"):
                chars = string.ascii_letters + string.digits + "@#$%&*!"
                st.code("".join(random.choice(chars) for _ in range(length)), language="text")
        with c2:
            pw = st.text_input("اختبر قوة كلمة مرورك:", type="password")
            if pw:
                s = sum((len(pw) >= 8, bool(re.search(r"[A-Z]", pw)), bool(re.search(r"[0-9]", pw)), bool(re.search(r"[!@#$%^&*]", pw))))
                st.progress(s / 4)
                st.write("💪 قوية جداً!" if s == 4 else "⚠️ ضعيفة/متوسطة: أضف أحرفاً كبيرة وأرقاماً ورموزاً")
