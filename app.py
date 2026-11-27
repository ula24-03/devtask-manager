from flask import Flask, jsonify, request, render_template
import sqlite3
from pathlib import Path

def create_app(database=None):
    app = Flask(__name__)
    app.config["DATABASE"] = str(database or Path(__file__).with_name("tasks.db"))

    def connect():
        db = sqlite3.connect(app.config["DATABASE"])
        db.row_factory = sqlite3.Row
        return db

    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                priority TEXT DEFAULT 'medium',
                status TEXT DEFAULT 'pending',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/tasks")
    def get_tasks():
        with connect() as db:
            rows = db.execute(
                "SELECT * FROM tasks ORDER BY id DESC"
            ).fetchall()
        return jsonify([dict(row) for row in rows])

    @app.post("/api/tasks")
    def create_task():
        data = request.get_json(silent=True) or {}
        title = data.get("title", "")
        description = data.get("description", "")
        priority = data.get("priority", "medium")

        if not isinstance(title, str) or not title.strip():
            return jsonify(error="Title is required"), 400
        if not isinstance(description, str):
            return jsonify(error="Invalid description"), 400
        if priority not in ("low", "medium", "high"):
            return jsonify(error="Invalid priority"), 400

        with connect() as db:
            cursor = db.execute(
                "INSERT INTO tasks(title, description, priority) VALUES (?, ?, ?)",
                (title.strip()[:200], description[:2000], priority)
            )
            task_id = cursor.lastrowid
        return jsonify(id=task_id, message="Task created"), 201

    @app.patch("/api/tasks/<int:task_id>")
    def update_task(task_id):
        data = request.get_json(silent=True) or {}
        allowed = {
            "title": None,
            "description": None,
            "priority": ("low", "medium", "high"),
            "status": ("pending", "progress", "done")
        }
        updates, values = [], []

        for key, choices in allowed.items():
            if key in data:
                value = data[key]
                if not isinstance(value, str):
                    return jsonify(error="Invalid value"), 400
                if choices and value not in choices:
                    return jsonify(error="Invalid value"), 400
                if key == "title" and not value.strip():
                    return jsonify(error="Title is required"), 400
                updates.append(f"{key} = ?")
                values.append(value[:2000])

        if not updates:
            return jsonify(error="No changes"), 400

        with connect() as db:
            result = db.execute(
                "UPDATE tasks SET " + ", ".join(updates) + " WHERE id = ?",
                values + [task_id]
            )
            if result.rowcount == 0:
                return jsonify(error="Task not found"), 404
        return jsonify(message="Task updated")

    @app.delete("/api/tasks/<int:task_id>")
    def delete_task(task_id):
        with connect() as db:
            result = db.execute(
                "DELETE FROM tasks WHERE id = ?", (task_id,)
            )
            if result.rowcount == 0:
                return jsonify(error="Task not found"), 404
        return jsonify(message="Task deleted")

    return app

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5060)
