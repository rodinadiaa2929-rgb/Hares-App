import sqlite3, hashlib
from datetime import datetime

def hash_txt(t):
    return hashlib.sha256(t.encode()).hexdigest()

def init_db():
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users_pro (
        email TEXT PRIMARY KEY, full_name TEXT, password TEXT, role TEXT, created_at TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS scan_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, scan_type TEXT,
        target TEXT, result TEXT, risk_level TEXT, timestamp TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS reported_links (
        url TEXT PRIMARY KEY, report_count INTEGER, status TEXT, last_seen TEXT)''')
    c.execute("SELECT * FROM users_pro WHERE email='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users_pro VALUES (?, ?, ?, ?, ?)",
                  ('admin', 'مدير النظام', hash_txt('admin123'), 'admin', datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()

def register_user(full_name, email, password):
    try:
        conn = sqlite3.connect('hares.db')
        c = conn.cursor()
        c.execute("INSERT INTO users_pro VALUES (?, ?, ?, ?, ?)",
                  (email.strip().lower(), full_name.strip(), hash_txt(password), 'user', datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit(); conn.close()
        return True
    except:
        return False

def login_user(email, password):
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    c.execute("SELECT full_name, role FROM users_pro WHERE email=? AND password=?", (email.strip().lower(), hash_txt(password)))
    r = c.fetchone(); conn.close()
    return r if r else (None, None)

def log_scan(u, stype, target, res, risk):
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    c.execute("INSERT INTO scan_logs (username, scan_type, target, result, risk_level, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
              (u, stype, target, res, risk, datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit(); conn.close()

def track_url(url, is_bad):
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("SELECT report_count FROM reported_links WHERE url=?", (url,))
    row = c.fetchone()
    cnt = (row[0] + 1) if row else 1
    status = "🚨 محظور وبلاغ تلقائي" if (is_bad and cnt >= 2) else ("⚠️ قيد المراقبة" if is_bad else "✅ آمن")
    if row:
        c.execute("UPDATE reported_links SET report_count=?, status=?, last_seen=? WHERE url=?", (cnt, status, now, url))
    else:
        c.execute("INSERT INTO reported_links VALUES (?, ?, ?, ?)", (url, cnt, status, now))
    conn.commit(); conn.close()
    return cnt, status

init_db()
