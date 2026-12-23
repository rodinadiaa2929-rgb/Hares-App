import streamlit as st
import sqlite3, io, re, os
import pandas as pd
import plotly.express as px
from PIL import Image
from gtts import gTTS
import google.generativeai as genai
import database as db
import ui_design as ui

st.set_page_config(page_title="حارس - للأمن السيبراني", page_icon="poster.png", layout="wide")
DEFAULT_API_KEY = ""
tpl = ui.apply_theme()

if 'logged_in' not in st.session_state:
    st.session_state.logged_in, st.session_state.username, st.session_state.role = False, "", ""
if 'show_login' not in st.session_state:
    st.session_state.show_login = False

def tts_audio(text):
    tts = gTTS(text=re.sub(r'[*#🚨✅⚠️•-]', '', text), lang='ar')
    fp = io.BytesIO()
    tts.write_to_fp(fp)
    fp.seek(0)
    return fp

# --- 1. الواجهة الخارجية الترحيبية للمشروع ---
if not st.session_state.logged_in and not st.session_state.show_login:
    _, c_theme = st.columns((3, 1))
    with c_theme:
        btn_lbl = "☀️ الوضع النهاري" if st.session_state.dark_mode else "🌙 الوضع الليلي"
        if st.button(btn_lbl, key="landing_theme", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

    if os.path.exists("poster.png"):
        _, col_img, _ = st.columns((1.5, 1, 1.5))
        with col_img:
            st.image("poster.png", use_container_width=True)

    st.markdown("""
        <div class="main-header">
            <h1>🛡️ منصة حارس (Hares AI)</h1>
            <h3>درعك الذكي للأمن السيبراني والمواطنة الرقمية</h3>
            <p>منصة عربية متكاملة لحماية الأسرة المصرية من الروابط الخبيثة، رسائل النصب، والشائعات بالذكاء الاصطناعي والرؤية الحاسوبية.</p>
        </div>
    """, unsafe_allow_html=True)

    _, col_cta, _ = st.columns((1, 2, 1))
    with col_cta:
        if st.button("🚀 ابدأ الحماية الآن (تسجيل الدخول / حساب جديد)", use_container_width=True):
            st.session_state.show_login = True
            st.rerun()

    st.markdown("### ✨ التقنيات المتقدمة في نظام حارس")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="feature-card"><h4>🔗 الفحص السيبراني العميق للروابط</h4><p>تحليل بنية الروابط، التشفير (SSL)، النطاقات المزيفة، وروابط التصيد الاحتيالي.</p></div>', unsafe_allow_html=True)
        st.markdown('<div class="feature-card"><h4>🔊 إمكانية الوصول الصوتية</h4><p>تحويل نتائج التحليل والتحذيرات إلى صوت عربي مسموع لكبار السن وذوي الهمم.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="feature-card"><h4>📸 فحص الصور والرسائل بالذكاء الاصطناعي</h4><p>قراءة لقطات الشاشة (Screenshots) والنصوص باللهجة المصرية لكشف الخدع البنكية فوراً.</p></div>', unsafe_allow_html=True)
        st.markdown('<div class="feature-card"><h4>📊 لوحة تحليل البيانات والتقارير</h4><p>رصد التهديدات في قاعدة بيانات مشفرة وتصدير تقارير إحصائية لدعم اتخاذ القرار.</p></div>', unsafe_allow_html=True)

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

    st.markdown('<div class="main-header"><h2>🔐 بوابة الدخول الآمن - منصة حارس</h2><p>تشفير كامل لبيانات المستخدمين بتقنية SHA-256</p></div>', unsafe_allow_html=True)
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

# --- 3. لوحة التحكم الرئيسية بعد الدخول ---
else:
    st.markdown('<div class="main-header"><h2>🛡️ مركز العمليات الأمنية الذكي - حارس</h2><p>تحليل متقدم مدعوم بالذكاء الاصطناعي والرؤية الحاسوبية</p></div>', unsafe_allow_html=True)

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

    titles = ["🔗 فحص الروابط العميق", "💬 كاشف النصب والصور (AI)", "🔑 كلمة المرور", "🎓 أكاديمية الوعي"] + (["📊 لوحة البيانات والتقارير"] if st.session_state.role == 'admin' else [])
    tabs = st.tabs(titles)

    # 1. الفحص السيبراني العميق للروابط
    with tabs[0]:
        st.subheader("🔗 الفحص السيبراني المتقدم للروابط")
        url = st.text_input("الصق الرابط هنا لتحليله:")
        if st.button("بدء الفحص العميق"):
            if url:
                reasons = []
                sc = 10
                if not url.startswith("https://"):
                    sc += 45
                    reasons.append("❌ الرابط غير مشفر (لا يستخدم بروتوكول HTTPS الآمن).")
                if "@" in url:
                    sc += 35
                    reasons.append("❌ يحتوي على رمز (@) المستخدم لإخفاء الوجهة الحقيقية للموقع.")
                if re.search(r"\d+\.\d+\.\d+\.\d+", url):
                    sc += 40
                    reasons.append("❌ يستخدم عنوان IP رقمي بدلاً من اسم نطاق رسمي.")
                if len(url) > 75:
                    sc += 15
                    reasons.append("⚠️ الرابط طويل بشكل غير معتاد لإخفاء مسارات التتبع.")
                bad_words = ("free", "win", "prize", "bank", "login", "verify", "bit.ly", "tinyurl", "هدية", "اربح", "تحديث")
                if any(w in url.lower() for w in bad_words):
                    sc += 35
                    reasons.append("⚠️ يحتوي على كلمات تصيد احتيالي شائعة.")

                sc = min(sc, 98)
                if sc >= 70:
                    risk, msg = "مرتفع", "🚨 خطر شديد! هذا الرابط يحمل مؤشرات تصيد احتيالي عالية الخطورة."
                elif sc >= 40:
                    risk, msg = "متوسط", "⚠️ تحذير! الرابط مشبوه ويُنصح بعدم إدخال أي بيانات شخصية فيه."
                else:
                    risk, msg = "منخفض", "✅ الرابط اجتاز الفحص السيبراني ويبدو آمناً مبدئياً."
                    reasons.append("✅ يستخدم تشفير SSL ولا يحتوي على أنماط خداع معروفة.")

                c1, c2 = st.columns((1.2, 1))
                with c1:
                    if risk == "منخفض": st.success(msg)
                    elif risk == "متوسط": st.warning(msg)
                    else: st.error(msg)
                    for r in reasons:
                        st.write(r)
                    st.audio(tts_audio(msg), format="audio/mp3")
                with c2:
                    ui.draw_gauge(sc, tpl)
                db.log_scan(st.session_state.username, "فحص رابط عميق", url, msg, risk)

    # 2. كاشف النصب والصور بالذكاء الاصطناعي (Vision + Text)
    with tabs[1]:
        st.subheader("💬 فحص الرسائل ولقطات الشاشة بالذكاء الاصطناعي")
        mode = st.radio("اختر طريقة الفحص:", ("📝 لصق نص الرسالة", "📸 رفع صورة محادثة (Screenshot)"), horizontal=True)
        
        if mode == "📝 لصق نص الرسالة":
            txt_in = st.text_area("الصق نص الرسالة أو الخبر هنا:")
            if st.button("تحليل النص بالذكاء الاصطناعي"):
                if txt_in:
                    with st.spinner("جاري التحليل الذكي..."):
                        if api_key:
                            try:
                                genai.configure(api_key=api_key)
                                res = genai.GenerativeModel('gemini-1.5-flash').generate_content(f"خبير أمن سيبراني مصري: حلل هذا النص في 3 نقاط مختصرة بالعربية (الحكم، أسلوب الخداع، النصيحة): {txt_in}").text
                                risk, sc = "تحليل ذكي (AI)", (88 if any(w in res for w in ("نصب", "احتيال", "شائعة", "خطر", "تجنب")) else 18)
                            except Exception as e:
                                res, risk, sc = f"⚠️ خطأ في الاتصال: {e}", "خطأ", 50
                        else:
                            if any(w in txt_in for w in ("كود", "OTP", "مبروك", "جائزة", "البريد", "فودافون كاش", "انستا باي")):
                                risk, sc, res = "مرتفع", 92, "🚨 تحذير شديد: رسالة نصب واضحة! لا تشارك أي أكواد سرية."
                            else:
                                risk, sc, res = "منخفض", 15, "✅ النص يبدو آمناً مبدئياً."
                        c1, c2 = st.columns((1.3, 1))
                        with c1:
                                                        st.info(res)
                        st.audio(tts_audio(res), format="audio/mp3")
                        with c2:
                            ui.draw_gauge(sc, tpl)
                        db.log_scan(st.session_state.username, "فحص رسالة", txt_in, res, risk)
            else:
             img_file = st.file_uploader("ارفع لقطة شاشة (Screenshot) للرسالة المشبوهة:", type=("png", "jpg", "jpeg"))
            if img_file and st.button("تحليل الصورة بالرؤية الحاسوبية"):
                img = Image.open(img_file)
                st.image(img, width=300)
                if api_key:
                    with st.spinner("جاري قراءة الصورة وتحليلها بالذكاء الاصطناعي..."):
                        try:
                            genai.configure(api_key=api_key)
                            model = genai.GenerativeModel('gemini-1.5-flash')
                            res = model.generate_content(["اقرأ هذه المحادثة وحللها كخبير أمن سيبراني مصري: هل هي محاولة نصب إلكتروني أم آمنة؟ ولماذا؟ باختصار بالعربية.", img]).text
                            risk, sc = "فحص صورة (AI Vision)", (88 if any(w in res for w in ("نصب", "احتيال", "خطر", "تجنب")) else 20)
                        except Exception as e:
                            res, risk, sc = f"⚠️ خطأ في تحليل الصورة: {e}", "خطأ", 50
                else:
                    res, risk, sc = "⚠️ يرجى إدخال مفتاح Gemini AI في الإعدادات بالأعلى لتفعيل ميزة قراءة وتحليل الصور.", "تنبيه", 50
                c1, c2 = st.columns((1.3, 1))
                with c1:
                    st.info(res)
                    st.audio(tts_audio(res), format="audio/mp3")
                with c2:
                    ui.draw_gauge(sc, tpl)
                db.log_scan(st.session_state.username, "فحص صورة (AI)", img_file.name, res, risk)

    # 3. فاحص كلمة المرور
    with tabs[2]:
        st.subheader("🔑 فاحص قوة كلمة المرور")
        pw = st.text_input("اكتب كلمة مرور لاختبارها:", type="password")
        if pw:
            s = sum((len(pw) >= 8, bool(re.search(r"[A-Z]", pw)), bool(re.search(r"[0-9]", pw)), bool(re.search(r"[!@#$%^&*]", pw))))
            st.progress(s / 4)
            if s == 4: st.success("💪 كلمة مرور قوية جداً ويصعب اختراقها!")
            elif s >= 2: st.warning("⚠️ متوسطة: أضف أحرفاً كبيرة وأرقاماً ورموزاً خاصة.")
            else: st.error("🚨 ضعيفة جداً وسهلة الاختراق!")

    # 4. أكاديمية الوعي
    with tabs[3]:
        st.subheader("🎓 أكاديمية المواطنة الرقمية")
        v1, v2 = st.columns(2)
        with v1: st.video("https://youtube.com")
        with v2:
            st.markdown('<div class="feature-card">1️⃣ <b>المصادقة الثنائية (2FA):</b> فعّلها دائماً لحماية حساباتك من الاختراق.</div>', unsafe_allow_html=True)
            st.markdown('<div class="feature-card">2️⃣ <b>مكافحة الشائعات:</b> تحقق من المصادر الرسمية قبل مشاركة أي خبر.</div>', unsafe_allow_html=True)
            st.markdown('<div class="feature-card">3️⃣ <b>حماية الأكواد السرية (OTP):</b> لا تشارك كود التحقق مع أي شخص يدعي أنه موظف بنك.</div>', unsafe_allow_html=True)

    # 5. لوحة البيانات وتصدير التقارير
    if st.session_state.role == 'admin':
        with tabs[4]:
            st.subheader("📊 لوحة تحليل البيانات وتصدير التقارير (Admin)")
            conn = sqlite3.connect('hares.db')
            df = pd.read_sql_query("SELECT * FROM scan_logs", conn)
            conn.close()
            if not df.empty:
                m1, m2, m3 = st.columns(3)
                m1.metric("إجمالي الفحوصات", len(df))
                m2.metric("فحوصات الروابط", len(df[df['scan_type'].str.contains('رابط')]))
                m3.metric("فحوصات الرسائل والصور", len(df[~df['scan_type'].str.contains('رابط')]))
                c1, c2 = st.columns(2)
                with c1: st.plotly_chart(px.pie(df, names='risk_level', hole=0.4, template=tpl, title="توزيع مستويات الخطورة"), use_container_width=True)
                with c2: st.plotly_chart(px.bar(df['scan_type'].value_counts(), template=tpl, title="أنواع الفحوصات المنفذة"), use_container_width=True)
                st.dataframe(df, use_container_width=True)
                csv_data = df.to_csv(index=False).encode('utf-8-sig')
                st.download_button("📥 تحميل التقرير الأمني الشامل (Excel / CSV)", data=csv_data, file_name="hares_security_report.csv", mime="text/csv")
