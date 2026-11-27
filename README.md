# DevTask Manager

A lightweight developer task management application.

## Features

- Create, read, update and delete tasks
- SQLite database
- Task priorities
- Status management
- Search and filters
- Responsive dashboard
- REST API
- Automated tests
- GitHub Actions CI

## Quick start

    python -m venv .venv

Windows:

    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe app.py

Linux:

    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python app.py

Open http://127.0.0.1:5060

## API

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/tasks | List tasks |
| POST | /api/tasks | Create task |
| PATCH | /api/tasks/id | Update task |
| DELETE | /api/tasks/id | Delete task |

## Testing

    python -m pytest -q

## Stack

Python, Flask, SQLite, JavaScript, HTML, CSS.

## Scope

Local development application. Not intended for public hosting
without authentication and production security configuration.

Version 1.0.0
