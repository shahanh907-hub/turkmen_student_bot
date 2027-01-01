import sqlite3
import datetime
import os

DB_PATH = os.getenv("DATABASE_PATH", "bot.db")

def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = connect_db()
    cur = conn.cursor()
    
    # Пользователи
    cur.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        username TEXT,
        first_name TEXT,
        registered_date TEXT,
        language TEXT NOT NULL DEFAULT 'ru'
    )
    ''')
    
    # Чёрный список
    cur.execute('''
    CREATE TABLE IF NOT EXISTS blacklist (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tg_login TEXT,
        reason TEXT,
        added_by INTEGER,
        date TEXT
    )
    ''')
    
    # Поездки
    cur.execute('''
    CREATE TABLE IF NOT EXISTS trips (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        trip_text TEXT,
        contacts TEXT,
        created_date TEXT
    )
    ''')
    
    # Жильё
    cur.execute('''
    CREATE TABLE IF NOT EXISTS housing (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        housing_text TEXT,
        contacts TEXT,
        created_date TEXT
    )
    ''')
    
    # Обмен валют - белый список
    cur.execute('''
    CREATE TABLE IF NOT EXISTS exchangers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        city TEXT,
        contact TEXT,
        rates TEXT,
        reviews INTEGER DEFAULT 0,
        rating REAL DEFAULT 0,
        added_by INTEGER,
        verified INTEGER DEFAULT 0,
        date TEXT
    )
    ''')
    
    # Обмен валют - чёрный список
    cur.execute('''
    CREATE TABLE IF NOT EXISTS scam_exchangers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        contact TEXT,
        reason TEXT,
        added_by INTEGER,
        date TEXT
    )
    ''')
    
    # Отзывы об обменниках
    cur.execute('''
    CREATE TABLE IF NOT EXISTS exchanger_reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        exchanger_id INTEGER,
        user_id INTEGER,
        rating INTEGER,
        comment TEXT,
        date TEXT
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS ads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        ad_text TEXT,
        ad_type TEXT,
        created_date TEXT,
        views INTEGER DEFAULT 0
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS reposted_ads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        ad_text TEXT,
        reposted_date TEXT,
        status TEXT DEFAULT 'новое'
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS channel_posts (
        post_id INTEGER PRIMARY KEY,
        title TEXT,
        content TEXT,
        category TEXT,
        date TEXT
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS job_posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        description TEXT NOT NULL,
        contact TEXT NOT NULL,
        created_date TEXT NOT NULL
    )
    ''')

    user_columns = {row["name"] for row in cur.execute("PRAGMA table_info(users)")}
    if "language" not in user_columns:
        cur.execute("ALTER TABLE users ADD COLUMN language TEXT NOT NULL DEFAULT 'ru'")

    cur.execute('''
    CREATE TABLE IF NOT EXISTS community_posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kind TEXT NOT NULL CHECK (kind IN ('event', 'contact')),
        title TEXT NOT NULL,
        details TEXT NOT NULL,
        event_date TEXT,
        contact TEXT NOT NULL,
        submitted_by INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending'
            CHECK (status IN ('pending', 'approved', 'rejected')),
        submitted_at TEXT NOT NULL,
        reviewed_by INTEGER,
        reviewed_at TEXT
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS contact_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        contact_name TEXT NOT NULL,
        details TEXT NOT NULL,
        reported_by INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending'
            CHECK (status IN ('pending', 'reviewed')),
        created_at TEXT NOT NULL,
        reviewed_by INTEGER,
        reviewed_at TEXT
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS university_announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        university TEXT NOT NULL,
        title TEXT NOT NULL,
        details TEXT NOT NULL,
        source_url TEXT NOT NULL,
        submitted_by INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending'
            CHECK (status IN ('pending', 'approved', 'rejected')),
        submitted_at TEXT NOT NULL,
        reviewed_by INTEGER,
        reviewed_at TEXT
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS reminders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        due_date TEXT NOT NULL,
        sent_7_days INTEGER NOT NULL DEFAULT 0,
        sent_1_day INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ База данных инициализирована")

def add_user(user_id, username, first_name):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('SELECT user_id FROM users WHERE user_id = ?', (user_id,))
    if not cur.fetchone():
        cur.execute('''
        INSERT INTO users (user_id, username, first_name, registered_date)
        VALUES (?, ?, ?, ?)
        ''', (user_id, username, first_name, datetime.datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_user(user_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('SELECT username FROM users WHERE user_id = ?', (user_id,))
    user = cur.fetchone()
    conn.close()
    return user

def add_to_blacklist(tg_login, reason, added_by):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    INSERT INTO blacklist (tg_login, reason, added_by, date)
    VALUES (?, ?, ?, ?)
    ''', (tg_login, reason, added_by, datetime.datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_recent_blacklist(limit=5):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('SELECT tg_login, reason FROM blacklist ORDER BY id DESC LIMIT ?', (limit,))
    items = cur.fetchall()
    conn.close()
    return items

def check_user_in_blacklist(tg_login):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('SELECT COUNT(*), GROUP_CONCAT(reason, " | ") FROM blacklist WHERE tg_login = ?', (tg_login,))
    result = cur.fetchone()
    conn.close()
    return result

def add_trip(user_id, trip_text, contacts):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    INSERT INTO trips (user_id, trip_text, contacts, created_date)
    VALUES (?, ?, ?, ?)
    ''', (user_id, trip_text, contacts, datetime.datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_all_trips(limit=10):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    SELECT user_id, trip_text, contacts FROM trips ORDER BY id DESC LIMIT ?
    ''', (limit,))
    trips = cur.fetchall()
    conn.close()
    return trips

def add_housing(user_id, housing_text, contacts):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    INSERT INTO housing (user_id, housing_text, contacts, created_date)
    VALUES (?, ?, ?, ?)
    ''', (user_id, housing_text, contacts, datetime.datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_all_housing(limit=10):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    SELECT user_id, housing_text, contacts FROM housing ORDER BY id DESC LIMIT ?
    ''', (limit,))
    items = cur.fetchall()
    conn.close()
    return items

def add_exchanger(name, city, contact, rates, added_by):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    INSERT INTO exchangers (name, city, contact, rates, added_by, date)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', (name, city, contact, rates, added_by, datetime.datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_all_exchangers():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    SELECT id, name, city, contact, rates, rating, reviews 
    FROM exchangers WHERE verified = 1 ORDER BY rating DESC
    ''')
    items = cur.fetchall()
    conn.close()
    return items

def get_scam_exchangers():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('SELECT name, contact, reason FROM scam_exchangers ORDER BY id DESC LIMIT 10')
    items = cur.fetchall()
    conn.close()
    return items

def add_job_post(user_id, description, contact):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    INSERT INTO job_posts (user_id, description, contact, created_date)
    VALUES (?, ?, ?, ?)
    ''', (user_id, description, contact, datetime.datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_recent_job_posts(limit=10):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    SELECT description, contact, created_date
    FROM job_posts
    ORDER BY id DESC
    LIMIT ?
    ''', (limit,))
    items = cur.fetchall()
    conn.close()
    return items

def get_user_language(user_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT language FROM users WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row["language"] if row else "ru"

def set_user_language(user_id, language):
    if language not in {"ru", "tk"}:
        raise ValueError("Unsupported language")
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET language = ? WHERE user_id = ?",
        (language, user_id),
    )
    conn.commit()
    conn.close()

def add_community_post(kind, title, details, event_date, contact, submitted_by):
    if kind not in {"event", "contact"}:
        raise ValueError("Unsupported community post type")
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    INSERT INTO community_posts
        (kind, title, details, event_date, contact, submitted_by, submitted_at)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        kind, title, details, event_date, contact, submitted_by,
        datetime.datetime.now().isoformat(),
    ))
    post_id = cur.lastrowid
    conn.commit()
    conn.close()
    return post_id

def get_community_post(post_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM community_posts WHERE id = ?",
        (post_id,),
    )
    post = cur.fetchone()
    conn.close()
    return post

def get_pending_community_posts(limit=20):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    SELECT id, kind, title, details, event_date, contact, submitted_by
    FROM community_posts
    WHERE status = 'pending'
    ORDER BY id ASC
    LIMIT ?
    ''', (limit,))
    posts = cur.fetchall()
    conn.close()
    return posts

def review_community_post(post_id, admin_id, status):
    if status not in {"approved", "rejected"}:
        raise ValueError("Unsupported moderation status")
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    UPDATE community_posts
    SET status = ?, reviewed_by = ?, reviewed_at = ?
    WHERE id = ? AND status = 'pending'
    ''', (status, admin_id, datetime.datetime.now().isoformat(), post_id))
    changed = cur.rowcount == 1
    conn.commit()
    conn.close()
    return changed

def get_approved_community_posts(kind, limit=20):
    if kind not in {"event", "contact"}:
        raise ValueError("Unsupported community post type")
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    SELECT id, title, details, event_date, contact, reviewed_at
    FROM community_posts
    WHERE kind = ? AND status = 'approved'
    ORDER BY CASE WHEN event_date IS NULL THEN submitted_at ELSE event_date END DESC
    LIMIT ?
    ''', (kind, limit))
    posts = cur.fetchall()
    conn.close()
    return posts

def add_university_announcement(university, title, details, source_url, submitted_by):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    INSERT INTO university_announcements
        (university, title, details, source_url, submitted_by, submitted_at)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        university, title, details, source_url, submitted_by,
        datetime.datetime.now().isoformat(),
    ))
    announcement_id = cur.lastrowid
    conn.commit()
    conn.close()
    return announcement_id

def get_university_announcement(announcement_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM university_announcements WHERE id = ?",
        (announcement_id,),
    )
    announcement = cur.fetchone()
    conn.close()
    return announcement

def get_pending_university_announcements(limit=20):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    SELECT id, university, title, details, source_url, submitted_by
    FROM university_announcements
    WHERE status = 'pending'
    ORDER BY id ASC
    LIMIT ?
    ''', (limit,))
    announcements = cur.fetchall()
    conn.close()
    return announcements

def review_university_announcement(announcement_id, admin_id, status):
    if status not in {"approved", "rejected"}:
        raise ValueError("Unsupported moderation status")
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    UPDATE university_announcements
    SET status = ?, reviewed_by = ?, reviewed_at = ?
    WHERE id = ? AND status = 'pending'
    ''', (
        status, admin_id, datetime.datetime.now().isoformat(), announcement_id,
    ))
    changed = cur.rowcount == 1
    conn.commit()
    conn.close()
    return changed

def get_approved_university_announcements(limit=20):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    SELECT id, university, title, details, source_url, reviewed_at
    FROM university_announcements
    WHERE status = 'approved'
    ORDER BY submitted_at DESC
    LIMIT ?
    ''', (limit,))
    announcements = cur.fetchall()
    conn.close()
    return announcements

def add_contact_report(contact_name, details, reported_by):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    INSERT INTO contact_reports (contact_name, details, reported_by, created_at)
    VALUES (?, ?, ?, ?)
    ''', (
        contact_name, details, reported_by, datetime.datetime.now().isoformat(),
    ))
    report_id = cur.lastrowid
    conn.commit()
    conn.close()
    return report_id

def get_pending_contact_reports(limit=20):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    SELECT id, contact_name, details, reported_by
    FROM contact_reports
    WHERE status = 'pending'
    ORDER BY id ASC
    LIMIT ?
    ''', (limit,))
    reports = cur.fetchall()
    conn.close()
    return reports

def review_contact_report(report_id, admin_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    UPDATE contact_reports
    SET status = 'reviewed', reviewed_by = ?, reviewed_at = ?
    WHERE id = ? AND status = 'pending'
    ''', (admin_id, datetime.datetime.now().isoformat(), report_id))
    changed = cur.rowcount == 1
    conn.commit()
    conn.close()
    return changed

def add_reminder(user_id, title, due_date):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    INSERT INTO reminders (user_id, title, due_date, created_at)
    VALUES (?, ?, ?, ?)
    ''', (user_id, title, due_date, datetime.datetime.now().isoformat()))
    reminder_id = cur.lastrowid
    conn.commit()
    conn.close()
    return reminder_id

def get_user_reminders(user_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    SELECT id, title, due_date
    FROM reminders
    WHERE user_id = ?
    ORDER BY due_date
    ''', (user_id,))
    reminders = cur.fetchall()
    conn.close()
    return reminders

def delete_user_reminder(reminder_id, user_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM reminders WHERE id = ? AND user_id = ?",
        (reminder_id, user_id),
    )
    deleted = cur.rowcount == 1
    conn.commit()
    conn.close()
    return deleted

def get_reminders_due_for_notification(today):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute('''
    SELECT id, user_id, title, due_date, 7 AS days_before
    FROM reminders
    WHERE due_date = date(?, '+7 day') AND sent_7_days = 0
    UNION ALL
    SELECT id, user_id, title, due_date, 1 AS days_before
    FROM reminders
    WHERE due_date = date(?, '+1 day') AND sent_1_day = 0
    ''', (today, today))
    reminders = cur.fetchall()
    conn.close()
    return reminders

def mark_reminder_sent(reminder_id, days_before):
    column = {7: "sent_7_days", 1: "sent_1_day"}.get(days_before)
    if not column:
        raise ValueError("Unsupported reminder interval")
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        f"UPDATE reminders SET {column} = 1 WHERE id = ?",
        (reminder_id,),
    )
    conn.commit()
    conn.close()
