import sqlite3
import hashlib
from datetime import datetime

def hash_text(text):
    return hashlib.sha256(text.encode()).hexdigest()

def init_db():
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users_v2 (
                    username TEXT PRIMARY KEY, password TEXT, role TEXT,
                    sec_question TEXT, sec_answer TEXT, created_at TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS scan_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, scan_type TEXT,
                    target TEXT, result TEXT, risk_level TEXT, timestamp TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS reported_links (
                    url TEXT PRIMARY KEY, report_count INTEGER, status TEXT, last_seen TEXT)''')
    c.execute("SELECT * FROM users_v2 WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users_v2 VALUES (?, ?, ?, ?, ?, ?)",
                  ('admin', hash_text('admin123'), 'admin', 'School', hash_text('egypt'), datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()

def register_user(username, password, sec_q, sec_a):
    try:
        conn = sqlite3.connect('hares.db')
        c = conn.cursor()
        c.execute("INSERT INTO users_v2 VALUES (?, ?, ?, ?, ?, ?)",
                  (username, hash_text(password), 'user', sec_q, hash_text(sec_a.strip().lower()), datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit(); conn.close()
        return True
    except:
        return False

def login_user(username, password):
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    c.execute("SELECT role FROM users_v2 WHERE username=? AND password=?", (username, hash_text(password)))
    row = c.fetchone(); conn.close()
    return row[0] if row else None

def log_scan(username, scan_type, target, result, risk_level):
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    c.execute("INSERT INTO scan_logs (username, scan_type, target, result, risk_level, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
              (username, scan_type, target, result, risk_level, datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit(); conn.close()

def track_and_report_url(url, is_dangerous):
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("SELECT report_count, status FROM reported_links WHERE url=?", (url,))
    row = c.fetchone()
    if row:
        new_count = row[0] + 1
        status = "🚨 محظور وبلاغ تلقائي (انتشار خطير)" if (is_dangerous and new_count >= 2) else ("⚠️ قيد المراقبة" if is_dangerous else "✅ آمن")
        c.execute("UPDATE reported_links SET report_count=?, status=?, last_seen=? WHERE url=?", (new_count, status, now, url))
    else:
        new_count = 1
        status = "⚠️ تم رصده وإبلاغ الإدارة" if is_dangerous else "✅ آمن"
        c.execute("INSERT INTO reported_links VALUES (?, ?, ?, ?)", (url, new_count, status, now))
    conn.commit(); conn.close()
    return new_count, status

init_db()
