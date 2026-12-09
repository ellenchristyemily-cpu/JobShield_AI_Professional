
import os
import sqlite3
import hashlib
import secrets
from contextlib import contextmanager


# ============================================================
# 1. DATABASE SETUP
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DB_PATH = os.path.join(
    BASE_DIR,
    "database",
    "users.db"
)

PASSWORD_ITERATIONS = 300000


@contextmanager
def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    conn = sqlite3.connect(
        DB_PATH,
        timeout=30
    )

    try:
        conn.execute("PRAGMA foreign_keys = ON")
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# 2. PASSWORD HASHING
# ============================================================

def hash_password(password, salt):

    if not isinstance(password, str):
        raise ValueError("Password must be a string.")

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        PASSWORD_ITERATIONS
    ).hex()


# ============================================================
# 3. CREATE USERS TABLE
# ============================================================

def create_users_table():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_users_email
            ON users(email)
        """)


# ============================================================
# 4. REGISTER USER
# ============================================================

def register_user(username, email, password):

    if not all(isinstance(value, str) for value in (
        username, email, password
    )):
        return False

    username = username.strip()
    email = email.strip().lower()

    if not username or not email or len(password) < 8:
        return False

    salt = secrets.token_hex(16)

    password_hash = hash_password(
        password,
        salt
    )

    try:

        with get_connection() as conn:

            conn.execute("""
                INSERT INTO users (
                    username,
                    email,
                    password_hash,
                    salt
                )
                VALUES (?, ?, ?, ?)
            """, (
                username,
                email,
                password_hash,
                salt
            ))

        return True

    except sqlite3.IntegrityError:
        return False


# ============================================================
# 5. LOGIN USER
# ============================================================

def login_user(email, password):

    if not isinstance(email, str) or not isinstance(password, str):
        return False

    email = email.strip().lower()

    if not email or not password:
        return False

    with get_connection() as conn:

        user = conn.execute("""
            SELECT password_hash, salt
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

    if not user:
        return False

    stored_hash, salt = user

    entered_hash = hash_password(
        password,
        salt
    )

    return secrets.compare_digest(
        stored_hash,
        entered_hash
    )


# ============================================================
# 6. RESET PASSWORD
# ============================================================

def reset_password(email, new_password):

    if not isinstance(email, str) or not isinstance(new_password, str):
        return False

    email = email.strip().lower()

    if not email or len(new_password) < 8:
        return False

    salt = secrets.token_hex(16)

    password_hash = hash_password(
        new_password,
        salt
    )

    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE users
            SET password_hash = ?, salt = ?
            WHERE email = ?
        """, (
            password_hash,
            salt,
            email
        ))

        updated = cursor.rowcount

    return updated > 0


# ============================================================
# 7. TOTAL REGISTERED USERS
# ============================================================

def get_total_users():

    with get_connection() as conn:

        result = conn.execute("""
            SELECT COUNT(*)
            FROM users
        """).fetchone()

    return result[0] if result else 0
