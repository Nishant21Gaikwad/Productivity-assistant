"""
FastAPI backend for the Multi-Agent Productivity Assistant.
Provides SSE-streaming chat endpoint and REST data endpoints.
"""

import os
import sys
import json
import uuid
import asyncio
import base64
from typing import AsyncGenerator

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv

# Ensure project root is on the path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

load_dotenv()

from google.adk.runners import InMemoryRunner
from google.genai import types as genai_types

from agents.coordinator import coordinator
from api.schemas import ChatRequest, HealthResponse
from db.models import get_connection
from db.init_db import ensure_tables

# ---------------------------------------------------------------------------
# Initialize
# ---------------------------------------------------------------------------
ensure_tables()

app = FastAPI(
    title="Productivity Assistant API",
    description="Multi-Agent AI system for tasks, schedules, and notes",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ADK Runner — InMemoryRunner manages its own session service internally
APP_NAME = "productivity_assistant"
runner = InMemoryRunner(
    agent=coordinator,
    app_name=APP_NAME,
)


# ---------------------------------------------------------------------------
# Helper: SSE event formatter
# ---------------------------------------------------------------------------
def _sse_event(event_type: str, data: dict) -> str:
    """Format a Server-Sent Event."""
    payload = json.dumps({"type": event_type, **data})
    return f"event: {event_type}\ndata: {payload}\n\n"


# ---------------------------------------------------------------------------
# POST /chat — SSE streaming endpoint
# ---------------------------------------------------------------------------
@app.post("/chat")
async def chat(request: ChatRequest):
    """
    Send a message to the Coordinator agent.
    Returns an SSE stream with real-time agent activity events.
    """
    # Create or reuse a session
    session_id = request.session_id or str(uuid.uuid4())

    try:
        session = await runner.session_service.get_session(
            app_name=APP_NAME, user_id="default_user", session_id=session_id
        )
    except Exception:
        session = None

    if session is None:
        session = await runner.session_service.create_session(
            app_name=APP_NAME, user_id="default_user", session_id=session_id
        )

    async def event_stream() -> AsyncGenerator[str, None]:
        # Signal that the coordinator is starting
        yield _sse_event("agent_start", {"agent": "coordinator"})

        try:
            # Build the user message
            parts = []
            if request.audio_data:
                try:
                    audio_bytes = base64.b64decode(request.audio_data)
                    parts.append(genai_types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"))
                except Exception as e:
                    print(f"Error decoding audio: {e}")
            
            # Inject dynamic context (Current Time) to boost agent intelligence
            import datetime
            now = datetime.datetime.now()
            time_context = f"[CONTEXT: Current Time is {now.strftime('%A, %B %d, %Y, %I:%M %p')}]\n"
            
            parts.append(genai_types.Part(text=time_context + request.message))

            user_content = genai_types.Content(
                parts=parts,
                role="user",
            )

            final_text = ""
            last_author = ""

            # Run the agent and stream events
            async for event in runner.run_async(
                user_id="default_user",
                session_id=session_id,
                new_message=user_content,
            ):
                # Extract agent name from the event
                agent_name = getattr(event, "author", "") or "coordinator"

                # Notify when a new sub-agent takes over
                if agent_name != last_author and agent_name != "coordinator":
                    yield _sse_event("agent_start", {"agent": agent_name})
                    last_author = agent_name

                # Check for content parts
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        # Tool call (function_call)
                        if hasattr(part, "function_call") and part.function_call:
                            fc = part.function_call
                            try:
                                args_dict = dict(fc.args) if fc.args else {}
                            except Exception:
                                args_dict = {}
                            yield _sse_event("tool_call", {
                                "agent": agent_name,
                                "tool": fc.name,
                                "args": args_dict,
                            })

                        # Tool result (function_response)
                        elif hasattr(part, "function_response") and part.function_response:
                            fr = part.function_response
                            result_str = ""
                            try:
                                result_str = json.dumps(fr.response) if fr.response else ""
                            except (TypeError, ValueError):
                                result_str = str(fr.response) if fr.response else ""
                            if len(result_str) > 500:
                                result_str = result_str[:500] + "..."
                            yield _sse_event("tool_result", {
                                "agent": agent_name,
                                "tool": fr.name if hasattr(fr, 'name') else "",
                                "result": result_str,
                            })

                        # Text response
                        elif hasattr(part, "text") and part.text:
                            text = part.text.strip()
                            if text:
                                yield _sse_event("agent_response", {
                                    "agent": agent_name,
                                    "text": text,
                                })
                                final_text = text

            # Send final assembled response
            yield _sse_event("final_response", {
                "text": final_text,
                "session_id": session_id,
            })

        except Exception as e:
            import traceback
            traceback.print_exc()
            yield _sse_event("error", {"message": str(e)})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# ---------------------------------------------------------------------------
# REST endpoints — direct DB reads for dashboard panels
# ---------------------------------------------------------------------------
@app.get("/tasks")
async def list_tasks(
    status: str = Query("", description="Filter: todo, in_progress, done"),
    priority: str = Query("", description="Filter: low, medium, high"),
):
    """List all tasks with optional filters."""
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
        return [dict(r) for r in rows]
    finally:
        conn.close()


@app.get("/events")
async def list_events(
    date: str = Query("", description="Filter by date: YYYY-MM-DD"),
):
    """List all events with optional date filter."""
    conn = get_connection()
    try:
        query = "SELECT * FROM events WHERE 1=1"
        params = []
        if date:
            query += " AND start_time LIKE ?"
            params.append(f"{date}%")
        query += " ORDER BY start_time ASC"
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


@app.get("/notes")
async def list_notes(
    search: str = Query("", description="Search in title and content"),
    tag: str = Query("", description="Filter by tag"),
):
    """List all notes with optional search/tag filters."""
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
        return [dict(r) for r in rows]
    finally:
        conn.close()


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    return HealthResponse()
