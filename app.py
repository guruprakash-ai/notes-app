import sqlite3
from datetime import datetime
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DB_NAME = "notes.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Enables accessing columns by name
    return conn


def init_db():
    """Creates the notes table if it doesn't already exist."""
    with get_db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()


# Serve the Single-Page Application
@app.route("/")
def index():
    return render_template("index.html")


# API: Retrieve all saved notes
@app.route("/api/notes", methods=["GET"])
def get_notes():
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT id, content, created_at FROM notes ORDER BY id DESC"
        ).fetchall()
    notes = [dict(row) for row in rows]
    return jsonify(notes), 200


# API: Save a new note
@app.route("/api/notes", methods=["POST"])
def create_note():
    data = request.get_json()
    content = (data.get("content") or "").strip()

    if not content:
        return jsonify({"error": "Note content cannot be empty."}), 400

    created_at = datetime.now().strftime("%b %d, %Y at %I:%M %p")

    with get_db_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO notes (content, created_at) VALUES (?, ?)",
            (content, created_at),
        )
        conn.commit()
        new_id = cursor.lastrowid

    new_note = {
        "id": new_id,
        "content": content,
        "created_at": created_at,
    }
    return jsonify(new_note), 201


if __name__ == "__main__":
    init_db()
    app.run(debug=True)