"""Normalize task fields consistently for both creation and partial updates."""

PRIORITIES = ("low", "medium", "high")
STATUSES = ("pending", "progress", "done")


def task_fields(data, *, creating=False):
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")

    fields = {}
    if creating or "title" in data:
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title is required")
        fields["title"] = title.strip()[:200]

    if creating or "description" in data:
        description = data.get("description", "")
        if not isinstance(description, str):
            raise ValueError("Invalid description")
        fields["description"] = description[:2000]

    if creating or "priority" in data:
        priority = data.get("priority", "medium")
        if priority not in PRIORITIES:
            raise ValueError("Invalid priority")
        fields["priority"] = priority

    if not creating and "status" in data:
        if data["status"] not in STATUSES:
            raise ValueError("Invalid status")
        fields["status"] = data["status"]

    if not fields:
        raise ValueError("No changes")
    return fields
