"""
Pydantic schemas for API request/response models.
"""

from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    message: str = Field(..., description="User message to send to the agent")
    session_id: Optional[str] = Field(
        None, description="Session ID for conversation continuity. Auto-generated if not provided."
    )
    audio_data: Optional[str] = Field(
        None, description="Base64 encoded audio data for multi-modal input"
    )


class ChatResponse(BaseModel):
    response: str = Field(..., description="Agent response text")
    session_id: str = Field(..., description="Session ID for subsequent messages")


class TaskOut(BaseModel):
    id: str
    title: str
    description: str = ""
    status: str = "todo"
    priority: str = "medium"
    due_date: str = ""
    created_at: str
    updated_at: str


class EventOut(BaseModel):
    id: str
    title: str
    description: str = ""
    start_time: str
    end_time: str
    location: str = ""
    created_at: str


class NoteOut(BaseModel):
    id: str
    title: str
    content: str = ""
    tags: str = ""
    created_at: str
    updated_at: str


class HealthResponse(BaseModel):
    status: str = "healthy"
    service: str = "productivity-assistant"
    agents: list[str] = ["coordinator", "task_manager", "schedule_manager", "notes_manager"]
