import streamlit as st
import sqlite3, os, random, re
import pandas as pd
import plotly.express as px
import database as db
import ui_design as ui
import security_tools as tools

st.set_page_config(page_title="حارس - مركز الأمن السيبراني", page_icon="poster.png", layout="wide")

for k, v in [('logged_in', False), ('username', ''), ('role', ''), ('show_login', False), ('login_attempts', 0), ('lang', 'ar')]:
    if k not in st.session_state: st.session_state[k] = v

if 'cap1' not in st.session_state:
    st.session_state.cap1, st.session_state.cap2 = random.randint(2, 9), random.randint(1, 8)

lang = st.session_state.lang
tpl = ui.apply_theme(lang)
DEFAULT_API_KEY = ""

# 1. الواجهة الخارجية الاحترافية
if not st.session_state.logged_in and not st.session_state.show_login:
    c_stat, c_lang, c_theme = st.columns((2.5, 1, 1))
    with c_stat:
        st.markdown('<span class="status-badge">🟢 درع الحماية النشط (Hares SOC v3.0)</span>' if lang == 'ar' else '<span class="status-badge">🟢 Active Shield (Hares SOC v3.0)</span>', unsafe_allow_html=True)
    with c_lang:
        if st.button("🌐 English" if lang == 'ar' else "🌐 العربية", key="l_lang", use_container_width=True):
            st.session_state.lang = 'en' if lang == 'ar' else 'ar'; st.rerun()
    with c_theme:
        btn_lbl = ("☀️ نهاري" if st.session_state.dark_mode else "🌙 ليلي") if lang == 'ar' else ("☀️ Light" if st.session_state.dark_mode else "🌙 Dark")
        if st.button(btn_lbl, key="l_theme", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()

    if os.path.exists("poster.png"):
        _, col_img, _ = st.columns((1.6, 1, 1.6))
        with col_img: st.image("poster.png", use_container_width=True)

    st.markdown('<div class="hero-box"><div class="hero-icon">🛡️</div><h1>منصة حارس (Hares Cyber SOC)</h1><h3>درعك الذكي للأمن السيبراني وحماية الهاتف والمواطنة الرقمية</h3><p>منظومة متكاملة بالذكاء الاصطناعي لحماية الأسرة المصرية من الاختراق، التصيد الاحتيالي، والشائعات.</p></div>' if lang == 'ar' else '<div class="hero-box"><div class="hero-icon">🛡️</div><h1>Hares Cyber SOC Platform</h1><h3>Your AI Shield for Cybersecurity & Mobile Protection</h3><p>Comprehensive protection against phishing, account breaches, and misinformation.</p></div>', unsafe_allow_html=True)

    _, col_cta, _ = st.columns((1, 2, 1))
    with col_cta:
        if st.button("🚀 الدخول إلى مركز الحماية (تسجيل / حساب جديد)" if lang == 'ar' else "🚀 Enter Security Center", use_container_width=True):
            st.session_state.show_login = True; st.rerun()

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="pro-card"><h4><span class="anim-icon">📱</span>حارس الهاتف والطوارئ</h4><p>فحص أمان الواي فاي والأذونات وبروتوكول الطوارئ الفوري.</p></div>', unsafe_allow_html=True)
        st.markdown('<div class="pro-card"><h4><span class="anim-icon">🔐</span>تشفير وتأمين الحسابات</h4><p>توليد كلمات مرور قوية وفحص تسريب البريد الإلكتروني.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="pro-card"><h4><span class="radar-spin">📡</span>فحص الروابط العميق</h4><p>تحليل البنية التقنية للروابط وكشف مواقع التصيد.</p></div>', unsafe_allow_html=True)
        st.markdown('<div class="pro-card"><h4><span class="anim-icon">🧠</span>شهادة المواطنة الرقمية</h4><p>اختبار تفاعلي يمنحك شهادة اجتياز معتمدة.</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="pro-card"><h4><span class="anim-icon">🤖</span>ذكاء اصطناعي ورؤية حاسوبية</h4><p>تحليل الرسائل ولقطات الشاشة (Screenshots) فوراً.</p></div>', unsafe_allow_html=True)
        st.markdown('<div class="pro-card"><h4><span class="anim-icon">🔊</span>دعم صوتي شامل</h4><p>نطق التحذيرات باللغة العربية لكبار السن وذوي الهمم.</p></div>', unsafe_allow_html=True)

# 2. بوابة التسجيل والدخول المؤمّنة
elif not st.session_state.logged_in and st.session_state.show_login:
    c_back, c_lang, c_theme = st.columns((1.5, 1, 1))
    with c_back:
        if st.button("⬅️ الرئيسية" if lang == 'ar' else "⬅️ Home", use_container_width=True):
            st.session_state.show_login = False; st.rerun()
    with c_lang:
        if st.button("🌐 English" if lang == 'ar' else "🌐 العربية", key="auth_lang", use_container_width=True):
            st.session_state.lang = 'en' if lang == 'ar' else 'ar'; st.rerun()
    with c_theme:
        btn_lbl = ("☀️ نهاري" if st.session_state.dark_mode else "🌙 ليلي") if lang == 'ar' else ("☀️ Light" if st.session_state.dark_mode else "🌙 Dark")
        if st.button(btn_lbl, key="auth_theme", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()

    st.markdown('<div class="hero-box"><div class="hero-icon">🔐</div><h2>بوابة المصادقة المشددة (Zero-Trust)</h2><p>محمية بتشفير SHA-256، التحقق البشري (CAPTCHA)، وسياسة كلمات المرور القوية</p></div>', unsafe_allow_html=True)
    _, c2, _ = st.columns((1, 2.2, 1))
    with c2:
        if st.session_state.login_attempts >= 3:
            st.error("🚨 تم قفل الدخول مؤقتاً بعد 3 محاولات خاطئة لحماية الحساب!")
        else:
            t1, t2 = st.tabs(("🔐 تسجيل الدخول" if lang == 'ar' else "🔐 Login", "📝 إنشاء حساب مؤمّن" if lang == 'ar' else "📝 Secure Sign Up"))
            with t1:
                u = st.text_input("اسم المستخدم" if lang == 'ar' else "Username", key="lu")
                p = st.text_input("كلمة المرور" if lang == 'ar' else "Password", type="password", key="lp")
                cap = st.number_input(f"🛡️ التحقق البشري: {st.session_state.cap1} + {st.session_state.cap2} = ؟", step=1, key="cl")
                if st.button("تحقق ودخول" if lang == 'ar' else "Verify & Login", use_container_width=True):
                    if cap != (st.session_state.cap1 + st.session_state.cap2): st.warning("⚠️ إجابة التحقق البشري خاطئة!")
                    else:
                        role = db.login_user(u.strip(), p.strip())
                        if role:
                            st.session_state.logged_in, st.session_state.username, st.session_state.role = True, u.strip(), role
                            st.session_state.login_attempts = 0; st.rerun()
                        else:
                            st.session_state.login_attempts += 1; st.error(f"❌ بيانات غير صحيحة ({st.session_state.login_attempts}/3)")
            with t2:
                nu = st.text_input("اختر اسم مستخدم" if lang == 'ar' else "Username", key="ru")
                np = st.text_input("كلمة مرور قوية (8 أحرف + رقم + رمز @#$)" if lang == 'ar' else "Strong Password", type="password", key="rp")
                if np: st.progress(sum((len(np) >= 8, bool(re.search(r"[0-9]", np)), bool(re.search(r"[!@#$%^&*]", np)))) / 3)
                sq = st.selectbox("سؤال الأمان:", ("ما اسم مدينتك المفضلة؟", "ما اسم أول مدرسة؟"))
                sa = st.text_input("إجابة سؤال الأمان:", key="sa")
                cap_r = st.number_input(f"🛡️ التحقق البشري: {st.session_state.cap1} + {st.session_state.cap2} = ؟", step=1, key="cr")
                if st.button("إنشاء وتشفير الحساب", use_container_width=True):
                    strong = len(np) >= 8 and re.search(r"[0-9]", np) and re.search(r"[!@#$%^&*]", np)
                    if cap_r != (st.session_state.cap1 + st.session_state.cap2): st.warning("⚠️ إجابة التحقق البشري خاطئة!")
                    elif not strong: st.error("❌ كلمة المرور يجب أن تحتوي على 8 أحرف ورقم ورمز خاص (@#$).")
                    elif nu and sa and db.register_user(nu.strip(), np.strip(), sq, sa): st.success("✅ تم إنشاء وتشفير حسابك بنجاح!")
                    else: st.warning("⚠️ تأكد من البيانات أو اختر اسماً آخر.")

# 3. مركز العمليات الأمنية
else:
    st.markdown('<div class="hero-box"><h2>🛡️ مركز العمليات الأمنية الذكي - نظام حارس</h2><p>حماية شاملة للهاتف، الحسابات، والوعي الرقمي</p></div>', unsafe_allow_html=True)
    c_u, c_l, c_t, c_out = st.columns((2, 1, 1, 1))
    with c_u: st.info(f"👋 **{st.session_state.username}** ({'Admin 👑' if st.session_state.role == 'admin' else 'User 🛡️'})")
    with c_l:
        if st.button("🌐 EN" if lang == 'ar' else "🌐 عربي", key="m_lang", use_container_width=True):
            st.session_state.lang = 'en' if lang == 'ar' else 'ar'; st.rerun()
    with c_t:
        btn_lbl = ("☀️ نهاري" if st.session_state.dark_mode else "🌙 ليلي") if lang == 'ar' else ("☀️ Light" if st.session_state.dark_mode else "🌙 Dark")
        if st.button(btn_lbl, key="m_theme", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode; st.rerun()
    with c_out:
        if st.button("🚪 خروج" if lang == 'ar' else "🚪 Exit", use_container_width=True):
            st.session_state.logged_in, st.session_state.show_login = False, False; st.rerun()

    with st.expander("⚙️ إعدادات الذكاء الاصطناعي (مفتاح Gemini AI)"):
        api_key = st.text_input("Gemini API Key", value=DEFAULT_API_KEY, type="password")

    titles = ["📱 حارس الهاتف", "📡 فحص الروابط", "🤖 كاشف النصب والصور", "🔐 كلمات المرور والإيميل", "🧠 شهادة المواطنة"] + (["📊 مركز القيادة"] if st.session_state.role == 'admin' else [])
    tabs = st.tabs(titles)
    with tabs[0]: tools.render_mobile_guard(st.session_state.username, tpl, lang)
    with tabs[1]: tools.render_url_scanner(st.session_state.username, tpl, lang)
    with tabs[2]: tools.render_ai_detector(st.session_state.username, api_key, tpl, lang)
    with tabs[3]: tools.render_password_and_email(st.session_state.username, tpl, lang)
    with tabs[4]:
        st.subheader("🧠 اختبار الوعي السيبراني وشهادة الاجتياز")
        q1 = st.radio("1️⃣ طلب شخص يدعي أنه موظف بنك كود OTP منك:", ("أعطيه الكود", "أغلق المكالمة ولا أشاركه أبداً"))
        q2 = st.radio("2️⃣ أفضل حماية إضافية لحساباتك:", ("المصادقة الثنائية (2FA)", "كلمة مرور سهلة"))
    if st.button("إصدار الشهادة"):
            if q1.startswith("أغلق") and ("2FA" in q2):
                st.balloons()
                st.markdown(f'<div class="pro-card" style="text-align:center;"><h3>🎖️ شهادة مواطن رقمي آمن</h3><p>تُمنح إلى: <b>{st.session_state.username}</b></p><p>لاجتيازه معايير الأمن السيبراني ومكافحة الاحتيال بنجاح</p></div>', unsafe_allow_html=True)
            else:
                st.warning("حاول مرة أخرى للإجابة بشكل صحيح!")

    if st.session_state.role == 'admin':
        with tabs[5]:
            st.subheader("📊 مركز القيادة وتحليل البيانات (Admin SOC)")
            conn = sqlite3.connect('hares.db')
            df = pd.read_sql_query("SELECT * FROM scan_logs", conn)
            conn.close()
            if not df.empty:
                m1, m2, m3 = st.columns(3)
                m1.metric("إجمالي العمليات", len(df))
                m2.metric("فحوصات الروابط والهاتف", len(df[df['scan_type'].isin(['فحص رابط', 'فحص الهاتف'])]))
                m3.metric("فحوصات الذكاء الاصطناعي", len(df[~df['scan_type'].isin(['فحص رابط', 'فحص الهاتف'])]))
                c1, c2 = st.columns(2)
                with c1:
                    st.plotly_chart(px.pie(df, names='risk_level', hole=0.4, template=tpl, title="مستويات الخطورة"), use_container_width=True)
                with c2:
                    st.plotly_chart(px.bar(df['scan_type'].value_counts(), template=tpl, title="الخدمات المستخدمة"), use_container_width=True)
                st.dataframe(df, use_container_width=True)
                st.download_button("📥 تحميل التقرير الأمني (CSV)", data=df.to_csv(index=False).encode('utf-8-sig'), file_name="hares_soc_report.csv", mime="text/csv")
