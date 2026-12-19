import sqlite3
import hashlib

# تشفير كلمات المرور لحماية بيانات المستخدمين
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# إنشاء قاعدة البيانات والجداول
def init_db():
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    
    # جدول المستخدمين والصلاحيات
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    ''')
    
    # جدول سجل الفحوصات لتحليل البيانات
    c.execute('''
        CREATE TABLE IF NOT EXISTS scan_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            scan_type TEXT NOT NULL,
            content TEXT NOT NULL,
            result TEXT NOT NULL,
            risk_level TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # حساب مدير النظام الافتراضي (admin / admin123)
    admin_pass = hash_password("admin123")
    c.execute('''
        INSERT OR IGNORE INTO users (username, password, role) 
        VALUES ('admin', ?, 'admin')
    ''', (admin_pass,))
    
    conn.commit()
    conn.close()

# تسجيل مستخدم جديد
def register_user(username, password):
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    try:
        c.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)', 
                  (username, hash_password(password), 'user'))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

# التحقق من تسجيل الدخول
def login_user(username, password):
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    c.execute('SELECT role FROM users WHERE username = ? AND password = ?', 
              (username, hash_password(password)))
    user = c.fetchone()
    conn.close()
    return user[0] if user else None

# حفظ نتيجة الفحص
def log_scan(username, scan_type, content, result, risk_level):
    conn = sqlite3.connect('hares.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO scan_logs (username, scan_type, content, result, risk_level)
        VALUES (?, ?, ?, ?, ?)
    ''', (username, scan_type, content, result, risk_level))
    conn.commit()
    conn.close()

init_db()
