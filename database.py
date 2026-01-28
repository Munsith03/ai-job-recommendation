import sqlite3

# Connect to SQLite database (creates file if not exists)
conn = sqlite3.connect("history.db", check_same_thread=False)
cursor = conn.cursor()

# Create table to store user history
cursor.execute("""
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    skills TEXT,
    recommendations TEXT
)
""")
conn.commit()
