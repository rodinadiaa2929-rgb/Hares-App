import streamlit as st
import sqlite3, io, re, random, string, time
import pandas as pd
import plotly.express as px
from PIL import Image
from gtts import gTTS
import google.generativeai as genai
import database as db
import ui

st.set_page_config(page_title="Hares Shield | حارس شيلد", page_icon="🛡️", layout="wide")
ui.apply_hares_style()
if not st.session_state.splash and not st.session_state.logged_in:
    b64 = ui.get_img_b64("poster.png")
    if b64:
        st.markdown(f'<div class="splash-wrap"><img src="data:image/png;base64,{b64}" style="width:220px; border-radius:30px; box-shadow:0 0 35px #00d2ff;"><h2 style="color:#00d2ff; margin-top:15px;">Hares Shield | حارس شيلد</h2></div>', unsafe_allow_html=True)
    time.sleep(2)
    st.session_state.splash = True
    st.rerun()

for k, v in (('logged_in', False), ('user_name', ''), ('user_email', ''), ('role', ''), ('auth_page', 'login'), ('splash', False)):
    if k not in st.session_state: st.session_state[k] = v

if not st.session_state.logged_in and "u" in st.query_params:
    em = st.query_params["u"]
    conn = sqlite3.connect('hares.db'); c = conn.cursor()
    c.execute("SELECT full_name, role FROM users_pro WHERE email=?", (em,))
    r = c.fetchone(); conn.close()
    if r:
        st.session_state.logged_in, st.session_state.user_email, st.session_state.user_name, st.session_state.role = True, em, r[0], r[1]

DEFAULT_API_KEY = ""

def tts_audio(text):
    tts = gTTS(text=re.sub(r'[*#🚨✅⚠️•-]', '', text), lang='ar')
    fp = io.BytesIO(); tts.write_to_fp(fp); fp.seek(0)
    return fp

# --- الشاشة 1: تسجيل الدخول (Login) ---
if not st.session_state.logged_in and st.session_state.auth_page == 'login':
    ui.render_brand_banner()
    _, col, _ = st.columns((1, 1.4, 1))
    with col:
        u_in = st.text_input("👤 البريد الإلكتروني أو اسم المستخدم (Username or Email)", placeholder="example@mail.com")
        p_in = st.text_input("🔒 كلمة المرور (Password)", type="password", placeholder="••••••••")
        rem = st.checkbox("📱 تذكرني على هذا الجهاز", value=True)

        if st.button("Log In  ➔  تسجيل الدخول", use_container_width=True):
            name, role = db.login_user(u_in, p_in)
            if role:
                st.session_state.logged_in, st.session_state.user_name, st.session_state.user_email, st.session_state.role = True, name, u_in.strip().lower(), role
                if rem: st.query_params.update({"u": u_in.strip().lower()})
                st.rerun()
            else:
                st.error("❌ البريد الإلكتروني أو كلمة المرور غير صحيحة!")

        st.markdown("<p style='text-align:center; color:#94a3b8; margin:8px 0;'>— أو (OR) —</p>", unsafe_allow_html=True)
        if st.button("🌐 Continue with Google (الدخول السريع بحساب Google)", use_container_width=True):
            st.session_state.logged_in, st.session_state.user_name, st.session_state.user_email, st.session_state.role = True, "مستخدم Google", "google_user@hares.ai", "user"
            st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("ليس لديك حساب؟ إنشاء حساب جديد (Sign Up)", use_container_width=True):
            st.session_state.auth_page = 'signup'
            st.rerun()

# --- الشاشة 2: إنشاء حساب جديد (Sign Up) ---
elif not st.session_state.logged_in and st.session_state.auth_page == 'signup':
    c_back, _ = st.columns((1, 5))
    with c_back:
        if st.button("⬅️ رجوع"):
            st.session_state.auth_page = 'login'
            st.rerun()

    ui.render_brand_banner()
    _, col, _ = st.columns((1, 1.4, 1))
    with col:
        st.markdown("<div class='mission-pill' style='display:block; text-align:center;'><b>Create Your Account | إنشاء حساب جديد</b></div>", unsafe_allow_html=True)
        f_name = st.text_input("👤 الاسم بالكامل (Full Name)", placeholder="اكتب اسمك بالكامل")
        email = st.text_input("✉️ البريد الإلكتروني (Email Address)", placeholder="name@example.com")
        pw1 = st.text_input("🔒 كلمة المرور (Create Password)", type="password", placeholder="8 أحرف على الأقل")
        pw2 = st.text_input("🔒 تأكيد كلمة المرور (Confirm Password)", type="password", placeholder="أعد كتابة كلمة المرور")
        agree = st.checkbox("أوافق على الشروط وسياسة الخصوصية (I agree to the Terms & Privacy Policy)")

        if st.button("👤+ Sign Up  |  إنشاء الحساب", use_container_width=True):
            if not (f_name and email and pw1):
                st.warning("⚠️ يرجى ملء جميع الحقول المطلوبة.")
            elif len(pw1) < 6:
                st.error("❌ كلمة المرور قصيرة؛ يجب أن تكون 6 أحرف على الأقل.")
            elif pw1 != pw2:
                st.error("❌ كلمتا المرور غير متطابقتين!")
            elif not agree:
                st.warning("⚠️ يرجى الموافقة على الشروط وسياسة الخصوصية للمتابعة.")
            else:
                if db.register_user(f_name, email, pw1):
                    st.success("✅ تم إنشاء حسابك بنجاح! جاري تحويلك لتسجيل الدخول...")
                    st.session_state.auth_page = 'login'
                    st.rerun()
                else:
                    st.error("⚠️ هذا البريد الإلكتروني مسجل بالفعل!")

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("لديك حساب بالفعل؟ تسجيل الدخول (Log In)", use_container_width=True):
            st.session_state.auth_page = 'login'
            st.rerun()
# --- الشاشة 3: الصفحة الرئيسية بعد تسجيل الدخول ---
else:
    c_u, _, c_out = st.columns((2.5, 2, 1))
    with c_u:
        st.markdown(f"### 🛡️ Hares Shield | أهلاً يا **{st.session_state.user_name}**")
    with c_out:
        if st.button("🚪 خروج", use_container_width=True):
            st.session_state.logged_in = False
            st.query_params.clear()
            st.rerun()

    with st.expander("⚙️ إعدادات الذكاء الاصطناعي (إدخال مفتاح Gemini AI)"):
        api_key = st.text_input("Gemini API Key", value=DEFAULT_API_KEY, type="password")

    t_names = ["1️⃣ فحص الروابط", "2️⃣ تحليل الرسائل والشائعات (AI)", "3️⃣ كشف التصيد والموبايل", "4️⃣ نصائح الخصوصية"]
    if st.session_state.role == 'admin': t_names.append("📊 لوحة المدير")
    tabs = st.tabs(t_names)

    # 1. فحص الروابط المشبوهة + الانتشار والبلاغ التلقائي
    with tabs[0]:
        st.markdown('<div class="cyber-card"><h4>📡 فحص الروابط المشبوهة ورصد انتشارها</h4><p>افحص أي رابط قبل فتحه لمعرفة أمانه ومدى انتشاره</p></div>', unsafe_allow_html=True)
        url = st.text_input("الصق الرابط هنا:")
        if st.button("فحص الرابط الآن"):
            if url:
                is_bad = (not url.startswith("https://")) or ("@" in url) or any(w in url.lower() for w in ("free","win","prize","bank","login","bit.ly","هدية","اربح","تحديث"))
                cnt, status = db.track_url(url.strip(), is_bad)
                sc = min((75 if is_bad else 15) + (cnt * 8 if is_bad else 0), 99)
                risk = "مرتفع" if sc >= 70 else "منخفض"
                msg = "🚨 تحذير! رابط خطير ومنتشر — تم تفعيل البلاغ التلقائي!" if risk == "مرتفع" else "✅ الرابط مشفر وآمن وتقدر تفتحه مطمئن."
                c1, c2 = st.columns((1.2, 1))
                with c1:
                    (st.error(msg) if risk == "مرتفع" else st.success(msg))
                    st.info(f"📊 **مؤشر الانتشار:** تم فحص الرابط **{cnt} مرة** | **الحالة:** {status}")
                    st.audio(tts_audio(msg), format="audio/mp3")
                with c2: ui.draw_gauge(sc)
                db.log_scan(st.session_state.user_name, "فحص رابط", url, msg, risk)

    # 2. تحليل الرسائل والشائعات بالذكاء الاصطناعي (نص + صورة)
    with tabs[1]:
        st.markdown('<div class="cyber-card"><h4>🤖 تحليل الرسائل والشائعات بالذكاء الاصطناعي</h4><p>اكتب نص الرسالة أو ارفع صورة محادثة لكشف الخدع</p></div>', unsafe_allow_html=True)
        mode = st.radio("اختر طريقة الفحص:", ("📝 نص رسالة أو خبر", "📸 صورة محادثة (Screenshot)"), horizontal=True)
        if mode == "📝 نص رسالة أو خبر":
            txt = st.text_area("انسخ الرسالة أو الخبر هنا:")
            if st.button("تحليل بالذكاء الاصطناعي"):
                if txt:
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(f"حلل بالعامية المصرية هل هذا النص نصب أو شائعة أم سليم: {txt}").text
                            risk, sc = "تحليل ذكي", 85
                        except Exception as e: res, risk, sc = f"⚠️ خطأ: {e}", "خطأ", 50
                    else:
                        bad = any(w in txt.lower() for w in ("كود","otp","مبروك","جائزة","البريد","فودافون كاش","انستا باي"))
                        risk, sc, res = ("مرتفع", 92, "🚨 رسالة نصب واحتيال! لا تشارك أي كود سري.") if bad else ("منخفض", 15, "✅ النص يبدو سليماً وآمناً.")
                    c1, c2 = st.columns((1.2, 1))
                    with c1: st.info(res); st.audio(tts_audio(res), format="audio/mp3")
                    with c2: ui.draw_gauge(sc)
                    db.log_scan(st.session_state.user_name, "تحليل نص", txt, res, risk)
        else:
            img_f = st.file_uploader("ارفع صورة المحادثة:", type=("png", "jpg", "jpeg"))
            if img_f:
                img = Image.open(img_f); st.image(img, width=250)
                if st.button("فحص الصورة بالذكاء الاصطناعي"):
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(["اقرأ الصورة وحلل بالعامية المصرية هل هي نصب أم آمنة؟", img]).text
                            risk, sc = "فحص صورة", 85
                        except Exception as e: res, risk, sc = f"⚠️ خطأ: {e}", "خطأ", 50
                    else: res, risk, sc = "⚠️ أدخل مفتاح Gemini AI في الإعدادات بالأعلى لتفعيل تحليل الصور.", "تنبيه", 50
                    c1, c2 = st.columns((1.2, 1))
                    with c1: st.info(res); st.audio(tts_audio(res), format="audio/mp3")
                    with c2: ui.draw_gauge(sc)
                    db.log_scan(st.session_state.user_name, "فحص صورة", img_f.name, res, risk)

    # 3. كشف محاولات التصيد الإلكتروني وأمان الموبايل
    with tabs[2]:
        st.markdown('<div class="cyber-card"><h4>🎣 كشف محاولات التصيد وأمان الموبايل</h4><p>تأكد من أمان شبكة الواي فاي وصلاحيات التطبيقات على هاتفك</p></div>', unsafe_allow_html=True)
        wifi = st.selectbox("نوع اتصالك الحالي:", ("باقة الموبايل (4G/5G)", "واي فاي منزلي مشفر", "واي فاي عام مفتوح (كافيه/مول)"))
        perms = st.multiselect("صلاحيات مشبوهة طلبتها تطبيقات:", ("قراءة رسائل SMS والأكواد", "التحكم في الشاشة", "تثبيت تطبيقات خارجية"))
        if st.button("فحص الحماية الآن"):
            sc = min(15 + (35 if "عام" in wifi else 0) + len(perms)*25, 98)
            risk, msg = ("مرتفع", "🚨 خطر تصيد وتجسس! احذف التطبيقات المشبوهة فوراً.") if sc >= 65 else ("منخفض", "✅ اتصالك وصلاحيات هاتفك آمنة.")
            c1, c2 = st.columns((1.2, 1))
            with c1: (st.error(msg) if risk=="مرتفع" else st.success(msg)); st.audio(tts_audio(msg), format="audio/mp3")
            with c2: ui.draw_gauge(sc)
            db.log_scan(st.session_state.user_name, "فحص تصيد/موبايل", wifi, msg, risk)

    # 4. نصائح حماية الخصوصية + مولّد كلمات المرور
    with tabs[3]:
        st.markdown('<div class="cyber-card"><h4>🔒 نصائح حماية الخصوصية وأدوات الأمان</h4></div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="cyber-card"><b>1️⃣ لا تشارك كود OTP أبداً:</b> موظف البنك الحقيقي لا يطلب كود التحقق المرسل لهاتفك.</div>', unsafe_allow_html=True)
            st.markdown('<div class="cyber-card"><b>2️⃣ فعّل المصادقة الثنائية (2FA):</b> تحمي حساباتك على واتساب وفيسبوك حتى لو سُرقت كلمة المرور.</div>', unsafe_allow_html=True)
            st.markdown('<div class="cyber-card"><b>3️⃣ تأكد من قفل الأمان (HTTPS):</b> لا تكتب بيانات بطاقتك البنكية في أي موقع لا يبدأ بـ https.</div>', unsafe_allow_html=True)
        with c2:
            st.subheader("⚡ مولّد وفاحص كلمات المرور")
            pw = st.text_input("اختبر قوة كلمة مرورك:", type="password")
            if pw:
                s = sum((len(pw)>=8, bool(re.search(r"[A-Z]",pw)), bool(re.search(r"[0-9]",pw)), bool(re.search(r"[!@#$%^&*]",pw))))
                st.progress(s/4); st.write("💪 قوية جداً!" if s==4 else "⚠️ ضعيفة/متوسطة")
            if st.button("توليد كلمة مرور مستحيلة الاختراق"):
                st.code("".join(random.choice(string.ascii_letters + string.digits + "@#$%&*!") for _ in range(14)))

    # لوحة المدير
    if st.session_state.role == 'admin':
        with tabs[4]:
            st.subheader("📊 لوحة تحكم المدير (Admin SOC)")
            conn = sqlite3.connect('hares.db')
            df = pd.read_sql_query("SELECT * FROM scan_logs", conn)
            df_rep = pd.read_sql_query("SELECT * FROM reported_links ORDER BY report_count DESC", conn)
            conn.close()
            if not df.empty:
                st.plotly_chart(px.pie(df, names='risk_level', hole=0.5, template="plotly_dark", title="نسب الخطورة"), use_container_width=True)
                if not df_rep.empty: st.dataframe(df_rep, use_container_width=True)
                st.dataframe(df, use_container_width=True)
