import streamlit as st
import re, io, random, string
from PIL import Image
from gtts import gTTS
import google.generativeai as genai
import database as db
import ui_design as ui

def tts_audio(text, lang="ar"):
    clean = re.sub(r'[*#🚨✅⚠️•-]', '', text)
    tts = gTTS(text=clean, lang='ar' if lang == 'ar' else 'en')
    fp = io.BytesIO()
    tts.write_to_fp(fp)
    fp.seek(0)
    return fp

def render_mobile_guard(username, tpl, lang="ar"):
    st.subheader("📱 درع حماية الهاتف الذكي والاستجابة للطوارئ (Mobile Guard)" if lang == "ar" else "📱 Mobile Device Shield & Emergency SOS")
    st.info("يقوم هذا النظام بفحص أمان اتصال هاتفك، تدقيق صلاحيات التطبيقات الخطرة، وتفعيل بروتوكول الحماية الفورية." if lang == "ar" else "Scans mobile connection, audits risky app permissions, and activates emergency lockdown.")
    c1, c2 = st.columns((1.2, 1))
    with c1:
        wifi_type = st.selectbox("1️⃣ نوع شبكة الاتصال الحالية:" if lang == "ar" else "1️⃣ Network Type:",
                                 ("بيانات الهاتف (4G / 5G)", "واي فاي منزلي مشفر (WPA2)", "واي فاي عام مفتوح (كافيه / مول)"))
        perms = st.multiselect("2️⃣ صلاحيات مشبوهة طلبتها تطبيقات مؤخراً:" if lang == "ar" else "2️⃣ Suspicious Permissions:",
                               ("قراءة رسائل SMS والأكواد", "إمكانية الوصول (Accessibility)", "تثبيت تطبيقات خارجية (APK)", "الكاميرا والميكروفون في الخلفية"))
        if st.button("🛡️ فحص أمان الهاتف الآن" if lang == "ar" else "🛡️ Scan Mobile", use_container_width=True):
            sc, alerts = 15, []
            if "عام" in wifi_type:
                sc += 35; alerts.append("⚠️ الواي فاي العام غير مشفر؛ تجنب فتح التطبيقات البنكية عليه.")
            if perms:
                sc += len(perms) * 20; alerts.append("🚨 تحذير خطير: هذه الصلاحيات تُستخدم في برمجيات التجسس! احذف التطبيق فوراً.")
            sc = min(sc, 98)
            risk = "مرتفع" if sc >= 65 else ("متوسط" if sc >= 40 else "منخفض")
            msg = "🚨 هاتفك في حالة خطر ويحتاج إجراءات فورية!" if risk == "مرتفع" else ("⚠️ توجد تنبيهات أمنية." if risk == "متوسط" else "✅ إعدادات هاتفك آمنة.")
            (st.error(msg) if risk == "مرتفع" else (st.warning(msg) if risk == "متوسط" else st.success(msg)))
            for a in alerts: st.write(a)
            st.audio(tts_audio(msg, lang), format="audio/mp3")
            with c2: ui.draw_gauge(sc, tpl, lang)
            db.log_scan(username, "فحص الهاتف", wifi_type, msg, risk)

    with st.expander("🚨 بروتوكول الطوارئ الفوري (SOS) — اضغط هنا إذا شككت باختراق هاتفك!"):
        st.error("نفّذ هذه الخطوات الخمس فوراً لقطع اتصال المخترق وحماية حساباتك:")
        for s in ("1️⃣ فعّل وضع الطيران (Airplane Mode) فوراً لفصل الإنترنت.",
                  "2️⃣ احذف أي تطبيق غريب تم تثبيته خارج المتجر الرسمي.",
                  "3️⃣ اطلب الكود `##002#` لإلغاء أي تحويل سري للمكالمات والرسائل.",
                  "4️⃣ غيّر كلمات المرور من جهاز آمن وفعّل المصادقة الثنائية (2FA).",
                  "5️⃣ تواصل مع مباحث الإنترنت المصرية على الخط الساخن **108**."):
            st.markdown(f'<div class="pro-card">{s}</div>', unsafe_allow_html=True)

def render_url_scanner(username, tpl, lang="ar"):
    st.subheader("📡 الفحص السيبراني العميق للروابط" if lang == "ar" else "📡 Deep Cyber URL Scanner")
    url = st.text_input("الصق الرابط هنا:" if lang == "ar" else "Paste URL here:")
    if st.button("بدء الفحص" if lang == "ar" else "Scan URL"):
        if url:
            reasons, sc = [], 10
            if not url.startswith("https://"): sc += 45; reasons.append("❌ يفتقد لبروتوكول التشفير الآمن (HTTPS).")
            if "@" in url: sc += 35; reasons.append("❌ يحتوي على رمز (@) للتمويه.")
            if re.search(r"\d+\.\d+\.\d+\.\d+", url): sc += 40; reasons.append("❌ يستخدم عنوان IP رقمي بدلاً من نطاق رسمي.")
            if any(w in url.lower() for w in ("free", "win", "prize", "bank", "login", "verify", "bit.ly", "هدية", "اربح")):
                sc += 35; reasons.append("⚠️ يحتوي على كلمات تصيد احتيالي شائعة.")
            sc = min(sc, 98)
            if sc >= 70: risk, msg = "مرتفع", "🚨 خطر شديد! الرابط يحمل مؤشرات تصيد احتيالي."
            elif sc >= 40: risk, msg = "متوسط", "⚠️ تحذير! الرابط مشبوه."
            else: risk, msg = "منخفض", "✅ الرابط مشفر وآمن مبدئياً."; reasons.append("✅ يستخدم تشفير SSL.")
            c1, c2 = st.columns((1.2, 1))
            with c1:
                (st.success(msg) if risk == "منخفض" else (st.warning(msg) if risk == "متوسط" else st.error(msg)))
                for r in reasons: st.write(r)
                st.audio(tts_audio(msg, lang), format="audio/mp3")
            with c2: ui.draw_gauge(sc, tpl, lang)
            db.log_scan(username, "فحص رابط", url, msg, risk)

def render_ai_detector(username, api_key, tpl, lang="ar"):
    st.subheader("🤖 كاشف رسائل النصب ولقطات الشاشة (AI)" if lang == "ar" else "🤖 AI Scam & Screenshot Detector")
    opt1 = "📝 نص رسالة أو خبر" if lang == "ar" else "📝 Text Message"
    opt2 = "📸 لقطة شاشة (Screenshot)" if lang == "ar" else "📸 Screenshot"
    mode = st.radio("طريقة الفحص:" if lang == "ar" else "Mode:", (opt1, opt2), horizontal=True)
    if mode == opt1:
        txt_in = st.text_area("انسخ الرسالة المشبوهة هنا:" if lang == "ar" else "Paste message:")
        if st.button("تحليل النص" if lang == "ar" else "Analyze"):
            if txt_in:
                with st.spinner("جاري التحليل..."):
                    if api_key:
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(f"خبير أمن سيبراني: حلل هذا النص باختصار بالعربية: {txt_in}").text
                            risk, sc = "تحليل ذكي", (88 if any(w in res.lower() for w in ("نصب", "احتيال", "خطر", "scam")) else 18)
                        except Exception as e: res, risk, sc = f"⚠️ Error: {e}", "خطأ", 50
                    else:
                        if any(w in txt_in.lower() for w in ("كود", "otp", "مبروك", "جائزة", "البريد", "فودافون كاش", "انستا باي")):
                            risk, sc, res = "مرتفع", 92, "🚨 تحذير شديد: محاولة نصب إلكتروني واضحة! لا تشارك أي أكواد."
                        else: risk, sc, res = "منخفض", 15, "✅ النص يبدو آمناً مبدئياً."
                    c1, c2 = st.columns((1.3, 1))
                    with c1: st.info(res); st.audio(tts_audio(res, lang), format="audio/mp3")
                    with c2: ui.draw_gauge(sc, tpl, lang)
                    db.log_scan(username, "فحص رسالة", txt_in, res, risk)
    else:
        img_file = st.file_uploader("ارفع صورة المحادثة (PNG / JPG):" if lang == "ar" else "Upload Image:", type=("png", "jpg", "jpeg"))
        if img_file is not None:
            img = Image.open(img_file)
            st.image(img, width=260)
            if st.button("تحليل الصورة" if lang == "ar" else "Analyze Image"):
                if api_key:
                    with st.spinner("جاري قراءة الصورة..."):
                        try:
                            genai.configure(api_key=api_key)
                            res = genai.GenerativeModel('gemini-1.5-flash').generate_content(["اقرأ هذه المحادثة وحللها كخبير أمن سيبراني هل هي نصب أم آمنة؟ باختصار بالعربية.", img]).text
                            risk, sc = "فحص صورة", (88 if any(w in res.lower() for w in ("نصب", "احتيال", "خطر", "scam")) else 20)
                        except Exception as e: res, risk, sc = f"⚠️ Error: {e}", "خطأ", 50
                else: res, risk, sc = "⚠️ أدخل مفتاح Gemini AI في الإعدادات بالأعلى لتفعيل تحليل الصور.", "تنبيه", 50
                c1, c2 = st.columns((1.3, 1))
                with c1: st.info(res); st.audio(tts_audio(res, lang), format="audio/mp3")
                with c2: ui.draw_gauge(sc, tpl, lang)
                db.log_scan(username, "فحص صورة", img_file.name, res, risk)

def render_password_and_email(username, tpl, lang="ar"):
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🔐 فاحص ومولّد كلمات المرور" if lang == "ar" else "🔐 Password Tools")
        pw = st.text_input("اختبر كلمة مرور:" if lang == "ar" else "Test Password:", type="password")
        if pw:
            s = sum((len(pw) >= 8, bool(re.search(r"[A-Z]", pw)), bool(re.search(r"[0-9]", pw)), bool(re.search(r"[!@#$%^&*]", pw))))
            st.progress(s / 4)
            st.write("💪 قوية جداً" if s == 4 else ("⚠️ متوسطة" if s >= 2 else "🚨 ضعيفة جداً"))
        length = st.slider("طول كلمة المرور:" if lang == "ar" else "Length:", 10, 20, 14)
        if st.button("⚡ توليد كلمة مرور قوية" if lang == "ar" else "⚡ Generate Password"):
            st.code("".join(random.choice(string.ascii_letters + string.digits + "@#$%&*!") for _ in range(length)), language="text")
    with c2:
        st.subheader("📧 فاحص أمان البريد الإلكتروني" if lang == "ar" else "📧 Email Audit")
        email_in = st.text_input("أدخل بريدك الإلكتروني:" if lang == "ar" else "Enter Email:")
        if st.button("فحص البريد" if lang == "ar" else "Audit Email"):
            if "@" in email_in and "." in email_in:
                domain = email_in.split("@")[-1].lower()
                trusted = ("gmail.com", "outlook.com", "hotmail.com", "yahoo.com", "icloud.com", "edu.eg", "gov.eg")
                sc, risk = (22, "منخفض") if domain in trusted else (65, "متوسط")
                msg = f"✅ النطاق ({domain}) موثوق، فعّل المصادقة الثنائية." if domain in trusted else f"⚠️ النطاق ({domain}) غير شائع؛ تجنب تكرار كلمة المرور."
                (st.success(msg) if risk == "منخفض" else st.warning(msg))
                ui.draw_gauge(sc, tpl, lang)
                db.log_scan(username, "فحص بريد", email_in, msg, risk)
