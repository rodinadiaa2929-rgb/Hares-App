import sqlite3, hashlib
from datetime import datetime

def hash_txt(t):
    return hashlib.sha256(t.encode()).hexdigest()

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
                  ('admin', hash_txt('admin123'), 'admin', 'School', hash_txt('egypt'), datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()

def register_user(u, p, sq, sa):
    try:
        conn = sqlite3.connect('hares.db')
        c = conn.cursor()
        c.execute("INSERT INTO users_v2 VALUES (?, ?, ?, ?, ?, ?)",
                  (u, hash_txt(p), 'user', sq, hash_txt(sa.strip().lower()), datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit(); conn.close()
        return True
    except:
        return False

def login_user(u, p):
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    c.execute("SELECT role FROM users_v2 WHERE username=? AND password=?", (u, hash_txt(p)))
    r = c.fetchone(); conn.close()
    return r[0] if r else None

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
