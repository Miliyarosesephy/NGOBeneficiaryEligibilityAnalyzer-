import sqlite3
import os

# Path to the SQLite database file (inside the data folder)
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/beneficiaries.db"))

def get_connection():
    """Return a new SQLite connection with row_factory set for dict‑like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Create required tables if they do not exist."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    cur = conn.cursor()
    # Users table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL
        )
        """
    )
    # Insert demo admin user if not exists
    cur.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
    if cur.fetchone()[0] == 0:
        import bcrypt
        hashed = bcrypt.hashpw(b'password', bcrypt.gensalt()).decode()
        cur.execute("INSERT INTO users (username, hashed_password) VALUES (?, ?)", ('admin', hashed))
    # Beneficiaries table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS beneficiaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            family_income REAL,
            family_members INTEGER,
            employment_status TEXT,
            education_level TEXT,
            disability_status TEXT,
            eligibility_status TEXT
        )
        """
    )
    conn.commit()
    conn.close()
