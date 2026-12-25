
import sqlite3
import hashlib
import secrets
import hmac
from pathlib import Path


# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "users.db"


# ==================================================
# 1. DATABASE CONNECTION
# ==================================================

def get_connection():

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# ==================================================
# 2. CREATE USER TABLE
# ==================================================

def create_user_table():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT NOT NULL UNIQUE,

            email TEXT NOT NULL UNIQUE,

            password_hash TEXT NOT NULL,

            salt TEXT NOT NULL,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)

    connection.commit()

    connection.close()


# ==================================================
# 3. HASH PASSWORD
# ==================================================

def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600000
    )

    return password_hash.hex(), salt.hex()


# ==================================================
# 4. REGISTER USER
# ==================================================

def register_user(username, email, password):

    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return False, "All fields are required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash, salt = hash_password(password)

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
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

        connection.commit()

        return True, "Account created successfully."

    except sqlite3.IntegrityError:

        return False, "Username or email already exists."

    finally:

        connection.close()


# ==================================================
# 5. LOGIN USER
# ==================================================

def login_user(email, password):

    email = email.strip().lower()

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, username, email, password_hash, salt
            FROM users
            WHERE email = ?
        """, (email,))

        user = cursor.fetchone()

        if user is None:
            return False, None

        stored_salt = bytes.fromhex(user["salt"])

        entered_hash, _ = hash_password(
            password,
            stored_salt
        )

        if hmac.compare_digest(
            entered_hash,
            user["password_hash"]
        ):

            return True, {
                "id": user["id"],
                "username": user["username"],
                "email": user["email"]
            }

        return False, None

    finally:

        connection.close()


# ==================================================
# 6. INITIALIZE DATABASE
# ==================================================

create_user_table()
