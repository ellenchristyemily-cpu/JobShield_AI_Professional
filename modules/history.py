
import sqlite3
import os
import hashlib
from datetime import datetime


# ============================================================
# 1. DATABASE PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATABASE_DIR = os.path.join(
    BASE_DIR,
    "database"
)

os.makedirs(DATABASE_DIR, exist_ok=True)

DB_PATH = os.path.join(
    DATABASE_DIR,
    "history.db"
)


# ============================================================
# 2. DATABASE CONNECTION
# ============================================================

def get_connection():

    return sqlite3.connect(DB_PATH)


# ============================================================
# 3. CREATE HISTORY TABLE
# ============================================================

def create_history_table():

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prediction_history (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                username TEXT NOT NULL,

                job_description TEXT NOT NULL,

                job_hash TEXT NOT NULL,

                ml_result TEXT,

                fake_probability REAL,

                risk_score INTEGER,

                risk_level TEXT,

                analysis_date TEXT

            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_history_username
            ON prediction_history(username)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_history_job_hash
            ON prediction_history(job_hash)
        """)

        # Migrate records from the older users.db history table, if present.
        # Existing user accounts and history are preserved.
        legacy_db = os.path.join(BASE_DIR, "database", "users.db")
        if os.path.exists(legacy_db):
            legacy_conn = sqlite3.connect(legacy_db)
            try:
                legacy_cursor = legacy_conn.cursor()
                legacy_table = legacy_cursor.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='prediction_history'"
                ).fetchone()
                if legacy_table:
                    legacy_columns = {
                        row[1] for row in legacy_cursor.execute(
                            "PRAGMA table_info(prediction_history)"
                        ).fetchall()
                    }
                    required = {
                        "username", "job_description", "ml_result",
                        "fake_probability", "risk_score", "risk_level",
                        "analysis_date"
                    }
                    if required.issubset(legacy_columns):
                        legacy_rows = legacy_cursor.execute("""
                            SELECT username, job_description, ml_result,
                                   fake_probability, risk_score, risk_level,
                                   analysis_date
                            FROM prediction_history
                        """).fetchall()
                        for row in legacy_rows:
                            username, description = row[0], row[1]
                            if not description:
                                continue
                            job_hash = generate_job_hash(description)
                            cursor.execute("""
                                INSERT INTO prediction_history (
                                    username, job_description, job_hash,
                                    ml_result, fake_probability, risk_score,
                                    risk_level, analysis_date
                                )
                                SELECT ?, ?, ?, ?, ?, ?, ?, ?
                                WHERE NOT EXISTS (
                                    SELECT 1 FROM prediction_history
                                    WHERE username = ? AND job_hash = ?
                                )
                            """, (
                                username, description, job_hash,
                                row[2], row[3], row[4], row[5], row[6],
                                username, job_hash
                            ))
            finally:
                legacy_conn.close()

        conn.commit()

    finally:

        conn.close()


# ============================================================
# 4. GENERATE JOB HASH
# ============================================================

def generate_job_hash(job_description):

    normalized_text = " ".join(
        job_description.lower().split()
    )

    return hashlib.sha256(
        normalized_text.encode("utf-8")
    ).hexdigest()


# ============================================================
# 5. CHECK DUPLICATE JOB
# ============================================================

def check_duplicate_job(
    job_description,
    username=None
):

    if not job_description or not job_description.strip():

        return False

    job_hash = generate_job_hash(
        job_description
    )

    conn = get_connection()

    try:

        cursor = conn.cursor()

        if username:

            cursor.execute("""
                SELECT COUNT(*)
                FROM prediction_history
                WHERE job_hash = ?
                AND username = ?
            """, (
                job_hash,
                username
            ))

        else:

            cursor.execute("""
                SELECT COUNT(*)
                FROM prediction_history
                WHERE job_hash = ?
            """, (
                job_hash,
            ))

        count = cursor.fetchone()[0]

        return count > 0

    finally:

        conn.close()


# ============================================================
# 6. SAVE PREDICTION HISTORY
# ============================================================

def save_history(
    username,
    job_description,
    ml_result,
    fake_probability,
    risk_score,
    risk_level
):

    if not username or not job_description:

        return False

    job_hash = generate_job_hash(
        job_description
    )

    analysis_date = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO prediction_history (

                username,
                job_description,
                job_hash,
                ml_result,
                fake_probability,
                risk_score,
                risk_level,
                analysis_date

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?)

        """, (
            username,
            job_description,
            job_hash,
            ml_result,
            fake_probability,
            risk_score,
            risk_level,
            analysis_date
        ))

        conn.commit()

        return True

    finally:

        conn.close()


# ============================================================
# 7. GET USER HISTORY
# ============================================================

def get_history(username):

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute("""
            SELECT

                id,
                job_description,
                ml_result,
                fake_probability,
                risk_score,
                risk_level,
                analysis_date

            FROM prediction_history

            WHERE username = ?

            ORDER BY id DESC

        """, (
            username,
        ))

        records = cursor.fetchall()

        return records

    finally:

        conn.close()


# ============================================================
# 8. GET ALL HISTORY FOR ADMIN
# ============================================================

def get_all_history():

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute("""
            SELECT

                id,
                username,
                job_description,
                ml_result,
                fake_probability,
                risk_score,
                risk_level,
                analysis_date

            FROM prediction_history

            ORDER BY id DESC

        """)

        records = cursor.fetchall()

        return records

    finally:

        conn.close()
