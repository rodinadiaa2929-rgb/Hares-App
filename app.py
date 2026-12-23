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

st.set_page_config(page_title="Hares AI - حارس", page_icon="poster.png", layout="wide")

for k, v in [('logged_in', False), ('username', ''), ('role', ''), ('show_login', False), ('login_attempts', 0), ('lang', 'ar'), ('dark_mode', True), ('splash_done', False), ('otp_stage', False), ('otp_code', ''), ('pending_user', ''), ('pending_role', ''), ('remember_me', False)]:
    if k not in st.session_state: st.session_state[k] = v

# استعادة الجلسة تلقائياً على الهاتف إذا كان خيار "تذكرني" مفعلاً
if not st.session_state.logged_in and "user" in st.query_params:
    saved_u = st.query_params["user"]
    conn = sqlite3.connect('hares.db'); c = conn.cursor()
    c.execute("SELECT role FROM users_v2 WHERE username=?", (saved_u,))
    r = c.fetchone(); conn.close()
    if r:
        st.session_state.logged_in, st.session_state.username, st.session_state.role, st.session_state.splash_done = True, saved_u, r[0], True

if 'cap1' not in st.session_state:
    st.session_state.cap1, st.session_state.cap2 = random.randint(2, 9), random.randint(1, 8)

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
    bg, grid, txt, inp, card, alrt, brd = "#040711", "rgba(0,242,254,0.09)", "#f8fafc", "#0f172a", "rgba(15,23,42,0.92)", "#1e293b", "#00f2fe"
    grad, tpl = "linear-gradient(135deg, #020617 0%, #0f172a 40%, #0284c7 100%)", "plotly_dark"
else:
    bg, grid, txt, inp, card, alrt, brd = "#f1f5f9", "rgba(37,99,235,0.08)", "#0f172a", "#ffffff", "#ffffff", "#dbeafe", "#2563eb"
    grad, tpl = "linear-gradient(135deg, #1e3a8a 0%, #2563eb 50%, #0ea5e9 100%)", "plotly_white"

st.markdown(f"""<style>
@import url('https://googleapis.com');
@keyframes moveGrid {{ 0% {{ background-position: 0 0; }} 100% {{ background-position: 60px 60px; }} }}
@keyframes pulse {{ 0%, 100% {{ transform: scale(1); }} 50% {{ transform: scale(1.1); }} }}
.stApp {{ background-color: {bg} !important; background-image: linear-gradient({grid} 1.5px, transparent 1.5px), linear-gradient(90deg, {grid} 1.5px, transparent 1.5px) !important; background-size: 60px 60px !important; animation: moveGrid 5s linear infinite !important; color: {txt} !important; font-family: 'Cairo', sans-serif !important; direction: {'rtl' if lang=='ar' else 'ltr'}; text-align: {'right' if lang=='ar' else 'left'}; }}
section[data-testid="stSidebar"], button[data-testid="collapsedControl"] {{ display: none !important; }}
p, label, span, div, li {{ color: {txt} !important; font-family: 'Cairo', sans-serif !important; }}
h1, h2, h3, h4 {{ color: {txt} !important; font-weight: 900 !important; }}
.hero-box {{ background: {grad} !important; padding: 28px; border-radius: 22px; text-align: center; margin-bottom: 22px; border: 1px solid {brd}; }}
.hero-box h1, .hero-box h2, .hero-box h3, .hero-box p, .hero-box span {{ color: #ffffff !important; text-align: center !important; }}
.hero-icon {{ display: inline-block; font-size: 3rem; animation: pulse 2.5s infinite; }}
.pro-card {{ background: {card} !important; border: 1px solid {brd}; border-top: 4px solid {brd}; padding: 18px; border-radius: 16px; margin-bottom: 14px; }}
div[data-baseweb="input"], div[data-baseweb="base-input"] {{ background-color: {inp} !important; border-radius: 12px !important; }}
input, textarea {{ background-color: {inp} !important; color: {txt} !important; border: 2px solid {brd} !important; border-radius: 12px !important; }}
/* إخفاء كلمة visibility المتداخلة مع أيقونة العين */
div[data-baseweb="input"] button {{ background: transparent !important; border: none !important; box-shadow: none !important; width: 38px !important; overflow: hidden !important; position: relative !important; color: transparent !important; }}
div[data-baseweb="input"] button::after {{ content: "👁️"; font-size: 18px; position: absolute; left: 8px; top: 50%; transform: translateY(-50%); color: {txt} !important; }}
div[data-baseweb="input"] svg {{ display: none !important; }}
div[data-testid="stAlert"] {{ background-color: {alrt} !important; border: 1px solid {brd} !important; border-radius: 12px !important; }}
div[data-testid="stAlert"] * {{ color: {txt} !important; }}
.stButton>button {{ background: linear-gradient(90deg, #00f2fe 0%, #4facfe 100%) !important; color: #040711 !important; border-radius: 12px !important; font-weight: 900 !important; border: none !important; }}
.stButton>button p {{ color: #040711 !important; font-weight: 900 !important; }}
.admin-black-box {{ background-color: #050811 !important; border: 2px solid #00f2fe; border-radius: 18px; padding: 20px; margin-bottom: 18px; }}
.admin-black-box h3, .admin-black-box p {{ color: #ffffff !important; }}
</style>""", unsafe_allow_html=True)

def draw_gauge(score):
    bar_col = "#00ff87" if score < 35 else ("#ffbe0b" if score < 70 else "#ff2a85")
    fig = go.Figure(go.Indicator(mode="gauge+number+delta", value=score, delta={'reference': 50, 'increasing': {'color': "#ff2a85"}, 'decreasing': {'color': "#00ff87"}},
        title={'text': "🛡️ مؤشر الخطورة والانتشار (%)", 'font': {'size': 18, 'family': 'Cairo'}},
        gauge={'axis': {'range': (0, 100)}, 'bar': {'color': bar_col, 'thickness': 0.35}, 'borderwidth': 2, 'bordercolor': "#00f2fe",
               'steps': [{'range': (0, 25), 'color': "rgba(0,255,135,0.25)"}, {'range': (25, 50), 'color': "rgba(0,242,254,0.25)"}, {'range': (50, 75), 'color': "rgba(255,190,11,0.3)"}, {'range': (75, 100), 'color': "rgba(255,42,133,0.35)"}]}))
    fig.update_layout(height=260, margin=dict(l=15, r=15, t=45, b=15), template=tpl, paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

def tts_audio(text):
    tts = gTTS(text=re.sub(r'[*#🚨✅⚠️•-]', '', text), lang='ar' if lang=='ar' else 'en')
    fp = io.BytesIO(); tts.write_to_fp(fp); fp.seek(0)
    return fp

if not st.session_state.logged_in and not st.session_state.show_login:
    _, c_lang, c_theme = st.columns((2.5, 1, 1))
    with c_lang:
        if st.button("🌐 English" if lang=='ar' else "🌐 العربية", key="l1", use_container_width=True): st.session_state.lang = 'en' if lang=='ar' else 'ar'; st.rerun()
    with c_theme:
        if st.button("☀️ نهاري" if st.session_state.dark_mode else "🌙 ليلي", key="t1", use_container_width=True): st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()
    st.markdown('<div class="hero-box"><div class="hero-icon">🛡️</div><h1>منصة حارس (Hares Cyber SOC)</h1><h3>درعك الذكي للأمن السيبراني ورصد الروابط المنتشرة وحماية الهاتف</h3><p>منظومة استخباراتية بالذكاء الاصطناعي لحماية الأسرة المصرية من التصيد الاحتيالي والاختراق.</p></div>', unsafe_allow_html=True)
    _, col_cta, _ = st.columns((1, 2, 1))
    with col_cta:
        if st.button("🚀 الدخول إلى مركز العمليات الأمنية", use_container_width=True): st.session_state.show_login = True; st.rerun()
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown('<div class="pro-card"><h4>📱 حارس الهاتف والطوارئ</h4><p>فحص اتصال الهاتف والواي فاي وبروتوكول الطوارئ.</p></div>', unsafe_allow_html=True)
    with c2: st.markdown('<div class="pro-card"><h4>📡 رصد انتشار الروابط والبلاغ التلقائي</h4><p>قياس مدى انتشار الرابط الخطير وإصدار بلاغ فوري.</p></div>', unsafe_allow_html=True)
    with c3: st.markdown('<div class="pro-card"><h4>🤖 الذكاء الاصطناعي والوعي</h4><p>تحليل الرسائل والصور وشهادة المواطنة الرقمية.</p></div>', unsafe_allow_html=True)

elif not st.session_state.logged_in and st.session_state.show_login:
    c_b, c_l, c_t = st.columns((1.5, 1, 1))
    with c_b:
        if st.button("⬅️ الرئيسية", use_container_width=True): st.session_state.show_login, st.session_state.otp_stage = False, False; st.rerun()
    with c_l:
        if st.button("🌐 EN" if lang=='ar' else "🌐 عربي", key="l2", use_container_width=True): st.session_state.lang = 'en' if lang=='ar' else 'ar'; st.rerun()
    with c_t:
        if st.button("☀️ نهاري" if st.session_state.dark_mode else "🌙 ليلي", key="t2", use_container_width=True): st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()

    st.markdown('<div class="hero-box"><div class="hero-icon">🔐</div><h2>بوابة المصادقة الثنائية (2FA Security)</h2><p>تشفير SHA-256 + تحقق بشري + رمز تحقق فوري OTP</p></div>', unsafe_allow_html=True)
    _, c2, _ = st.columns((1, 2.2, 1))
    with c2:
        if st.session_state.otp_stage:
            st.success(f"📩 **رسالة تحقق (2FA):** رمز الدخول المؤقت لحسابك هو: **{st.session_state.otp_code}**")
            otp_in = st.text_input("أدخل رمز التحقق المكون من 6 أرقام:", max_chars=6)
            if st.button("✅ تأكيد الرمز والدخول", use_container_width=True):
                if otp_in.strip() == st.session_state.otp_code:
                    st.session_state.logged_in = True
                    st.session_state.username = st.session_state.pending_user
                    st.session_state.role = st.session_state.pending_role
                    st.session_state.otp_stage = False
                    if st.session_state.remember_me:
                        st.query_params["user"] = st.session_state.username
                    st.rerun()
                else:
                    st.error("❌ رمز التحقق غير صحيح!")
        elif st.session_state.login_attempts >= 3:
            st.error("🚨 تم قفل الدخول مؤقتاً بعد 3 محاولات خاطئة!")
        else:
            t1, t2 = st.tabs(("🔐 تسجيل الدخول", "📝 إنشاء حساب جديد مؤمن"))
            with t1:
                u = st.text_input("اسم المستخدم أو البريد الإلكتروني", key="lu")
                p = st.text_input("كلمة المرور", type="password", key="lp")
                rem = st.checkbox("📱 تذكرني على هذا الجهاز (عدم طلب التسجيل مرة أخرى على الهاتف)", value=True)
                cap = st.number_input(f"🛡️ التحقق البشري: {st.session_state.cap1} + {st.session_state.cap2} = ؟", step=1, key="cl")
                if st.button("تحقق وإرسال رمز المصادقة الثنائية", use_container_width=True):
                    if cap != (st.session_state.cap1 + st.session_state.cap2): st.warning("⚠️ إجابة التحقق البشري خاطئة!")
                    else:
                        role = db.login_user(u.strip(), p.strip())
                        if role:
                            st.session_state.pending_user, st.session_state.pending_role, st.session_state.remember_me = u.strip(), role, rem
                            st.session_state.otp_code = str(random.randint(100000, 999999))
                            st.session_state.otp_stage, st.session_state.login_attempts = True, 0
                            st.rerun()
                        else: st.session_state.login_attempts += 1; st.error(f"❌ بيانات غير صحيحة ({st.session_state.login_attempts}/3)")
            with t2:
                nu = st.text_input("اختر اسم مستخدم أو بريدك الإلكتروني", key="ru")
                np = st.text_input("كلمة مرور قوية (8 أحرف + رقم + رمز @#$)", type="password", key="rp")
                if np: st.progress(sum((len(np) >= 8, bool(re.search(r"[0-9]", np)), bool(re.search(r"[!@#$%^&*]", np)))) / 3)
                sq = st.selectbox("سؤال الأمان:", ("ما اسم مدينتك؟", "ما اسم أول مدرسة؟"))
                sa = st.text_input("إجابة سؤال الأمان:", key="sa")
                cap_r = st.number_input(f"🛡️ التحقق البشري: {st.session_state.cap1} + {st.session_state.cap2} = ؟", step=1, key="cr")
                if st.button("إنشاء وتشفير الحساب", use_container_width=True):
                    strong = len(np) >= 8 and re.search(r"[0-9]", np) and re.search(r"[!@#$%^&*]", np)
                    if cap_r != (st.session_state.cap1 + st.session_state.cap2): st.warning("⚠️ إجابة التحقق البشري خاطئة!")
                    elif not strong: st.error("❌ كلمة المرور ضعيفة! أضف 8 أحرف ورقم ورمز خاص (@#$).")
                    elif nu and sa and db.register_user(nu.strip(), np.strip(), sq, sa): st.success("✅ تم إنشاء حسابك! سجل دخولك الآن لتفعيل المصادقة الثنائية.")
                    else: st.warning("⚠️ تأكد من البيانات.")

else:
    st.markdown('<div class="hero-box"><h2>🛡️ مركز العمليات الأمنية الذكي - نظام حارس</h2><p>رصد التهديدات، تحليل الانتشار، والبلاغ التلقائي الفوري</p></div>', unsafe_allow_html=True)
    cu, cl, ct, co = st.columns((2, 1, 1, 1))
    with cu: st.info(f"👋 **{st.session_state.username}**")
    with cl:
        if st.button("🌐 EN" if lang=='ar' else "🌐 عربي", key="l3", use_container_width=True): st.session_state.lang = 'en' if lang=='ar' else 'ar'; st.rerun()
    with ct:
        if st.button("☀️ نهاري" if st.session_state.dark_mode else "🌙 ليلي", key="t3", use_container_width=True): st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()
    with co:
        if st.button("🚪 خروج", use_container_width=True):
            st.session_state.logged_in, st.session_state.show_login = False, False
            st.query_params.clear()
            st.rerun()

    with st.expander("⚙️ إعدادات الذكاء الاصطناعي (مفتاح Gemini AI)"):
        api_key = st.text_input("Gemini API Key", value=DEFAULT_API_KEY, type="password")

    tabs = st.tabs(["📡 فحص الروابط والانتشار", "📱 حارس الهاتف", "🤖 كاشف النصب والصور", "🔐 كلمات المرور", "🧠 شهادة الوعي"] + (["📊 لوحة المدير (Admin SOC)"] if st.session_state.role == 'admin' else []))

    with tabs[0]:
        st.subheader("📡 فاحص الروابط الذكي ومؤشر الانتشار والبلاغ التلقائي")
        url = st.text_input("الصق الرابط المشبوه هنا:")
        if st.button("بدء الفحص ورصد الانتشار"):
            if url:
                is_bad = (not url.startswith("https://")) or ("@" in url) or any(w in url.lower() for w in ("free","win","prize","bank","login","bit.ly","هدية","اربح","تحديث"))
                count, rep_status = db.track_and_report_url(url.strip(), is_bad)
                sc = min((75 if is_bad else 15) + (count * 8 if is_bad else 0), 99)
                risk = "مرتفع" if sc >= 70 else ("متوسط" if sc >= 40 else "منخفض")
                msg = "🚨 تحذير شديد! رابط خطير ومنتشر — تم تفعيل البلاغ التلقائي!" if risk == "مرتفع" else "✅ الرابط مشفر وآمن مبدئياً."
                c1, c2 = st.columns((1.2, 1))
                with c1:
                    (st.error(msg) if risk == "مرتفع" else st.success(msg))
                    st.info(f"📊 **بيان انتشار الرابط:** تم رصد هذا الرابط **{count} مرة/مرات** | **الحالة:** {rep_status}")
                    if is_bad and count >= 2: st.error("📢 **بلاغ تلقائي مُفعّل:** تم إدراج الرابط في قائمة الحظر وإرسال بلاغ فوري لمركز القيادة!")
                    st.audio(tts_audio(msg), format="audio/mp3")
                with c2: draw_gauge(sc)
                db.log_scan(st.session_state.username, "فحص رابط", url, f"{msg} (انتشار: {count})", risk)

    with tabs[1]:
        st.subheader("📱 رادار حماية الهاتف الحي والاستجابة الفورية")
        components.html("""<div style="font-family:'Cairo',sans-serif;direction:rtl;background:#0f172a;color:#00f2fe;padding:12px;border-radius:12px;border:1px solid #00f2fe;"><div id="t">جاري فحص الجهاز...</div></div><script>const n=navigator,c=n.connection||{};document.getElementById("t").innerHTML=`<b>• الشبكة:</b> ${n.onLine?"متصل 🟢":"غير متصل 🔴"} | <b>• التشفير:</b> ${location.protocol==="https:"?"مشفر HTTPS ✅":"محلي ⚠️"} | <b>• السرعة:</b> ${(c.effectiveType||"4G").toUpperCase()}`;</script>""", height=75)
        wifi = st.selectbox("نوع الشبكة:", ("بيانات الهاتف (4G/5G)", "واي فاي منزلي مشفر", "واي فاي عام مفتوح"))
        perms = st.multiselect("صلاحيات مشبوهة:", ("قراءة رسائل SMS", "إمكانية الوصول (Accessibility)", "تثبيت تطبيقات خارجية (APK)"))
        if st.button("🛡️ فحص أمان الهاتف"):
            sc = min(15 + (35 if "عام" in wifi else 0) + len(perms)*25, 98)
            risk, msg = ("مرتفع", "🚨 هاتفك في خطر! احذف التطبيقات المشبوهة فوراً.") if sc >= 65 else (("متوسط", "⚠️ توجد تنبيهات أمنية.") if sc >= 40 else ("منخفض", "✅ هاتفك آمن."))
            c1, c2 = st.columns((1.2, 1))
            with c1: (st.error(msg) if risk=="مرتفع" else st.success(msg)); st.audio(tts_audio(msg), format="audio/mp3")
            with c2: draw_gauge(sc)
            db.log_scan(st.session_state.username, "فحص الهاتف", wifi, msg, risk)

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
                        except Exception as e: res, risk, sc = f"⚠️ Error: {e}", "خطأ", 50
                    else:
                        is_scam = any(w in txt_in.lower() for w in ("كود","otp","مبروك","جائزة","البريد","فودافون كاش","انستا باي"))
                        risk, sc, res = ("مرتفع", 92, "🚨 محاولة نصب واضحة! لا تشارك أي أكواد.") if is_scam else ("منخفض", 15, "✅ النص يبدو آمناً.")
                    c1, c2 = st.columns((1.3, 1))
                    with c1: st.info(res); st.audio(tts_audio(res), format="audio/mp3")
                    with c2: draw_gauge(sc)
                    db.log_scan(st.session_state.username, "فحص رسالة", txt_in, res, risk)
        else:
            img_f = st.file_uploader("ارفع الصورة:", type=("png", "jpg", "jpeg"))
            if img_f:
                img = Image.open(img_f); st.image(img, width=250)
                if st.button("تحليل الصورة"):
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(["هل هذه الصورة محاولة نصب؟ اشرح بالعربية.", img]).text
                            risk, sc = "فحص صورة", 85
                        except Exception as e: res, risk, sc = f"⚠️ Error: {e}", "خطأ", 50
                    else: res, risk, sc = "⚠️ أدخل مفتاح Gemini AI بالأعلى لتفعيل تحليل الصور.", "تنبيه", 50
                    c1, c2 = st.columns((1.3, 1))
                    with c1: st.info(res); st.audio(tts_audio(res), format="audio/mp3")
                    with c2: draw_gauge(sc)
                    db.log_scan(st.session_state.username, "فحص صورة", img_f.name, res, risk)

    with tabs[3]:
        st.subheader("🔐 فاحص ومولّد كلمات المرور")
        pw = st.text_input("اختبر كلمة مرور:", type="password")
        if pw:
            s = sum((len(pw)>=8, bool(re.search(r"[A-Z]",pw)), bool(re.search(r"[0-9]",pw)), bool(re.search(r"[!@#$%^&*]",pw))))
            st.progress(s/4); st.write("💪 قوية جداً" if s==4 else "⚠️ ضعيفة/متوسطة")
        if st.button("⚡ توليد كلمة مرور قوية"): st.code("".join(random.choice(string.ascii_letters + string.digits + "@#$%&*!") for _ in range(14)))

    with tabs[4]:
        st.subheader("🧠 اختبار الوعي وشهادة المواطنة الرقمية")
        q1 = st.radio("طلب شخص يدعي أنه موظف بنك كود OTP:", ("أعطيه الكود", "أغلق المكالمة ولا أشاركه"))
        if st.button("إصدار الشهادة"):
            if q1.startswith("أغلق"):
                st.balloons()
                st.markdown(f'<div class="admin-black-box"><h3>🎖️ شهادة مواطن رقمي آمن</h3><p>تُمنح إلى: <b>{st.session_state.username}</b></p></div>', unsafe_allow_html=True)

    if st.session_state.role == 'admin':
        with tabs[5]:
            st.markdown('<div class="admin-black-box"><h3>📊 غرفة القيادة ومراقبة التهديدات (Admin SOC - الوضع الداكن الثابت)</h3><p>تحليل مباشر لمستويات الخطورة والروابط المنتشرة والبلاغات التلقائية</p></div>', unsafe_allow_html=True)
            conn = sqlite3.connect('hares.db')
            df = pd.read_sql_query("SELECT * FROM scan_logs", conn)
            df_rep = pd.read_sql_query("SELECT * FROM reported_links ORDER BY report_count DESC", conn)
            conn.close()
            if not df.empty:
                m1, m2, m3 = st.columns(3)
                m1.metric("إجمالي العمليات الأمنية", len(df))
                m2.metric("الروابط المرصودة والمبلّغ عنها", len(df_rep))
                m3.metric("تهديدات عالية الخطورة", len(df[df['risk_level'] == 'مرتفع']))
                c_g1, c_g2 = st.columns(2)
                with c_g1:
                    fig_pie = px.pie(df, names='risk_level', hole=0.55, template="plotly_dark", title="توزيع مستويات الخطورة", color_discrete_sequence=["#ff2a85", "#00f2fe", "#00ff87", "#ffbe0b"])
                    fig_pie.update_layout(paper_bgcolor="#050811", plot_bgcolor="#050811")
                    st.plotly_chart(fig_pie, use_container_width=True)
                with c_g2:
                    fig_bar = px.bar(df['scan_type'].value_counts(), template="plotly_dark", title="الخدمات الأمنية المستخدمة", color_discrete_sequence=["#00f2fe"])
                    fig_bar.update_layout(paper_bgcolor="#050811", plot_bgcolor="#050811")
                    st.plotly_chart(fig_bar, use_container_width=True)
                if not df_rep.empty:
                    st.markdown("#### 🚨 سجل انتشار الروابط والبلاغات التلقائية (Blacklist)")
                    st.dataframe(df_rep, use_container_width=True)
                st.markdown("#### 🗂️ سجل العمليات الكامل")
                st.dataframe(df, use_container_width=True)
                st.download_button("📥 تحميل التقرير الأمني (CSV)", data=df.to_csv(index=False).encode('utf-8-sig'), file_name="hares_soc_report.csv", mime="text/csv")
