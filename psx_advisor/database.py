import sqlite3
import json
import os

DB_PATH = "psx_advisor.db"


def init_db():
    """Initializes the SQLite database and creates the profiling schema."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            liquid_capital REAL NOT NULL,
            risk_profile TEXT NOT NULL,
            holdings TEXT NOT NULL, -- Stored as a serialized JSON string
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def save_profile(liquid_capital: float, risk_profile: str, holdings_dict: dict):
    """Inserts or overwrites the latest user portfolio snapshot."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Clean old records to keep it a single-user state for now
    cursor.execute("DELETE FROM user_profiles")

    # Serialize holdings dictionary into a string
    holdings_str = json.dumps(holdings_dict)

    cursor.execute("""
        INSERT INTO user_profiles (liquid_capital, risk_profile, holdings)
        VALUES (?, ?, ?)
    """, (liquid_capital, risk_profile, holdings_str))

    conn.commit()
    conn.close()


def load_profile():
    """Fetches the active user profile data, returning a clean dictionary or None."""
    if not os.path.exists(DB_PATH):
        return None

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT liquid_capital, risk_profile, holdings FROM user_profiles ORDER BY id DESC LIMIT 1")
    row = cursor.fetchone()
    conn.close()

    if row:
        return {
            "liquid_capital": row[0],
            "risk_profile": row[1],
            "holdings": json.loads(row[2])  # Parse JSON string back to Python dict
        }
    return None