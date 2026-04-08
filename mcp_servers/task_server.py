"""
MCP Server: Task Manager
Exposes CRUD tools for managing tasks via stdio transport.
"""

import sys
import os
import uuid
from datetime import datetime, timezone

# Add project root to path so we can import db modules
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from mcp.server.fastmcp import FastMCP
from db.models import get_connection, TASKS_TABLE

mcp = FastMCP("task-server")


def _ensure_table():
    conn = get_connection()
    conn.execute(TASKS_TABLE)
    conn.commit()
    conn.close()


def _row_to_dict(row) -> dict:
    if row is None:
        return {}
    return dict(row)


@mcp.tool()
def create_task(
    title: str,
    description: str = "",
    priority: str = "medium",
    due_date: str = "",
) -> dict:
    """Create a new task with the given title and optional details.

    Args:
        title: The task title (required).
        description: Detailed description of the task.
        priority: Priority level — 'low', 'medium', or 'high'.
        due_date: Due date in YYYY-MM-DD format.

    Returns:
        The created task as a dictionary.
    """
    task_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO tasks (id, title, description, status, priority, due_date, created_at, updated_at) "
            "VALUES (?, ?, ?, 'todo', ?, ?, ?, ?)",
            (task_id, title, description, priority, due_date, now, now),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


@mcp.tool()
def list_tasks(status: str = "", priority: str = "") -> list[dict]:
    """List all tasks, optionally filtered by status and/or priority.

    Args:
        status: Filter by status — 'todo', 'in_progress', or 'done'. Leave empty for all.
        priority: Filter by priority — 'low', 'medium', or 'high'. Leave empty for all.

    Returns:
        A list of task dictionaries.
    """
    conn = get_connection()
    try:
        query = "SELECT * FROM tasks WHERE 1=1"
        params = []
        if status:
            query += " AND status = ?"
            params.append(status)
        if priority:
            query += " AND priority = ?"
            params.append(priority)
        query += " ORDER BY created_at DESC"
        rows = conn.execute(query, params).fetchall()
        return [_row_to_dict(r) for r in rows]
    finally:
        conn.close()


@mcp.tool()
def get_task(task_id: str) -> dict:
    """Retrieve a single task by its ID.

    Args:
        task_id: The unique task identifier.

    Returns:
        The task dictionary, or an empty dict if not found.
    """
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


@mcp.tool()
def update_task(
    task_id: str,
    title: str = "",
    description: str = "",
    status: str = "",
    priority: str = "",
    due_date: str = "",
) -> dict:
    """Update an existing task. Only provided (non-empty) fields are updated.

    Args:
        task_id: The unique task identifier (required).
        title: New title.
        description: New description.
        status: New status — 'todo', 'in_progress', or 'done'.
        priority: New priority — 'low', 'medium', or 'high'.
        due_date: New due date in YYYY-MM-DD format.

    Returns:
        The updated task dictionary.
    """
    conn = get_connection()
    try:
        updates = []
        params = []
        if title:
            updates.append("title = ?")
            params.append(title)
        if description:
            updates.append("description = ?")
            params.append(description)
        if status:
            updates.append("status = ?")
            params.append(status)
        if priority:
            updates.append("priority = ?")
            params.append(priority)
        if due_date:
            updates.append("due_date = ?")
            params.append(due_date)

        if not updates:
            return get_task(task_id)

        updates.append("updated_at = ?")
        params.append(datetime.now(timezone.utc).isoformat())
        params.append(task_id)

        conn.execute(
            f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?", params
        )
        conn.commit()
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


@mcp.tool()
def delete_task(task_id: str) -> dict:
    """Delete a task by its ID.

    Args:
        task_id: The unique task identifier.

    Returns:
        A dictionary with 'deleted' boolean and 'task_id'.
    """
    conn = get_connection()
    try:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        return {"deleted": cursor.rowcount > 0, "task_id": task_id}
    finally:
        conn.close()


if __name__ == "__main__":
    _ensure_table()
    mcp.run(transport="stdio")
