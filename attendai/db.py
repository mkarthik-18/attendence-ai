"""SQLite persistence and account security."""
import hashlib
import os
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
 id INTEGER PRIMARY KEY, role TEXT NOT NULL CHECK(role IN ('teacher','student')),
 name TEXT NOT NULL, email TEXT NOT NULL UNIQUE COLLATE NOCASE,
 password_hash TEXT NOT NULL, roll TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS auth_sessions (
 token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 expires INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS courses (
 id INTEGER PRIMARY KEY, teacher_id INTEGER NOT NULL REFERENCES accounts(id),
 title TEXT NOT NULL, section TEXT NOT NULL, code TEXT NOT NULL UNIQUE,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS memberships (
 course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
 student_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 joined_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(course_id,student_id)
);
CREATE TABLE IF NOT EXISTS biometrics (
 student_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 kind TEXT NOT NULL CHECK(kind IN ('face','voice')), vector TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(student_id,kind)
);
CREATE TABLE IF NOT EXISTS classes (
 id INTEGER PRIMARY KEY, course_id INTEGER NOT NULL REFERENCES courses(id),
 date TEXT NOT NULL, label TEXT NOT NULL, method TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(course_id,date,label)
);
CREATE TABLE IF NOT EXISTS attendance (
 class_id INTEGER NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
 student_id INTEGER NOT NULL REFERENCES accounts(id), present INTEGER NOT NULL CHECK(present IN (0,1)),
 PRIMARY KEY(class_id,student_id)
);
CREATE INDEX IF NOT EXISTS attendance_lookup ON attendance(student_id);
CREATE INDEX IF NOT EXISTS courses_owner ON courses(teacher_id);
"""

def database_path():
    return os.environ.get("ATTENDAI_DB", "data/attendai.sqlite3")

@contextmanager
def connect():
    path = database_path()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    try:
        with con:
            yield con
    finally:
        con.close()

def initialize():
    with connect() as con:
        con.executescript(SCHEMA)
        con.execute("PRAGMA journal_mode=WAL")

def password_hash(password):
    salt = secrets.token_bytes(16)
    key = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return salt.hex() + ":" + key.hex()

def verify_password(password, stored):
    try:
        salt, expected = stored.split(":")
        computed = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1, dklen=32)
        return secrets.compare_digest(computed, bytes.fromhex(expected))
    except (ValueError, TypeError):
        return False

def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()

def rows(cursor):
    return [dict(row) for row in cursor.fetchall()]
