import streamlit as st
import streamlit.components.v1 as components
import sqlite3, io, re, random, string, time, os
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from PIL import Image
from gtts import gTTS
import google.generativeai as genai
import database as db

st.set_page_config(page_title="حارس - أمانك على الإنترنت", page_icon="poster.png", layout="wide")

for k, v in [('logged_in', False), ('username', ''), ('role', ''), ('show_login', False), ('login_attempts', 0), ('lang', 'ar'), ('dark_mode', True), ('splash_done', False), ('otp_stage', False), ('otp_code', ''), ('pending_user', ''), ('pending_role', ''), ('remember_me', False)]:
    if k not in st.session_state: st.session_state[k] = v

if not st.session_state.logged_in and "user" in st.query_params:
    saved_u = st.query_params["user"]
    conn = sqlite3.connect('hares.db'); c = conn.cursor()
    c.execute("SELECT role FROM users_v2 WHERE username=?", (saved_u,))
    r = c.fetchone(); conn.close()
    if r:
        st.session_state.logged_in, st.session_state.username, st.session_state.role, st.session_state.splash_done = True, saved_u, r[0], True

if 'cap1' not in st.session_state:
    st.session_state.cap1, st.session_state.cap2 = random.randint(2, 7), random.randint(1, 6)

lang = st.session_state.lang
DEFAULT_API_KEY = ""

if not st.session_state.splash_done:
    if os.path.exists("poster.png"):
        _, c_sp, _ = st.columns((1.5, 1, 1.5))
        with c_sp: st.image("poster.png", use_container_width=True)
    time.sleep(5)
    st.session_state.splash_done = True
    st.rerun()

if st.session_state.dark_mode:
    bg, grid, txt, inp, card, alrt, brd = "#060b16", "rgba(0,242,254,0.08)", "#f8fafc", "#111827", "rgba(17,24,39,0.92)", "#1e293b", "#00f2fe"
    grad, tpl = "linear-gradient(135deg, #091e3a 0%, #0284c7 100%)", "plotly_dark"
else:
    bg, grid, txt, inp, card, alrt, brd = "#f4f7fb", "rgba(37,99,235,0.07)", "#0f172a", "#ffffff", "#ffffff", "#dbeafe", "#2563eb"
    grad, tpl = "linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%)", "plotly_white"

st.markdown(f"""<style>
@import url('https://googleapis.com');
@keyframes moveGrid {{ 0% {{ background-position: 0 0; }} 100% {{ background-position: 60px 60px; }} }}
@keyframes pulse {{ 0%, 100% {{ transform: scale(1); }} 50% {{ transform: scale(1.08); }} }}
.stApp {{ background-color: {bg} !important; background-image: linear-gradient({grid} 1.5px, transparent 1.5px), linear-gradient(90deg, {grid} 1.5px, transparent 1.5px) !important; background-size: 60px 60px !important; animation: moveGrid 6s linear infinite !important; color: {txt} !important; font-family: 'Cairo', sans-serif !important; direction: {'rtl' if lang=='ar' else 'ltr'}; text-align: {'right' if lang=='ar' else 'left'}; }}
section[data-testid="stSidebar"], button[data-testid="collapsedControl"] {{ display: none !important; }}
p, label, span, div, li {{ color: {txt} !important; font-family: 'Cairo', sans-serif !important; font-size: 16px !important; }}
h1, h2, h3, h4 {{ color: {txt} !important; font-weight: 800 !important; }}
.hero-box {{ background: {grad} !important; padding: 26px; border-radius: 20px; text-align: center; margin-bottom: 20px; border: 1px solid {brd}; }}
.hero-box h1, .hero-box h2, .hero-box h3, .hero-box p, .hero-box span {{ color: #ffffff !important; text-align: center !important; }}
.hero-icon {{ display: inline-block; font-size: 2.8rem; animation: pulse 2.5s infinite; }}
.pro-card {{ background: {card} !important; border: 1px solid {brd}; border-top: 4px solid {brd}; padding: 18px; border-radius: 15px; margin-bottom: 14px; }}
/* توحيد ألوان جميع الخانات والقوائم المنسدلة وإخفاء الزر المقطوع تماماً */
div[data-baseweb="input"], div[data-baseweb="base-input"], div[data-baseweb="select"] > div {{ background-color: {inp} !important; color: {txt} !important; border: 2px solid {brd} !important; border-radius: 12px !important; }}
input, textarea {{ background-color: {inp} !important; color: {txt} !important; }}
div[data-baseweb="input"] button {{ display: none !important; }}
input::-ms-reveal, input::-ms-clear, input::-webkit-contacts-auto-fill-button, input::-webkit-credentials-auto-fill-button {{ display: none !important; visibility: hidden !important; }}
[data-testid="stTextInput"] button {{ display: none !important; }}
ul[data-baseweb="menu"], li[role="option"] {{ background-color: {inp} !important; color: {txt} !important; }}

div[data-testid="stAlert"] {{ background-color: {alrt} !important; border: 1px solid {brd} !important; border-radius: 12px !important; }}
div[data-testid="stAlert"] * {{ color: {txt} !important; }}
.stButton>button {{ background: linear-gradient(90deg, #00f2fe 0%, #4facfe 100%) !important; color: #040711 !important; border-radius: 12px !important; font-weight: 800 !important; border: none !important; padding: 10px 20px !important; }}
.stButton>button p {{ color: #040711 !important; font-weight: 800 !important; }}
.admin-black-box {{ background-color: #050811 !important; border: 2px solid #00f2fe; border-radius: 18px; padding: 20px; margin-bottom: 18px; }}
.admin-black-box h3, .admin-black-box p {{ color: #ffffff !important; }}
</style>""", unsafe_allow_html=True)
def draw_gauge(score):
    bar_col = "#00ff87" if score < 35 else ("#ffbe0b" if score < 70 else "#ff2a85")
    fig = go.Figure(go.Indicator(mode="gauge+number", value=score,
        title={'text': "🛡️ نسبة الخطورة (%)" if lang=='ar' else "Risk Level (%)", 'font': {'size': 18, 'family': 'Cairo'}},
        gauge={'axis': {'range': (0, 100)}, 'bar': {'color': bar_col, 'thickness': 0.35}, 'borderwidth': 2, 'bordercolor': "#00f2fe",
               'steps': [{'range': (0, 35), 'color': "rgba(0,255,135,0.25)"}, {'range': (35, 70), 'color': "rgba(255,190,11,0.3)"}, {'range': (70, 100), 'color': "rgba(255,42,133,0.35)"}]}))
    fig.update_layout(height=250, margin=dict(l=15, r=15, t=45, b=15), template=tpl, paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

def tts_audio(text):
    tts = gTTS(text=re.sub(r'[*#🚨✅⚠️•-]', '', text), lang='ar' if lang=='ar' else 'en')
    fp = io.BytesIO(); tts.write_to_fp(fp); fp.seek(0)
    return fp

# --- 1. الواجهة الرئيسية المبسطة ---
if not st.session_state.logged_in and not st.session_state.show_login:
    _, c_lang, c_theme = st.columns((2.5, 1, 1))
    with c_lang:
        if st.button("🌐 English" if lang=='ar' else "🌐 العربية", key="l1", use_container_width=True): st.session_state.lang = 'en' if lang=='ar' else 'ar'; st.rerun()
    with c_theme:
        if st.button("☀️ إضاءة بيضاء" if st.session_state.dark_mode else "🌙 إضاءة سوداء", key="t1", use_container_width=True): st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()

    st.markdown('<div class="hero-box"><div class="hero-icon">🛡️</div><h1>أهلاً بك في منصة حارس</h1><h3>درعك الذكي لحماية موبايلك وحساباتك من النصب والاختراق</h3><p>افحص أي رابط أو رسالة مشبوهة قبل ما تضغط عليها، واحمِ نفسك وأسرتك بضغطة زر.</p></div>' if lang=='ar' else '<div class="hero-box"><div class="hero-icon">🛡️</div><h1>Welcome to Hares AI</h1><h3>Your Smart Shield Against Scams & Hacking</h3><p>Check suspicious links and messages with one click.</p></div>', unsafe_allow_html=True)
    _, col_cta, _ = st.columns((1, 2, 1))
    with col_cta:
        if st.button("🚀 ابدأ الآن (تسجيل الدخول / حساب جديد)" if lang=='ar' else "🚀 Start Now (Login / Sign Up)", use_container_width=True):
            st.session_state.show_login = True; st.rerun()

    c1, c2, c3 = st.columns(3)
    with c1: st.markdown('<div class="pro-card"><h4>📱 تأمين الموبايل</h4><p>اطمئن على شبكة الواي فاي وصلاحيات التطبيقات على هاتفك.</p></div>', unsafe_allow_html=True)
    with c2: st.markdown('<div class="pro-card"><h4>📡 فحص الروابط الخطيرة</h4><p>اعرف لو الرابط آمن ولا فخ لسرقة حساباتك قبل ما تفتحه.</p></div>', unsafe_allow_html=True)
    with c3: st.markdown('<div class="pro-card"><h4>🤖 كشف رسائل النصب</h4><p>ابعت نص الرسالة أو صورتها وهنقولك فوراً لو كانت خدعة.</p></div>', unsafe_allow_html=True)

# --- 2. شاشة الدخول البسيطة والمؤمنة ---
elif not st.session_state.logged_in and st.session_state.show_login:
    c_b, c_l, c_t = st.columns((1.5, 1, 1))
    with c_b:
        if st.button("⬅️ رجوع" if lang=='ar' else "⬅️ Back", use_container_width=True): st.session_state.show_login, st.session_state.otp_stage = False, False; st.rerun()
    with c_l:
        if st.button("🌐 EN" if lang=='ar' else "🌐 عربي", key="l2", use_container_width=True): st.session_state.lang = 'en' if lang=='ar' else 'ar'; st.rerun()
    with c_t:
        if st.button("☀️ أبيض" if st.session_state.dark_mode else "🌙 أسود", key="t2", use_container_width=True): st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()

    st.markdown('<div class="hero-box"><div class="hero-icon">🔐</div><h2>سجّل دخولك بأمان في حارس</h2><p>خطوات بسيطة وسريعة لحماية حسابك</p></div>' if lang=='ar' else '<div class="hero-box"><div class="hero-icon">🔐</div><h2>Safe Login to Hares</h2><p>Quick & secure access to your account</p></div>', unsafe_allow_html=True)
    _, c2, _ = st.columns((1, 2.2, 1))
    with c2:
        if st.session_state.otp_stage:
            st.success(f"📩 **كود التأكيد وصل!** اكتب الكود ده عشان تدخل حسابك: **{st.session_state.otp_code}**")
            otp_in = st.text_input("اكتب كود التأكيد (6 أرقام):", max_chars=6)
            if st.button("✅ تأكيد ودخول", use_container_width=True):
                if otp_in.strip() == st.session_state.otp_code:
                    st.session_state.logged_in, st.session_state.username, st.session_state.role, st.session_state.otp_stage = True, st.session_state.pending_user, st.session_state.pending_role, False
                    if st.session_state.remember_me: st.query_params["user"] = st.session_state.username
                    st.rerun()
                else: st.error("❌ الكود غلط، جرب تاني!")
        elif st.session_state.login_attempts >= 3:
            st.error("🚨 تم إيقاف الدخول مؤقتاً لحماية حسابك بعد 3 محاولات غلط!")
        else:
            t1, t2 = st.tabs(("🔐 دخول لحسابي", "📝 عمل حساب جديد"))
            with t1:
                u = st.text_input("اكتب اسمك أو إيميلك", key="lu")
                show_p1 = st.checkbox("👁️ إظهار كلمة السر", key="sp1")
                p = st.text_input("كلمة السر", type="default" if show_p1 else "password", key="lp")
                rem = st.checkbox("📱 افتح حسابي تلقائياً على الموبايل المرة الجاية", value=True)
                cap = st.number_input(f"للتأكيد، اجمع: {st.session_state.cap1} + {st.session_state.cap2} = ؟", step=1, key="cl")
                if st.button("دخول الآن", use_container_width=True):
                    if cap != (st.session_state.cap1 + st.session_state.cap2): st.warning("⚠️ ناتج الجمع غلط، جرب تاني!")
                    else:
                        role = db.login_user(u.strip(), p.strip())
                        if role:
                            st.session_state.pending_user, st.session_state.pending_role, st.session_state.remember_me = u.strip(), role, rem
                            st.session_state.otp_code, st.session_state.otp_stage, st.session_state.login_attempts = str(random.randint(100000, 999999)), True, 0
                            st.rerun()
                        else: st.session_state.login_attempts += 1; st.error(f"❌ الاسم أو كلمة السر غلط ({st.session_state.login_attempts}/3)")
            with t2:
                nu = st.text_input("اكتب اسمك أو إيميلك", key="ru")
                show_p2 = st.checkbox("👁️ إظهار كلمة السر الجديدة", key="sp2")
                np = st.text_input("اختار كلمة سر قوية (8 حروف + رقم + رمز مثل @ أو #)", type="default" if show_p2 else "password", key="rp")
                if np: st.progress(sum((len(np) >= 8, bool(re.search(r"[0-9]", np)), bool(re.search(r"[!@#$%^&*]", np)))) / 3)
                sq = st.selectbox("اختار سؤال أمان (لو نسيت كلمة السر):", ("ما اسم مدينتك المفضلة؟", "ما اسم أول مدرسة ليك؟"))
                sa = st.text_input("إجابتك على سؤال الأمان:", key="sa")
                cap_r = st.number_input(f"للتأكيد، اجمع: {st.session_state.cap1} + {st.session_state.cap2} = ؟", step=1, key="cr")
                if st.button("عمل الحساب الآن", use_container_width=True):
                    strong = len(np) >= 8 and re.search(r"[0-9]", np) and re.search(r"[!@#$%^&*]", np)
                    if cap_r != (st.session_state.cap1 + st.session_state.cap2): st.warning("⚠️ ناتج الجمع غلط!")
                    elif not strong: st.error("❌ كلمة السر ضعيفة! لازم تكون 8 حروف على الأقل وفيها رقم ورمز مثل (@ أو #).")
                    elif nu and sa and db.register_user(nu.strip(), np.strip(), sq, sa): st.success("✅ مبروك! حسابك اتعمل بنجاح، ادخل من تبويب (دخول لحسابي).")
                    else: st.warning("⚠️ اكتب كل البيانات أو جرب اسم تاني.")
else:
    st.markdown('<div class="hero-box"><h2>🛡️ لوحة الحماية الذكية - حارس</h2><p>اختار الخدمة اللي محتاجها عشان تطمئن على أمانك</p></div>', unsafe_allow_html=True)
    cu, cl, ct, co = st.columns((2, 1, 1, 1))
    with cu: st.info(f"👋 أهلاً يا **{st.session_state.username}**")
    with cl:
        if st.button("🌐 EN" if lang=='ar' else "🌐 عربي", key="l3", use_container_width=True): st.session_state.lang = 'en' if lang=='ar' else 'ar'; st.rerun()
    with ct:
        if st.button("☀️ أبيض" if st.session_state.dark_mode else "🌙 أسود", key="t3", use_container_width=True): st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()
    with co:
        if st.button("🚪 خروج", use_container_width=True):
            st.session_state.logged_in, st.session_state.show_login = False, False
            st.query_params.clear(); st.rerun()

    with st.expander("⚙️ إعدادات الذكاء الاصطناعي (مفتاح Gemini AI)"):
        api_key = st.text_input("مفتاح Gemini AI", value=DEFAULT_API_KEY, type="password")

    tabs = st.tabs(["📡 فحص الروابط", "📱 أمان الموبايل", "🤖 كشف النصب والصور", "🔐 كلمة السر", "🧠 اختبار وشهادة"] + (["📊 لوحة المدير (Admin SOC)"] if st.session_state.role == 'admin' else []))

    with tabs[0]:
        st.subheader("📡 افحص أي رابط قبل ما تفتحه")
        url = st.text_input("حط الرابط هنا:")
        if st.button("افحص الرابط دلوقتي"):
            if url:
                is_bad = (not url.startswith("https://")) or ("@" in url) or any(w in url.lower() for w in ("free","win","prize","bank","login","bit.ly","هدية","اربح","تحديث"))
                count, rep_status = db.track_and_report_url(url.strip(), is_bad)
                sc = min((75 if is_bad else 15) + (count * 8 if is_bad else 0), 99)
                risk = "مرتفع" if sc >= 70 else ("متوسط" if sc >= 40 else "منخفض")
                msg = "🚨 احذر! الرابط ده خطير ومنتشر — تم عمل بلاغ تلقائي عنه!" if risk == "مرتفع" else "✅ الرابط ده آمن وتقدر تفتحه مطمئن."
                c1, c2 = st.columns((1.2, 1))
                with c1:
                    (st.error(msg) if risk == "مرتفع" else st.success(msg))
                    st.info(f"📊 **مدى انتشار الرابط:** اتفحص **{count} مرة** على المنصة | **الحالة:** {rep_status}")
                    if is_bad and count >= 2: st.error("📢 **بلاغ تلقائي:** تم حظر الرابط وإرسال بلاغ فوري لإدارة المنصة!")
                    st.audio(tts_audio(msg), format="audio/mp3")
                with c2: draw_gauge(sc)
                db.log_scan(st.session_state.username, "فحص رابط", url, f"{msg} (انتشار: {count})", risk)

    with tabs[1]:
        st.subheader("📱 اطمئن على أمان موبايلك")
        components.html("""<div style="font-family:'Cairo',sans-serif;direction:rtl;background:#0f172a;color:#00f2fe;padding:12px;border-radius:12px;border:1px solid #00f2fe;"><div id="t">جاري فحص اتصال جهازك...</div></div><script>const n=navigator,c=n.connection||{};document.getElementById("t").innerHTML=`<b>• الإنترنت:</b> ${n.onLine?"متصل 🟢":"غير متصل 🔴"} | <b>• التشفير:</b> ${location.protocol==="https:"?"آمن ومشفر ✅":"محلي ⚠️"} | <b>• السرعة:</b> ${(c.effectiveType||"4G").toUpperCase()}`;</script>""", height=75)
        wifi = st.selectbox("متصل بإيه دلوقتي؟", ("باقة الموبايل (4G/5G)", "واي فاي البيت", "واي فاي عام (كافيه أو مول)"))
        perms = st.multiselect("هل في تطبيقات غريبة طلبت منك الحاجات دي؟", ("قراءة الرسايل (SMS)", "التحكم في الشاشة", "تثبيت برامج من برا المتجر"))
        if st.button("🛡️ افحص موبايلي"):
            sc = min(15 + (35 if "عام" in wifi else 0) + len(perms)*25, 98)
            risk, msg = ("مرتفع", "🚨 خلي بالك! موبايلك في خطر، امسح التطبيقات الغريبة فوراً.") if sc >= 65 else (("متوسط", "⚠️ في شوية تنبيهات، بلاش تفتح حسابات بنكية على واي فاي عام.") if sc >= 40 else ("منخفض", "✅ موبايلك واتصالك في أمان تام."))
            c1, c2 = st.columns((1.2, 1))
            with c1: (st.error(msg) if risk=="مرتفع" else st.success(msg)); st.audio(tts_audio(msg), format="audio/mp3")
            with c2: draw_gauge(sc)
            db.log_scan(st.session_state.username, "فحص الهاتف", wifi, msg, risk)

    with tabs[2]:
        st.subheader("🤖 اكشف رسائل النصب بالكلام أو بالصورة")
        mode = st.radio("عايز تفحص إيه؟", ("📝 نص رسالة", "📸 صورة محادثة (سكرين شوت)"), horizontal=True)
        if mode == "📝 نص رسالة":
            txt_in = st.text_area("انسخ الرسالة اللي وصلتك هنا:")
            if st.button("افحص الرسالة"):
                if txt_in:
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(f"اشرح بالعامية المصرية البسيطة هل الرسالة دي نصب ولا حقيقية: {txt_in}").text
                            risk, sc = "تحليل ذكي", 85
                        except Exception as e: res, risk, sc = f"⚠️ خطأ: {e}", "خطأ", 50
                    else:
                        is_scam = any(w in txt_in.lower() for w in ("كود","otp","مبروك","جائزة","البريد","فودافون كاش","انستا باي"))
                        risk, sc, res = ("مرتفع", 92, "🚨 دي رسالة نصب! اوعى تبعت أي كود أو بيانات لحد.") if is_scam else ("منخفض", 15, "✅ الرسالة شكلها طبيعي وآمن.")
                    c1, c2 = st.columns((1.3, 1))
                    with c1: st.info(res); st.audio(tts_audio(res), format="audio/mp3")
                    with c2: draw_gauge(sc)
                    db.log_scan(st.session_state.username, "فحص رسالة", txt_in, res, risk)
        else:
            img_f = st.file_uploader("ارفع صورة المحادثة:", type=("png", "jpg", "jpeg"))
            if img_f:
                img = Image.open(img_f); st.image(img, width=250)
                if st.button("افحص الصورة"):
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(["اقرأ الصورة وقول بالعامية المصرية البسيطة هل دي محاولة نصب ولا لأ؟", img]).text
                            risk, sc = "فحص صورة", 85
                        except Exception as e: res, risk, sc = f"⚠️ خطأ: {e}", "خطأ", 50
                    else: res, risk, sc = "⚠️ حط مفتاح Gemini AI في الإعدادات فوق عشان نقدر نقرأ الصور.", "تنبيه", 50
                    c1, c2 = st.columns((1.3, 1))
                    with c1: st.info(res); st.audio(tts_audio(res), format="audio/mp3")
                    with c2: draw_gauge(sc)
                    db.log_scan(st.session_state.username, "فحص صورة", img_f.name, res, risk)

    with tabs[3]:
        st.subheader("🔐 اختبر كلمة سرك أو اعمل كلمة سر قوية")
        pw = st.text_input("اكتب كلمة سر عشان نختبرها:", type="password")
        if pw:
            s = sum((len(pw)>=8, bool(re.search(r"[A-Z]",pw)), bool(re.search(r"[0-9]",pw)), bool(re.search(r"[!@#$%^&*]",pw))))
            st.progress(s/4); st.write("💪 كلمة سر قوية جداً!" if s==4 else "⚠️ ضعيفة، زود حروف وأرقام ورموز.")
        if st.button("⚡ اعملي كلمة سر قوية جاهزة"): st.code("".join(random.choice(string.ascii_letters + string.digits + "@#$%&*!") for _ in range(14)))

    with tabs[4]:
        st.subheader("🧠 اختبار بسيط عشان تاخد شهادة حارس")
        q1 = st.radio("لو حد كلمك وقالك إنه من البنك وعايز كود التفعيل (OTP)، تعمل إيه؟", ("أديله الكود فوراً", "أقفل السكة وماديش الكود لأي حد"))
        if st.button("طلع الشهادة"):
            if q1.startswith("أقفل"):
                st.balloons()
                st.markdown(f'<div class="admin-black-box"><h3>🎖️ شهادة مواطن رقمي آمن</h3><p>تُمنح إلى: <b>{st.session_state.username}</b></p></div>', unsafe_allow_html=True)

    if st.session_state.role == 'admin':
        with tabs[5]:
            st.markdown('<div class="admin-black-box"><h3>📊 لوحة المدير (Admin SOC - الوضع الداكن الثابت)</h3><p>متابعة كل الفحوصات والروابط المنتشرة والبلاغات التلقائية</p></div>', unsafe_allow_html=True)
            conn = sqlite3.connect('hares.db')
            df = pd.read_sql_query("SELECT * FROM scan_logs", conn)
            df_rep = pd.read_sql_query("SELECT * FROM reported_links ORDER BY report_count DESC", conn)
            conn.close()
            if not df.empty:
                m1, m2, m3 = st.columns(3)
                m1.metric("كل الفحوصات", len(df))
                m2.metric("الروابط المبلّغ عنها", len(df_rep))
                m3.metric("حالات الخطر الشديد", len(df[df['risk_level'] == 'مرتفع']))
                c_g1, c_g2 = st.columns(2)
                with c_g1:
                    fig_pie = px.pie(df, names='risk_level', hole=0.55, template="plotly_dark", title="نسب الخطورة", color_discrete_sequence=["#ff2a85", "#00f2fe", "#00ff87", "#ffbe0b"])
                    fig_pie.update_layout(paper_bgcolor="#050811", plot_bgcolor="#050811")
                    st.plotly_chart(fig_pie, use_container_width=True)
                with c_g2:
                    fig_bar = px.bar(df['scan_type'].value_counts(), template="plotly_dark", title="أكثر الخدمات استخداماً", color_discrete_sequence=["#00f2fe"])
                    fig_bar.update_layout(paper_bgcolor="#050811", plot_bgcolor="#050811")
                    st.plotly_chart(fig_bar, use_container_width=True)
                if not df_rep.empty:
                    st.markdown("#### 🚨 الروابط الخطيرة المنتشرة والبلاغات التلقائية")
                    st.dataframe(df_rep, use_container_width=True)
                st.markdown("#### 🗂️ سجل العمليات الكامل")
                st.dataframe(df, use_container_width=True)
                st.download_button("📥 تحميل التقرير (CSV)", data=df.to_csv(index=False).encode('utf-8-sig'), file_name="hares_soc_report.csv", mime="text/csv")
