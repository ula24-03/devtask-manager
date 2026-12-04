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

## Task filters and validation

Combine search text, status and priority in **My Tasks**. The summary cards count all tasks while filters narrow the list. Creation and editing use the same field rules in `task_fields.py`. Titles are trimmed and stored up to 200 characters. The API returns HTTP 400 for an invalid request body.

Run `python -m pytest -q` to check the SQLite-backed API. Version tags matching `v*` package the tested source in GitHub Actions for download.

Use **Edit** on a task to update its title, description and priority together. **Cancel** discards the form edits.
