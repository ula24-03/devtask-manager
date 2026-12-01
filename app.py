from flask import Flask, jsonify, request, render_template
from contextlib import closing, contextmanager
import sqlite3

from task_fields import task_fields
from pathlib import Path

def create_app(database=None):
    app = Flask(__name__)
    app.config["DATABASE"] = str(database or Path(__file__).with_name("tasks.db"))

    @contextmanager
    def connect():
        with closing(sqlite3.connect(app.config["DATABASE"])) as db, db:
            db.row_factory = sqlite3.Row
            yield db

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
        try:
            fields = task_fields(request.get_json(silent=True), creating=True)
        except ValueError as error:
            return jsonify(error=str(error)), 400

        with connect() as db:
            cursor = db.execute(
                "INSERT INTO tasks(title, description, priority) VALUES (?, ?, ?)",
                (fields["title"], fields["description"], fields["priority"])
            )
            task_id = cursor.lastrowid
        return jsonify(id=task_id, message="Task created"), 201

    @app.patch("/api/tasks/<int:task_id>")
    def update_task(task_id):
        try:
            fields = task_fields(request.get_json(silent=True))
        except ValueError as error:
            return jsonify(error=str(error)), 400
        updates = [f"{key} = ?" for key in fields]

        with connect() as db:
            result = db.execute(
                "UPDATE tasks SET " + ", ".join(updates) + " WHERE id = ?",
                [*fields.values(), task_id]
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
