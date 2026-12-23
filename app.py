import streamlit as st
import streamlit.components.v1 as components
import sqlite3, io, re, random, string, time, os
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from PIL import Image, ExifTags
from gtts import gTTS
import google.generativeai as genai
import database as db

st.set_page_config(page_title="Hares AI - حارس", page_icon="icon.png", layout="wide")

for k, v in [('logged_in', False), ('username', ''), ('role', ''), ('show_login', False), ('login_attempts', 0), ('lang', 'ar'), ('dark_mode', True)]:
    if k not in st.session_state: st.session_state[k] = v

if 'cap1' not in st.session_state:
    st.session_state.cap1, st.session_state.cap2 = random.randint(2, 9), random.randint(1, 8)

lang = st.session_state.lang
DEFAULT_API_KEY = ""
if 'splash_done' not in st.session_state:
    st.session_state.splash_done = False

if not st.session_state.splash_done:
    if os.path.exists("poster.png"):
        _, c_sp, _ = st.columns((1.5, 1, 1.5))
        with c_sp:
            st.image("poster.png", use_container_width=True)
    time.sleep(5)
    st.session_state.splash_done = True
    st.session_state.show_login = True
    st.rerun()

# --- تنسيق الألوان والحركة والوضع الليلي/النهاري ---
if st.session_state.dark_mode:
    bg, grid, txt, inp, card, alrt, brd = "#050811", "rgba(0,242,254,0.09)", "#f8fafc", "#0f172a", "rgba(15,23,42,0.9)", "#1e293b", "#00f2fe"
    grad, tpl = "linear-gradient(135deg, #020617 0%, #0f172a 40%, #0284c7 100%)", "plotly_dark"
else:
    bg, grid, txt, inp, card, alrt, brd = "#f1f5f9", "rgba(37,99,235,0.08)", "#0f172a", "#ffffff", "#ffffff", "#dbeafe", "#2563eb"
    grad, tpl = "linear-gradient(135deg, #1e3a8a 0%, #2563eb 50%, #0ea5e9 100%)", "plotly_white"

st.markdown(f"""<style>
@import url('https://googleapis.com');
@keyframes moveGrid {{ 0% {{ background-position: 0 0; }} 100% {{ background-position: 60px 60px; }} }}
@keyframes pulse {{ 0%, 100% {{ transform: scale(1); }} 50% {{ transform: scale(1.12); }} }}
.stApp {{ background-color: {bg} !important; background-image: linear-gradient({grid} 1.5px, transparent 1.5px), linear-gradient(90deg, {grid} 1.5px, transparent 1.5px) !important; background-size: 60px 60px !important; animation: moveGrid 5s linear infinite !important; color: {txt} !important; font-family: 'Cairo', sans-serif !important; direction: {'rtl' if lang=='ar' else 'ltr'}; text-align: {'right' if lang=='ar' else 'left'}; }}
section[data-testid="stSidebar"], button[data-testid="collapsedControl"] {{ display: none !important; }}
p, label, span, div, li {{ color: {txt} !important; font-family: 'Cairo', sans-serif !important; }}
h1, h2, h3, h4 {{ color: {txt} !important; font-weight: 800 !important; }}
.hero-box {{ background: {grad} !important; padding: 26px; border-radius: 20px; text-align: center; margin-bottom: 20px; border: 1px solid {brd}; }}
.hero-box h1, .hero-box h2, .hero-box h3, .hero-box p, .hero-box span {{ color: #ffffff !important; text-align: center !important; }}
.hero-icon {{ display: inline-block; font-size: 2.8rem; animation: pulse 2.5s infinite; }}
.pro-card {{ background: {card} !important; border: 1px solid {brd}; border-top: 4px solid {brd}; padding: 16px; border-radius: 15px; margin-bottom: 12px; }}
div[data-baseweb="input"], div[data-baseweb="base-input"] {{ background-color: {inp} !important; border-radius: 10px !important; }}
input, textarea {{ background-color: {inp} !important; color: {txt} !important; border: 2px solid {brd} !important; border-radius: 10px !important; }}
div[data-baseweb="input"] button, button[aria-label*="password"] {{ background: transparent !important; border: none !important; }}
div[data-baseweb="input"] svg, button[aria-label*="password"] svg {{ fill: {txt} !important; color: {txt} !important; }}
div[data-testid="stAlert"] {{ background-color: {alrt} !important; border: 1px solid {brd} !important; }}
div[data-testid="stAlert"] * {{ color: {txt} !important; }}
.stButton>button {{ background: linear-gradient(90deg, #00f2fe 0%, #4facfe 100%) !important; color: #050811 !important; border-radius: 10px !important; font-weight: 800 !important; border: none !important; }}
.stButton>button p {{ color: #050811 !important; font-weight: 800 !important; }}
</style>""", unsafe_allow_html=True)

def draw_gauge(score):
    fig = go.Figure(go.Indicator(mode="gauge+number", value=score, title={'text': "نسبة الخطورة (%)" if lang=='ar' else "Risk (%)", 'font': {'size': 18, 'family': 'Cairo'}},
        gauge={'axis': {'range': (0, 100)}, 'bar': {'color': "#00f2fe"}, 'steps': [{'range': (0, 35), 'color': "#10b981"}, {'range': (35, 70), 'color': "#f59e0b"}, {'range': (70, 100), 'color': "#ef4444"}]}))
    fig.update_layout(height=230, margin=dict(l=15, r=15, t=40, b=15), template=tpl)
    st.plotly_chart(fig, use_container_width=True)

def tts_audio(text):
    tts = gTTS(text=re.sub(r'[*#🚨✅⚠️•-]', '', text), lang='ar' if lang=='ar' else 'en')
    fp = io.BytesIO(); tts.write_to_fp(fp); fp.seek(0)
    return fp

# --- 1. الواجهة الخارجية ---
if not st.session_state.logged_in and not st.session_state.show_login:
    _, c_lang, c_theme = st.columns((2.5, 1, 1))
    with c_lang:
        if st.button("🌐 English" if lang=='ar' else "🌐 العربية", key="l1", use_container_width=True):
            st.session_state.lang = 'en' if lang=='ar' else 'ar'; st.rerun()
    with c_theme:
        if st.button("☀️ نهاري" if st.session_state.dark_mode else "🌙 ليلي", key="t1", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()

    st.markdown('<div class="hero-box"><div class="hero-icon">🛡️</div><h1>منصة حارس (Hares AI)</h1><h3>درعك الذكي للأمن السيبراني وحماية الهاتف والمواطنة الرقمية</h3><p>منظومة متكاملة بالذكاء الاصطناعي لحماية الأسرة المصرية من الاختراق والنصب والشائعات.</p></div>' if lang=='ar' else '<div class="hero-box"><div class="hero-icon">🛡️</div><h1>Hares AI Platform</h1><h3>Smart Shield for Cybersecurity & Mobile Protection</h3><p>AI-powered protection against hacking, scams, and misinformation.</p></div>', unsafe_allow_html=True)

    _, col_cta, _ = st.columns((1, 2, 1))
    with col_cta:
        if st.button("🚀 الدخول إلى مركز الحماية" if lang=='ar' else "🚀 Enter Security Center", use_container_width=True):
            st.session_state.show_login = True; st.rerun()

    c1, c2, c3 = st.columns(3)
    with c1: st.markdown('<div class="pro-card"><h4>📱 حارس الهاتف والطوارئ</h4><p>فحص اتصال الهاتف والواي فاي وبروتوكول الطوارئ.</p></div>', unsafe_allow_html=True)
    with c2: st.markdown('<div class="pro-card"><h4>📡 فحص الروابط والصور</h4><p>كشف التصيد الاحتيالي وتحليل لقطات الشاشة بالذكاء الاصطناعي.</p></div>', unsafe_allow_html=True)
    with c3: st.markdown('<div class="pro-card"><h4>🔐 تأمين الحسابات والوعي</h4><p>توليد كلمات مرور قوية وشهادة المواطنة الرقمية.</p></div>', unsafe_allow_html=True)

# --- 2. بوابة التسجيل والدخول المؤمنة ---
elif not st.session_state.logged_in and st.session_state.show_login:
    c_b, c_l, c_t = st.columns((1.5, 1, 1))
    with c_b:
        if st.button("⬅️ الرئيسية" if lang=='ar' else "⬅️ Home", use_container_width=True):
            st.session_state.show_login = False; st.rerun()
    with c_l:
        if st.button("🌐 EN" if lang=='ar' else "🌐 عربي", key="l2", use_container_width=True):
            st.session_state.lang = 'en' if lang=='ar' else 'ar'; st.rerun()
    with c_t:
        if st.button("☀️ نهاري" if st.session_state.dark_mode else "🌙 ليلي", key="t2", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()

    st.markdown('<div class="hero-box"><div class="hero-icon">🔐</div><h2>بوابة المصادقة المؤمنة</h2><p>تشفير SHA-256 + تحقق بشري (CAPTCHA) + سياسة كلمات مرور قوية</p></div>', unsafe_allow_html=True)
    _, c2, _ = st.columns((1, 2.2, 1))
    with c2:
        if st.session_state.login_attempts >= 3:
            st.error("🚨 تم قفل الدخول مؤقتاً بعد 3 محاولات خاطئة لحماية الحساب!")
        else:
            t1, t2 = st.tabs(("🔐 تسجيل الدخول", "📝 إنشاء حساب جديد مؤمن"))
            with t1:
                u = st.text_input("اسم المستخدم", key="lu")
                p = st.text_input("كلمة المرور", type="password", key="lp")
                cap = st.number_input(f"🛡️ التحقق البشري: {st.session_state.cap1} + {st.session_state.cap2} = ؟", step=1, key="cl")
                if st.button("تحقق ودخول", use_container_width=True):
                    if cap != (st.session_state.cap1 + st.session_state.cap2): st.warning("⚠️ إجابة التحقق البشري خاطئة!")
                    else:
                        role = db.login_user(u.strip(), p.strip())
                        if role: st.session_state.logged_in, st.session_state.username, st.session_state.role, st.session_state.login_attempts = True, u.strip(), role, 0; st.rerun()
                        else: st.session_state.login_attempts += 1; st.error(f"❌ بيانات غير صحيحة ({st.session_state.login_attempts}/3)")
            with t2:
                nu = st.text_input("اختر اسم مستخدم", key="ru")
                np = st.text_input("كلمة مرور قوية (8 أحرف + رقم + رمز @#$)", type="password", key="rp")
                if np: st.progress(sum((len(np) >= 8, bool(re.search(r"[0-9]", np)), bool(re.search(r"[!@#$%^&*]", np)))) / 3)
                sq = st.selectbox("سؤال الأمان:", ("ما اسم مدينتك؟", "ما اسم أول مدرسة؟"))
                sa = st.text_input("إجابة سؤال الأمان:", key="sa")
                cap_r = st.number_input(f"🛡️ التحقق البشري: {st.session_state.cap1} + {st.session_state.cap2} = ؟", step=1, key="cr")
                if st.button("إنشاء وتشفير الحساب", use_container_width=True):
                    strong = len(np) >= 8 and re.search(r"[0-9]", np) and re.search(r"[!@#$%^&*]", np)
                    if cap_r != (st.session_state.cap1 + st.session_state.cap2): st.warning("⚠️ إجابة التحقق البشري خاطئة!")
                    elif not strong: st.error("❌ كلمة المرور ضعيفة! أضف 8 أحرف ورقم ورمز خاص (@#$).")
                    elif nu and sa and db.register_user(nu.strip(), np.strip(), sq, sa): st.success("✅ تم إنشاء حسابك! سجل دخولك الآن.")
                    else: st.warning("⚠️ تأكد من البيانات.")
                    # --- 3. مركز العمليات الأمنية ---
else:
    st.markdown('<div class="hero-box"><h2>🛡️ مركز العمليات الأمنية - نظام حارس</h2><p>حماية شاملة للهاتف والحسابات والوعي الرقمي</p></div>', unsafe_allow_html=True)
    cu, cl, ct, co = st.columns((2, 1, 1, 1))
    with cu: st.info(f"👋 **{st.session_state.username}**")
    with cl:
        if st.button("🌐 EN" if lang=='ar' else "🌐 عربي", key="l3", use_container_width=True):
            st.session_state.lang = 'en' if lang=='ar' else 'ar'; st.rerun()
    with ct:
        if st.button("☀️ نهاري" if st.session_state.dark_mode else "🌙 ليلي", key="t3", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()
    with co:
        if st.button("🚪 خروج", use_container_width=True):
            st.session_state.logged_in, st.session_state.show_login = False, False; st.rerun()

    with st.expander("⚙️ إعدادات الذكاء الاصطناعي (مفتاح Gemini AI)"):
        api_key = st.text_input("Gemini API Key", value=DEFAULT_API_KEY, type="password")

    tabs = st.tabs(["📱 حارس الهاتف", "📡 فحص الروابط", "🤖 كاشف النصب والصور", "🔐 كلمات المرور", "🧠 شهادة الوعي"] + (["📊 لوحة المدير"] if st.session_state.role == 'admin' else []))

    with tabs[0]:
        st.subheader("📱 رادار حماية الهاتف الحي والاستجابة الفورية")
        components.html("""<div style="font-family:'Cairo',sans-serif;direction:rtl;background:#0f172a;color:#00f2fe;padding:12px;border-radius:12px;border:1px solid #00f2fe;"><div id="t">جاري فحص اتصال الجهاز...</div></div><script>const n=navigator,c=n.connection||{};document.getElementById("t").innerHTML=`<b>• حالة الشبكة:</b> ${n.onLine?"متصل 🟢":"غير متصل 🔴"} | <b>• التشفير:</b> ${location.protocol==="https:"?"مشفر HTTPS ✅":"محلي ⚠️"} | <b>• السرعة:</b> ${(c.effectiveType||"4G").toUpperCase()}`;</script>""", height=75)
        wifi = st.selectbox("نوع الشبكة:", ("بيانات الهاتف (4G/5G)", "واي فاي منزلي مشفر", "واي فاي عام مفتوح"))
        perms = st.multiselect("صلاحيات مشبوهة لاحظتها:", ("قراءة رسائل SMS", "إمكانية الوصول (Accessibility)", "تثبيت تطبيقات خارجية (APK)"))
        if st.button("🛡️ فحص أمان الهاتف"):
            sc = min(15 + (35 if "عام" in wifi else 0) + len(perms)*25, 98)
            risk, msg = ("مرتفع", "🚨 هاتفك في خطر! احذف التطبيقات المشبوهة فوراً.") if sc >= 65 else (("متوسط", "⚠️ توجد تنبيهات أمنية.") if sc >= 40 else ("منخفض", "✅ هاتفك آمن."))
            c1, c2 = st.columns((1.2, 1))
            with c1: (st.error(msg) if risk=="مرتفع" else st.success(msg)); st.audio(tts_audio(msg), format="audio/mp3")
            with c2: draw_gauge(sc)
            db.log_scan(st.session_state.username, "فحص الهاتف", wifi, msg, risk)
        with st.expander("🚨 بروتوكول الطوارئ (SOS) عند الاختراق"):
            st.error("1️⃣ فعّل وضع الطيران فوراً. 2️⃣ احذف التطبيقات الغريبة. 3️⃣ اطلب كود `##002#` لإلغاء تحويل المكالمات. 4️⃣ غيّر كلمات المرور. 5️⃣ اتصل بمباحث الإنترنت **108**.")

    with tabs[1]:
        st.subheader("📡 الفحص السيبراني للروابط")
        url = st.text_input("الصق الرابط هنا:")
        if st.button("بدء الفحص"):
            if url:
                sc = min(10 + (45 if not url.startswith("https://") else 0) + (35 if "@" in url else 0) + (35 if any(w in url.lower() for w in ("free","win","prize","bank","login","bit.ly","هدية","اربح")) else 0), 98)
                risk, msg = ("مرتفع", "🚨 خطر شديد! رابط تصيد احتيالي.") if sc >= 70 else (("متوسط", "⚠️ رابط مشبوه.") if sc >= 40 else ("منخفض", "✅ الرابط مشفر وآمن."))
                c1, c2 = st.columns((1.2, 1))
                with c1: (st.error(msg) if risk=="مرتفع" else st.success(msg)); st.audio(tts_audio(msg), format="audio/mp3")
                with c2: draw_gauge(sc)
                db.log_scan(st.session_state.username, "فحص رابط", url, msg, risk)

    with tabs[2]:
        st.subheader("🤖 كاشف النصب ولقطات الشاشة (AI)")
        mode = st.radio("اختر الطريقة:", ("📝 نص رسالة", "📸 صورة محادثة"), horizontal=True)
        if mode == "📝 نص رسالة":
            txt_in = st.text_area("انسخ الرسالة المشبوهة:")
            if st.button("تحليل النص"):
                if txt_in:
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(f"خبير أمن سيبراني: حلل هذا النص بالعربية: {txt_in}").text
                            risk, sc = "تحليل ذكي", 85
                        except Exception as e:
                            res, risk, sc = f"⚠️ Error: {e}", "خطأ", 50
                    else:
                        is_scam = any(w in txt_in.lower() for w in ("كود", "otp", "مبروك", "جائزة", "البريد", "فودافون كاش", "انستا باي"))
                        risk, sc, res = ("مرتفع", 92, "🚨 محاولة نصب واضحة! لا تشارك أي أكواد.") if is_scam else ("منخفض", 15, "✅ النص يبدو آمناً.")
                    c1, c2 = st.columns((1.3, 1))
                    with c1:
                        st.info(res)
                        st.audio(tts_audio(res), format="audio/mp3")
                    with c2:
                        draw_gauge(sc)
                    db.log_scan(st.session_state.username, "فحص رسالة", txt_in, res, risk)
        else:
            img_f = st.file_uploader("ارفع الصورة:", type=("png", "jpg", "jpeg"))
            if img_f:
                img = Image.open(img_f)
                st.image(img, width=250)
                if st.button("تحليل الصورة"):
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(["هل هذه الصورة محاولة نصب؟ اشرح بالعربية.", img]).text
                            risk, sc = "فحص صورة", 85
                        except Exception as e:
                            res, risk, sc = f"⚠️ Error: {e}", "خطأ", 50
                    else:
                        res, risk, sc = "⚠️ أدخل مفتاح Gemini AI بالأعلى لتفعيل تحليل الصور.", "تنبيه", 50
                    c1, c2 = st.columns((1.3, 1))
                    with c1:
                        st.info(res)
                        st.audio(tts_audio(res), format="audio/mp3")
                    with c2:
                        draw_gauge(sc)
                    db.log_scan(st.session_state.username, "فحص صورة", img_f.name, res, risk)

    with tabs[3]:
        st.subheader("🔐 فاحص ومولّد كلمات المرور")
        pw = st.text_input("اختبر كلمة مرور:", type="password")
        if pw:
            s = sum((len(pw) >= 8, bool(re.search(r"[A-Z]", pw)), bool(re.search(r"[0-9]", pw)), bool(re.search(r"[!@#$%^&*]", pw))))
            st.progress(s / 4)
            st.write("💪 قوية جداً" if s == 4 else "⚠️ ضعيفة/متوسطة")
        if st.button("⚡ توليد كلمة مرور قوية"):
            st.code("".join(random.choice(string.ascii_letters + string.digits + "@#$%&*!") for _ in range(14)), language="text")

    with tabs[4]:
        st.subheader("🧠 اختبار الوعي وشهادة المواطنة الرقمية")
        q1 = st.radio("طلب شخص يدعي أنه موظف بنك كود OTP:", ("أعطيه الكود", "أغلق المكالمة ولا أشاركه"))
        if st.button("إصدار الشهادة"):
            if q1.startswith("أغلق"):
                st.balloons()
                st.markdown(f'<div class="hero-box"><h3>🎖️ شهادة مواطن رقمي آمن</h3><p>تُمنح إلى: <b>{st.session_state.username}</b></p></div>', unsafe_allow_html=True)

    if st.session_state.role == 'admin':
        with tabs[5]:
            st.subheader("📊 لوحة المدير (Admin SOC)")
            conn = sqlite3.connect('hares.db')
            df = pd.read_sql_query("SELECT * FROM scan_logs", conn)
            conn.close()
            if not df.empty:
                st.plotly_chart(px.pie(df, names='risk_level', hole=0.4, template=tpl, title="مستويات الخطورة"), use_container_width=True)
                st.dataframe(df, use_container_width=True)
                st.download_button("📥 تحميل التقرير (CSV)", data=df.to_csv(index=False).encode('utf-8-sig'), file_name="hares_report.csv", mime="text/csv")
