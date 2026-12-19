import streamlit as st
import sqlite3, io, re
import pandas as pd
import plotly.express as px
from gtts import gTTS
import google.generativeai as genai
import database as db
import ui_design as ui

st.set_page_config(page_title="حارس - للأمن السيبراني", page_icon="🛡️", layout="wide")
DEFAULT_API_KEY = ""
tpl = ui.apply_theme()

if 'logged_in' not in st.session_state:
    st.session_state.logged_in, st.session_state.username, st.session_state.role = False, "", ""
if 'show_login' not in st.session_state:
    st.session_state.show_login = False

def tts_audio(text):
    tts = gTTS(text=re.sub(r'[*#🚨✅⚠️]', '', text), lang='ar')
    fp = io.BytesIO()
    tts.write_to_fp(fp)
    fp.seek(0)
    return fp

# --- 1. الواجهة الخارجية الترحيبية للمشروع (Landing Page) ---
if not st.session_state.logged_in and not st.session_state.show_login:
    _, c_theme = st.columns((3, 1))
    with c_theme:
        btn_lbl = "☀️ الوضع النهاري" if st.session_state.dark_mode else "🌙 الوضع الليلي"
        if st.button(btn_lbl, key="landing_theme", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

    st.markdown("""
        <div class="main-header">
            <h1>🛡️ منصة حارس (Hares AI)</h1>
            <h3>درعك الذكي للأمن السيبراني والمواطنة الرقمية</h3>
            <p>منصة عربية متكاملة لحماية الأسرة المصرية والأطفال وكبار السن من الروابط الخبيثة، رسائل النصب الإلكتروني، والشائعات المضللة.</p>
        </div>
    """, unsafe_allow_html=True)

    _, col_cta, _ = st.columns((1, 2, 1))
    with col_cta:
        if st.button("🚀 ابدأ الحماية الآن (تسجيل الدخول / حساب جديد)", use_container_width=True):
            st.session_state.show_login = True
            st.rerun()

    st.markdown("### ✨ ماذا يقدم لك نظام حارس؟")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="feature-card"><h4>🔗 فاحص الروابط الذكي</h4><p>يكشف الروابط غير المشفرة وروابط التصيد الاحتيالي قبل الضغط عليها وسرقة بياناتك.</p></div>', unsafe_allow_html=True)
        st.markdown('<div class="feature-card"><h4>🔊 دعم كبار السن وذوي الهمم</h4><p>تحويل نتائج الفحص والتحذيرات إلى صوت عربي مسموع بضغطة زر لسهولة الاستخدام.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="feature-card"><h4>🤖 كاشف النصب والشائعات (AI)</h4><p>يحلل الرسائل المشبوهة باللهجة المصرية ويكشف الخدع البنكية والأخبار الكاذبة فوراً.</p></div>', unsafe_allow_html=True)
        st.markdown('<div class="feature-card"><h4>🎓 أكاديمية الوعي الرقمي</h4><p>فيديوهات وإرشادات مبسطة لتعزيز ثقافة الأمان الرقمي والمصادقة الثنائية.</p></div>', unsafe_allow_html=True)

    st.info("🏆 مشروع مشارك في جائزة الدولة للمبدع الصغير — مجال التطبيقات والمواقع الإلكترونية (الأمن السيبراني والمواطنة الرقمية).")

# --- 2. شاشة تسجيل الدخول وإنشاء الحساب ---
elif not st.session_state.logged_in and st.session_state.show_login:
    c_back, _, c_theme = st.columns((1.5, 2, 1.5))
    with c_back:
        if st.button("⬅️ العودة للواجهة", use_container_width=True):
            st.session_state.show_login = False
            st.rerun()
    with c_theme:
        btn_lbl = "☀️ النهاري" if st.session_state.dark_mode else "🌙 الليلي"
        if st.button(btn_lbl, key="login_theme", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

    st.markdown('<div class="main-header"><h2>🔐 بوابة الدخول الآمن - منصة حارس</h2><p>سجل دخولك للوصول إلى أدوات الفحص الذكية</p></div>', unsafe_allow_html=True)
    _, c2, _ = st.columns((1, 2, 1))
    with c2:
        t1, t2 = st.tabs(("🔐 تسجيل الدخول", "📝 إنشاء حساب جديد"))
        with t1:
            u = st.text_input("اسم المستخدم", key="lu")
            p = st.text_input("كلمة المرور", type="password", key="lp")
            if st.button("دخول للمنصة", use_container_width=True):
                role = db.login_user(u.strip(), p.strip())
                if role:
                    st.session_state.logged_in, st.session_state.username, st.session_state.role = True, u.strip(), role
                    st.rerun()
                else:
                    st.error("❌ بيانات الدخول غير صحيحة!")
        with t2:
            nu = st.text_input("اختر اسم مستخدم", key="ru")
            np = st.text_input("اختر كلمة مرور", type="password", key="rp")
            if st.button("إنشاء الحساب", use_container_width=True):
                if nu and np and db.register_user(nu.strip(), np.strip()):
                    st.success("✅ تم إنشاء الحساب! سجل دخولك الآن.")
                else:
                    st.warning("⚠️ تأكد من البيانات أو اختر اسماً آخر.")

# --- 3. لوحة التحكم الرئيسية بعد تسجيل الدخول ---
else:
    st.markdown('<div class="main-header"><h2>🛡️ لوحة الحماية الذكية - نظام حارس</h2><p>مدعوم بالذكاء الاصطناعي وتحليل البيانات</p></div>', unsafe_allow_html=True)

    col_u, col_t, col_out = st.columns((2, 1, 1))
    with col_u:
        role_ar = "مدير النظام 👑" if st.session_state.role == 'admin' else "مستخدم محمي 🛡️"
        st.info(f"👋 أهلاً **{st.session_state.username}** ({role_ar})")
    with col_t:
        btn_lbl = "☀️ النهاري" if st.session_state.dark_mode else "🌙 الليلي"
        if st.button(btn_lbl, key="top_theme_main", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()
    with col_out:
        if st.button("🚪 خروج", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.show_login = False
            st.rerun()

    with st.expander("⚙️ إعدادات الذكاء الاصطناعي (إدخال مفتاح Gemini AI)"):
        api_key = st.text_input("مفتاح Gemini AI", value=DEFAULT_API_KEY, type="password")

    titles = ["🔗 فحص الروابط", "💬 كاشف النصب (AI)", "🔑 كلمة المرور", "🎓 أكاديمية الوعي"] + (["📊 لوحة البيانات"] if st.session_state.role == 'admin' else [])
    tabs = st.tabs(titles)

    with tabs[0]:
        st.subheader("🔗 فحص الروابط المشبوهة")
        url = st.text_input("الصق الرابط هنا:")
        if st.button("فحص الرابط"):
            if url:
                bad = ("free", "win", "prize", "bank", "login", "verify", "bit.ly", "هدية", "اربح")
                if not url.startswith("https://"):
                    risk, sc, msg = "مرتفع", 90, "🚨 تحذير! الرابط غير مشفر (لا يبدأ بـ HTTPS)."
                elif any(w in url.lower() for w in bad):
                    risk, sc, msg = "متوسط", 65, "⚠️ تنبيه! الرابط يحتوي على كلمات تصيد احتيالي."
                else:
                    risk, sc, msg = "منخفض", 15, "✅ الرابط مشفر وآمن مبدئياً."
                c1, c2 = st.columns((1.2, 1))
                with c1:
                    if risk == "منخفض": st.success(msg)
                    elif risk == "متوسط": st.warning(msg)
                    else: st.error(msg)
                    st.audio(tts_audio(msg), format="audio/mp3")
                with c2:
                    ui.draw_gauge(sc, tpl)
                db.log_scan(st.session_state.username, "فحص رابط", url, msg, risk)

    with tabs[1]:
        st.subheader("💬 تحليل الرسائل والشائعات بالذكاء الاصطناعي")
        txt_in = st.text_area("الصق نص الرسالة أو الخبر هنا:")
        if st.button("تحليل بالذكاء الاصطناعي"):
            if txt_in:
                with st.spinner("جاري التحليل..."):
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(f"خبير أمن سيبراني مصري: حلل هذا النص باختصار بالعربية: {txt_in}").text
                            risk, sc = "تحليل ذكي", (85 if any(w in res for w in ("نصب", "احتيال", "شائعة", "خطر")) else 20)
                        except Exception as e:
                            res, risk, sc = f"⚠️ خطأ: {e}", "خطأ", 50
                    else:
                        if any(w in txt_in for w in ("كود", "OTP", "مبروك", "جائزة", "البريد", "فودافون كاش")):
                            risk, sc, res = "مرتفع", 92, "🚨 تحذير شديد: رسالة نصب واضحة!"
                        else:
                            risk, sc, res = "منخفض", 15, "✅ النص يبدو آمناً مبدئياً."
                    c1, c2 = st.columns((1.3, 1))
                    with c1:
                        st.info(res)
                        st.audio(tts_audio(res), format="audio/mp3")
                    with c2:
                        ui.draw_gauge(sc, tpl)
                    db.log_scan(st.session_state.username, "فحص رسالة/خبر", txt_in, res, risk)

    with tabs[2]:
        st.subheader("🔑 فاحص قوة كلمة المرور")
        pw = st.text_input("اكتب كلمة مرور لاختبارها:", type="password")
        if pw:
            s = sum((len(pw) >= 8, bool(re.search(r"[A-Z]", pw)), bool(re.search(r"[0-9]", pw)), bool(re.search(r"[!@#$%^&*]", pw))))
            st.progress(s / 4)
            if s == 4: st.success("💪 كلمة مرور قوية جداً!")
            elif s >= 2: st.warning("⚠️ متوسطة: أضف أحرفاً كبيرة وأرقاماً ورموزاً.")
            else: st.error("🚨 ضعيفة جداً!")

    with tabs[3]:
        st.subheader("🎓 أكاديمية المواطنة الرقمية")
        v1, v2 = st.columns(2)
        with v1: st.video("https://youtube.com")
        with v2:
            st.markdown('<div class="feature-card">1️⃣ <b>المصادقة الثنائية (2FA):</b> فعّلها لحماية حساباتك.</div>', unsafe_allow_html=True)
            st.markdown('<div class="feature-card">2️⃣ <b>مكافحة الشائعات:</b> تحقق من المصادر الرسمية قبل النشر.</div>', unsafe_allow_html=True)

    if st.session_state.role == 'admin':
        with tabs[4]:
            st.subheader("📊 لوحة تحليل البيانات (Admin)")
            conn = sqlite3.connect('hares.db')
            df = pd.read_sql_query("SELECT * FROM scan_logs", conn)
            conn.close()
            if not df.empty:
                m1, m2, m3 = st.columns(3)
                m1.metric("إجمالي الفحوصات", len(df))
                m2.metric("فحوصات الروابط", len(df[df['scan_type'] == 'فحص رابط']))
                m3.metric("فحوصات الرسائل", len(df[df['scan_type'] == 'فحص رسالة/خبر']))
                c1, c2 = st.columns(2)
                with c1: st.plotly_chart(px.pie(df, names='risk_level', hole=0.4, template=tpl, title="مستويات الخطورة"), use_container_width=True)
                with c2: st.plotly_chart(px.bar(df['scan_type'].value_counts(), template=tpl, title="أنواع الفحوصات"), use_container_width=True)
                st.dataframe(df, use_container_width=True)