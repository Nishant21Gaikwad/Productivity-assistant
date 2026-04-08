"""
MCP Server: Notes Manager
Exposes CRUD tools for managing notes via stdio transport.
"""

import sys
import os
import uuid
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from mcp.server.fastmcp import FastMCP
from db.models import get_connection, NOTES_TABLE

mcp = FastMCP("notes-server")


def _ensure_table():
    conn = get_connection()
    conn.execute(NOTES_TABLE)
    conn.commit()
    conn.close()


def _row_to_dict(row) -> dict:
    if row is None:
        return {}
    return dict(row)


@mcp.tool()
def create_note(title: str, content: str = "", tags: str = "") -> dict:
    """Create a new note.

    Args:
        title: Note title (required).
        content: Note body content (supports markdown).
        tags: Comma-separated tags, e.g. 'work,meeting,important'.

    Returns:
        The created note as a dictionary.
    """
    note_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO notes (id, title, content, tags, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (note_id, title, content, tags, now, now),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


@mcp.tool()
def list_notes(tag: str = "", search: str = "") -> list[dict]:
    """List all notes, optionally filtered by tag or search query.

    Args:
        tag: Filter notes that contain this tag.
        search: Search term to find in note title or content.

    Returns:
        A list of note dictionaries sorted by most recently updated.
    """
    conn = get_connection()
    try:
        query = "SELECT * FROM notes WHERE 1=1"
        params = []
        if tag:
            query += " AND tags LIKE ?"
            params.append(f"%{tag}%")
        if search:
            query += " AND (title LIKE ? OR content LIKE ?)"
            params.append(f"%{search}%")
            params.append(f"%{search}%")
        query += " ORDER BY updated_at DESC"
        rows = conn.execute(query, params).fetchall()
        return [_row_to_dict(r) for r in rows]
    finally:
        conn.close()


@mcp.tool()
def get_note(note_id: str) -> dict:
    """Retrieve a single note by its ID.

    Args:
        note_id: The unique note identifier.

    Returns:
        The note dictionary, or an empty dict if not found.
    """
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


@mcp.tool()
def update_note(
    note_id: str,
    title: str = "",
    content: str = "",
    tags: str = "",
) -> dict:
    """Update an existing note. Only provided (non-empty) fields are updated.

    Args:
        note_id: The unique note identifier (required).
        title: New title.
        content: New content.
        tags: New comma-separated tags.

    Returns:
        The updated note dictionary.
    """
    conn = get_connection()
    try:
        updates = []
        params = []
        if title:
            updates.append("title = ?")
            params.append(title)
        if content:
            updates.append("content = ?")
            params.append(content)
        if tags:
            updates.append("tags = ?")
            params.append(tags)

        if not updates:
            return get_note(note_id)

        updates.append("updated_at = ?")
        params.append(datetime.now(timezone.utc).isoformat())
        params.append(note_id)

        conn.execute(
            f"UPDATE notes SET {', '.join(updates)} WHERE id = ?", params
        )
        conn.commit()
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


@mcp.tool()
def delete_note(note_id: str) -> dict:
    """Delete a note by its ID.

    Args:
        note_id: The unique note identifier.

    Returns:
        A dictionary with 'deleted' boolean and 'note_id'.
    """
    conn = get_connection()
    try:
        cursor = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        conn.commit()
        return {"deleted": cursor.rowcount > 0, "note_id": note_id}
    finally:
        conn.close()


@mcp.tool()
def search_notes(query: str) -> list[dict]:
    """Full-text search across note titles and content.

    Args:
        query: The search query string.

    Returns:
        A list of matching note dictionaries.
    """
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM notes WHERE title LIKE ? OR content LIKE ? ORDER BY updated_at DESC",
            (f"%{query}%", f"%{query}%"),
        ).fetchall()
        return [_row_to_dict(r) for r in rows]
    finally:
        conn.close()


if __name__ == "__main__":
    _ensure_table()
    mcp.run(transport="stdio")
