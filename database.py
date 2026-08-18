import sqlite3

DB_FILE = "feedback.db"


def init_db():
    """Create the feedback table the first time we run"""
    conn = sqlite3.connect(DB_FILE)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS feedback(
            id INTEGER PRIMARY KEY,
            review TEXT,
            label TEXT,
            score INTEGER,
            theme TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def save_result(results):
    """Write all analyzed reviews into the database."""
    conn = sqlite3.connect(DB_FILE)
    for r in results:
        conn.execute(
            "INSERT INTO feedback(review, label, score, theme) VALUES (?, ?, ?, ?)",
            (r["review"], r["label"], r["score"], r["theme"]),
        )
    conn.commit()
    conn.close()


def load_history():
    """Read every review saved so far, most recent first."""
    conn = sqlite3.connect(DB_FILE)
    rows = conn.execute(
        "SELECT review, label, score, theme FROM feedback ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows


def clear_history():
    """Delete all saved feedback rows."""
    conn = sqlite3.connect(DB_FILE)
    conn.execute("DELETE FROM feedback")
    conn.commit()
    conn.close()