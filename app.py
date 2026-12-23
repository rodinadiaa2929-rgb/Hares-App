import streamlit as st
import streamlit.components.v1 as components
import sqlite3, io, re, random, string, time, os
import pandas as pd
import plotly.express as px
from PIL import Image
from gtts import gTTS
import google.generativeai as genai
import database as db
import ui

st.set_page_config(page_title="حارس - أمانك على الإنترنت", page_icon="poster.png", layout="wide")

for k, v in (('logged_in', False), ('username', ''), ('role', ''), ('show_login', False), ('lang', 'ar'), ('dark_mode', True), ('splash_done', False)):
    if k not in st.session_state: st.session_state[k] = v

if not st.session_state.logged_in and "user" in st.query_params:
    r = db.login_user(st.query_params["user"], "")
    conn = sqlite3.connect('hares.db'); c = conn.cursor()
    c.execute("SELECT role FROM users_v2 WHERE username=?", (st.query_params["user"],))
    row = c.fetchone(); conn.close()
    if row:
        st.session_state.logged_in, st.session_state.username, st.session_state.role, st.session_state.splash_done = True, st.query_params["user"], row[0], True

lang = st.session_state.lang
tpl = ui.setup_ui(lang)
DEFAULT_API_KEY = ""

if not st.session_state.splash_done:
    if os.path.exists("poster.png"):
        _, c_sp, _ = st.columns((1.5, 1, 1.5))
        with c_sp: st.image("poster.png", use_container_width=True)
    time.sleep(5)
    st.session_state.splash_done = True
    st.rerun()

def tts_audio(text):
    tts = gTTS(text=re.sub(r'[*#🚨✅⚠️•-]', '', text), lang='ar' if lang=='ar' else 'en')
    fp = io.BytesIO(); tts.write_to_fp(fp); fp.seek(0)
    return fp

if not st.session_state.logged_in and not st.session_state.show_login:
    _, c_l, c_t = st.columns((3, 1, 1))
    with c_l:
        if st.button("🌐 English" if lang=='ar' else "🌐 العربية", key="l1", use_container_width=True): st.session_state.lang = 'en' if lang=='ar' else 'ar'; st.rerun()
    with c_t:
        if st.button("☀️ أبيض" if st.session_state.dark_mode else "🌙 أسود", key="t1", use_container_width=True): st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()
    st.markdown('<div class="hero-box"><h1>🛡️ منصة حارس للأمن السيبراني</h1><h3>درعك الذكي لحماية موبايلك وحساباتك من النصب والاختراق</h3><p>افحص أي رابط أو رسالة مشبوهة قبل ما تضغط عليها، واحمِ نفسك وأسرتك بضغطة زر.</p></div>', unsafe_allow_html=True)
    _, col_cta, _ = st.columns((1, 2, 1))
    with col_cta:
        if st.button("🚀 ابدأ الآن (تسجيل الدخول / حساب جديد)", use_container_width=True): st.session_state.show_login = True; st.rerun()
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown('<div class="pro-card"><h4>📱 تأمين الموبايل</h4><p>اطمئن على شبكة الواي فاي وصلاحيات التطبيقات على هاتفك.</p></div>', unsafe_allow_html=True)
    with c2: st.markdown('<div class="pro-card"><h4>📡 فحص الروابط الخطيرة</h4><p>اعرف لو الرابط آمن ولا فخ لسرقة حساباتك قبل ما تفتحه.</p></div>', unsafe_allow_html=True)
    with c3: st.markdown('<div class="pro-card"><h4>🤖 كشف رسائل النصب</h4><p>ابعت نص الرسالة أو صورتها وهنقولك فوراً لو كانت خدعة.</p></div>', unsafe_allow_html=True)

elif not st.session_state.logged_in and st.session_state.show_login:
    c_b, _, c_t = st.columns((1, 3, 1))
    with c_b:
        if st.button("⬅️ رجوع", use_container_width=True): st.session_state.show_login = False; st.rerun()
    with c_t:
        if st.button("☀️ أبيض" if st.session_state.dark_mode else "🌙 أسود", key="t2", use_container_width=True): st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()
    st.markdown('<div class="hero-box"><h2>🔐 أهلاً بك في حارس</h2><p>سجّل دخولك أو اعمل حساب جديد في ثواني</p></div>', unsafe_allow_html=True)
    _, c2, _ = st.columns((1, 1.8, 1))
    with c2:
        t1, t2 = st.tabs(("🔐 تسجيل الدخول", "📝 إنشاء حساب جديد"))
        with t1:
            u = st.text_input("اسم المستخدم أو الإيميل", key="lu")
            p = st.text_input("كلمة السر", type="password", key="lp")
            rem = st.checkbox("📱 حفظ تسجيل الدخول على هذا الجهاز", value=True)
            if st.button("دخول الآن", use_container_width=True):
                role = db.login_user(u.strip(), p.strip())
                if role:
                    st.session_state.logged_in, st.session_state.username, st.session_state.role = True, u.strip(), role
                    if rem: st.query_params.update({"user": u.strip()})
                    st.rerun()
                else: st.error("❌ اسم المستخدم أو كلمة السر غير صحيحة!")
        with t2:
            nu = st.text_input("اختر اسم مستخدم أو إيميل", key="ru")
            np = st.text_input("اختر كلمة سر قوية (8 أحرف + رقم + رمز @#$)", type="password", key="rp")
            if np: st.progress(sum((len(np) >= 8, bool(re.search(r"[0-9]", np)), bool(re.search(r"[!@#$%^&*]", np)))) / 3)
            sq = st.selectbox("سؤال أمان:", ("ما اسم مدينتك المفضلة؟", "ما اسم أول مدرسة ليك؟"))
            sa = st.text_input("إجابتك:", key="sa")
            if st.button("إنشاء الحساب", use_container_width=True):
                strong = len(np) >= 8 and re.search(r"[0-9]", np) and re.search(r"[!@#$%^&*]", np)
                if not strong: st.error("❌ كلمة السر ضعيفة! لازم 8 حروف ورقم ورمز (@ أو #).")
                elif nu and sa and db.register_user(nu.strip(), np.strip(), sq, sa): st.success("✅ تم إنشاء حسابك! سجل دخولك الآن.")
                else: st.warning("⚠️ تأكد من البيانات أو اختر اسماً آخر.")
else:
    st.markdown('<div class="hero-box"><h2>🛡️ لوحة الحماية الذكية - حارس</h2><p>اختر الخدمة التي تريدها للاطمئنان على أمانك</p></div>', unsafe_allow_html=True)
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

    t_list = ["📡 فحص الروابط", "📱 أمان الموبايل", "🤖 كشف النصب والصور", "🔐 كلمة السر", "🧠 اختبار وشهادة"]
    if st.session_state.role == 'admin': t_list.append("📊 لوحة المدير (Admin SOC)")
    tabs = st.tabs(t_list)

    with tabs[0]:
        st.subheader("📡 افحص أي رابط قبل ما تفتحه")
        url = st.text_input("ضع الرابط هنا:")
        if st.button("افحص الرابط الآن"):
            if url:
                is_bad = (not url.startswith("https://")) or ("@" in url) or any(w in url.lower() for w in ("free","win","prize","bank","login","bit.ly","هدية","اربح","تحديث"))
                count, rep_status = db.track_url(url.strip(), is_bad)
                sc = min((75 if is_bad else 15) + (count * 8 if is_bad else 0), 99)
                risk = "مرتفع" if sc >= 70 else ("متوسط" if sc >= 40 else "منخفض")
                msg = "🚨 احذر! الرابط ده خطير ومنتشر — تم عمل بلاغ تلقائي عنه!" if risk == "مرتفع" else "✅ الرابط آمن وتقدر تفتحه مطمئن."
                c1, c2 = st.columns((1.2, 1))
                with c1:
                    (st.error(msg) if risk == "مرتفع" else st.success(msg))
                    st.info(f"📊 **مدى انتشار الرابط:** تم فحصه **{count} مرة** | **الحالة:** {rep_status}")
                    if is_bad and count >= 2: st.error("📢 **بلاغ تلقائي:** تم حظر الرابط وإرسال بلاغ فوري لإدارة المنصة!")
                    st.audio(tts_audio(msg), format="audio/mp3")
                with c2: ui.draw_gauge(sc, tpl, lang)
                db.log_scan(st.session_state.username, "فحص رابط", url, f"{msg} (انتشار: {count})", risk)

    with tabs[1]:
        st.subheader("📱 اطمئن على أمان موبايلك")
        components.html("""<div style="font-family:'Cairo',sans-serif;direction:rtl;background:#0f172a;color:#00d4ff;padding:12px;border-radius:12px;border:1px solid #00d4ff;"><div id="t">جاري فحص اتصال جهازك...</div></div><script>const n=navigator,c=n.connection||{};document.getElementById("t").innerHTML=`<b>• الإنترنت:</b> ${n.onLine?"متصل 🟢":"غير متصل 🔴"} | <b>• التشفير:</b> ${location.protocol==="https:"?"آمن ومشفر ✅":"محلي ⚠️"} | <b>• السرعة:</b> ${(c.effectiveType||"4G").toUpperCase()}`;</script>""", height=75)
        wifi = st.selectbox("متصل بإيه دلوقتي؟", ("باقة الموبايل (4G/5G)", "واي فاي البيت", "واي فاي عام (كافيه أو مول)"))
        perms = st.multiselect("هل في تطبيقات غريبة طلبت منك الحاجات دي؟", ("قراءة الرسايل (SMS)", "التحكم في الشاشة", "تثبيت برامج من برا المتجر"))
        if st.button("🛡️ افحص موبايلي"):
            sc = min(15 + (35 if "عام" in wifi else 0) + len(perms)*25, 98)
            risk, msg = ("مرتفع", "🚨 خلي بالك! موبايلك في خطر، امسح التطبيقات الغريبة فوراً.") if sc >= 65 else (("متوسط", "⚠️ بلاش تفتح حسابات بنكية على واي فاي عام.") if sc >= 40 else ("منخفض", "✅ موبايلك واتصالك في أمان تام."))
            c1, c2 = st.columns((1.2, 1))
            with c1: (st.error(msg) if risk=="مرتفع" else st.success(msg)); st.audio(tts_audio(msg), format="audio/mp3")
            with c2: ui.draw_gauge(sc, tpl, lang)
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
                    with c2: ui.draw_gauge(sc, tpl, lang)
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
                    with c2: ui.draw_gauge(sc, tpl, lang)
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
                st.markdown(f'<div class="admin-dark"><h3>🎖️ شهادة مواطن رقمي آمن</h3><p>تُمنح إلى: <b>{st.session_state.username}</b></p></div>', unsafe_allow_html=True)

    if st.session_state.role == 'admin':
        with tabs[5]:
            st.markdown('<div class="admin-dark"><h3>📊 لوحة المدير (Admin SOC - الوضع الداكن الثابت)</h3><p>متابعة كل الفحوصات والروابط المنتشرة والبلاغات التلقائية</p></div>', unsafe_allow_html=True)
            conn = sqlite3.connect('hares.db')
            df = pd.read_sql_query("SELECT * FROM scan_logs", conn)
            df_rep = pd.read_sql_query("SELECT * FROM reported_links ORDER BY report_count DESC", conn)
            conn.close()
            if not df.empty:
                m1, m2, m3 = st.columns(3)
                m1.metric("كل الفحوصات", len(df))
                m2.metric("الروابط المبلّغ عنها", len(df_rep))
                m3.metric("حالات الخطر الشديد", len(df.query("risk_level == 'مرتفع'")))
                c_g1, c_g2 = st.columns(2)
                with c_g1:
                    fig_pie = px.pie(df, names='risk_level', hole=0.55, template="plotly_dark", title="نسب الخطورة", color_discrete_sequence=("#ef4444", "#00d4ff", "#10b981", "#f59e0b"))
                    fig_pie.update_layout(paper_bgcolor="#050811", plot_bgcolor="#050811")
                    st.plotly_chart(fig_pie, use_container_width=True)
                with c_g2:
                    fig_bar = px.bar(df.value_counts('scan_type'), template="plotly_dark", title="أكثر الخدمات استخداماً", color_discrete_sequence=("#00d4ff",))
                    fig_bar.update_layout(paper_bgcolor="#050811", plot_bgcolor="#050811")
                    st.plotly_chart(fig_bar, use_container_width=True)
                if not df_rep.empty:
                    st.markdown("#### 🚨 الروابط الخطيرة المنتشرة والبلاغات التلقائية")
                    st.dataframe(df_rep, use_container_width=True)
                st.markdown("#### 🗂️ سجل العمليات الكامل")
                st.dataframe(df, use_container_width=True)
                st.download_button("📥 تحميل التقرير (CSV)", data=df.to_csv(index=False).encode('utf-8-sig'), file_name="hares_soc_report.csv", mime="text/csv")
