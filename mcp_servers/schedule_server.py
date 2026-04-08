"""
MCP Server: Schedule Manager
Exposes CRUD tools for managing calendar events via stdio transport.
"""

import sys
import os
import uuid
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from mcp.server.fastmcp import FastMCP
from db.models import get_connection, EVENTS_TABLE

mcp = FastMCP("schedule-server")


def _ensure_table():
    conn = get_connection()
    conn.execute(EVENTS_TABLE)
    conn.commit()
    conn.close()


def _row_to_dict(row) -> dict:
    if row is None:
        return {}
    return dict(row)


@mcp.tool()
def create_event(
    title: str,
    start_time: str,
    end_time: str,
    description: str = "",
    location: str = "",
) -> dict:
    """Create a new calendar event.

    Args:
        title: Event title (required).
        start_time: Start time in ISO 8601 format, e.g. '2026-04-06T10:00:00'.
        end_time: End time in ISO 8601 format, e.g. '2026-04-06T11:00:00'.
        description: Optional event description.
        location: Optional event location.

    Returns:
        The created event as a dictionary.
    """
    event_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO events (id, title, description, start_time, end_time, location, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (event_id, title, description, start_time, end_time, location, now),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


@mcp.tool()
def list_events(date: str = "", range_start: str = "", range_end: str = "") -> list[dict]:
    """List calendar events, optionally filtered by date or date range.

    Args:
        date: Filter events on a specific date (YYYY-MM-DD format). Shows events whose start_time falls on this date.
        range_start: Start of date range filter (ISO 8601). Use with range_end.
        range_end: End of date range filter (ISO 8601). Use with range_start.

    Returns:
        A list of event dictionaries sorted by start_time.
    """
    conn = get_connection()
    try:
        query = "SELECT * FROM events WHERE 1=1"
        params = []
        if date:
            query += " AND start_time LIKE ?"
            params.append(f"{date}%")
        elif range_start and range_end:
            query += " AND start_time >= ? AND start_time <= ?"
            params.append(range_start)
            params.append(range_end)
        query += " ORDER BY start_time ASC"
        rows = conn.execute(query, params).fetchall()
        return [_row_to_dict(r) for r in rows]
    finally:
        conn.close()


@mcp.tool()
def get_event(event_id: str) -> dict:
    """Retrieve a single event by its ID.

    Args:
        event_id: The unique event identifier.

    Returns:
        The event dictionary, or an empty dict if not found.
    """
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


@mcp.tool()
def update_event(
    event_id: str,
    title: str = "",
    description: str = "",
    start_time: str = "",
    end_time: str = "",
    location: str = "",
) -> dict:
    """Update an existing calendar event. Only provided (non-empty) fields are updated.

    Args:
        event_id: The unique event identifier (required).
        title: New title.
        description: New description.
        start_time: New start time (ISO 8601).
        end_time: New end time (ISO 8601).
        location: New location.

    Returns:
        The updated event dictionary.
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
        if start_time:
            updates.append("start_time = ?")
            params.append(start_time)
        if end_time:
            updates.append("end_time = ?")
            params.append(end_time)
        if location:
            updates.append("location = ?")
            params.append(location)

        if not updates:
            return get_event(event_id)

        params.append(event_id)
        conn.execute(
            f"UPDATE events SET {', '.join(updates)} WHERE id = ?", params
        )
        conn.commit()
        row = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


@mcp.tool()
def delete_event(event_id: str) -> dict:
    """Delete a calendar event by its ID.

    Args:
        event_id: The unique event identifier.

    Returns:
        A dictionary with 'deleted' boolean and 'event_id'.
    """
    conn = get_connection()
    try:
        cursor = conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
        conn.commit()
        return {"deleted": cursor.rowcount > 0, "event_id": event_id}
    finally:
        conn.close()


@mcp.tool()
def check_conflicts(start_time: str, end_time: str) -> list[dict]:
    """Check for scheduling conflicts — events that overlap with the given time range.

    Args:
        start_time: Proposed start time (ISO 8601).
        end_time: Proposed end time (ISO 8601).

    Returns:
        A list of conflicting event dictionaries. Empty list means no conflicts.
    """
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM events WHERE start_time < ? AND end_time > ? ORDER BY start_time ASC",
            (end_time, start_time),
        ).fetchall()
        return [_row_to_dict(r) for r in rows]
    finally:
        conn.close()


if __name__ == "__main__":
    _ensure_table()
    mcp.run(transport="stdio")
