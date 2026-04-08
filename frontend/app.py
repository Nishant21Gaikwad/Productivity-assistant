"""
Streamlit Micro-Frontend for the Multi-Agent Productivity Assistant.
Features: SSE-streaming chat, task dashboard, schedule view, notes browser.
"""

import os
import json
import uuid
import httpx
import base64
import streamlit as st
from datetime import datetime

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Productivity Assistant",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Custom CSS — Premium dark theme
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    /* === Global === */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* Hide "Press Enter to submit" hint in form text inputs globally */
    div[data-testid="stTextInput"] small,
    div[data-testid="stTextInput"] + small,
    div[data-testid="stTextInput"] ~ small,
    [data-testid="stForm"] small {
        display: none !important;
    }
    /* Targeted for the specific emotion cache pattern often seen */
    .stTextInput small {
        display: none !important;
    }

    /* === Header === */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        color: white;
        box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.8rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    .main-header p {
        margin: 0.3rem 0 0 0;
        opacity: 0.85;
        font-size: 0.95rem;
    }

    /* === Status pills === */
    .status-pill {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .status-todo { background: rgba(156, 163, 175, 0.15); color: #9CA3AF; border: 1px solid rgba(156, 163, 175, 0.2); }
    .status-in_progress { background: rgba(96, 165, 250, 0.15); color: #60A5FA; border: 1px solid rgba(96, 165, 250, 0.2); }
    .status-done { background: rgba(52, 211, 153, 0.15); color: #34D399; border: 1px solid rgba(52, 211, 153, 0.2); }

    .priority-high { border-left: 5px solid #EF4444; }
    .priority-medium { border-left: 5px solid #F59E0B; }
    .priority-low { border-left: 5px solid #6B7280; }

    /* === Unified Cards === */
    .data-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        transition: all 0.2s ease;
        position: relative;
        overflow: hidden;
    }
    .data-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 20px -5px rgba(0, 0, 0, 0.1);
    }
    .data-card h4 {
        margin: 0 0 0.75rem 0;
        font-weight: 700;
        font-size: 1.15rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* Category Colors - Pleasant Palette */
    .task-card { border-left: 6px solid #4F46E5; background: #f8faff; }
    .task-card h4 { color: #4338CA; }
    
    .schedule-card { border-left: 6px solid #10B981; background: #f9fffa; }
    .schedule-card h4 { color: #065F46; }
    
    .note-card { border-left: 6px solid #8B5CF6; background: #fcf8ff; }
    .note-card h4 { color: #5B21B6; }

    .data-card .content {
        font-size: 0.98rem;
        line-height: 1.6;
        color: #334155;
        margin-bottom: 1rem;
    }
    .data-card .meta {
        font-size: 0.8rem;
        color: #64748b;
        margin-top: 1rem;
        padding-top: 0.8rem;
        border-top: 1px solid #f1f5f9;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
   }

    /* === Activity feed === */
    .activity-feed-container {
        max-height: 700px;
        overflow-y: auto;
        padding-right: 0.5rem;
    }
    .prompt-group {
        background: #fdfdfd;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    }
    .prompt-header {
        font-weight: 700;
        color: #1a202c;
        margin-bottom: 1rem;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid #edf2f7;
        font-size: 1rem;
        line-height: 1.5;
    }
    .prompt-time {
        font-size: 0.75rem;
        font-weight: 500;
        color: #718096;
        float: right;
    }
    .timeline {
        border-left: 2px solid #cbd5e0;
        padding-left: 1.5rem;
        margin-top: 0.75rem;
        margin-left: 0.75rem;
        font-family: 'Inter', -apple-system, sans-serif;
        font-size: 0.9rem;
    }
    .timeline-item {
        margin-bottom: 0.8rem;
        position: relative;
        color: #2d3748;
        display: flex;
        align-items: center;
        animation: slideIn 0.3s ease-out;
    }
    .timeline-item::before {
        content: '';
        position: absolute;
        left: -1.95rem;
        top: 0.45rem;
        width: 10px;
        height: 10px;
        background: #4a5568;
        border-radius: 50%;
        border: 2px solid #ffffff;
        box-shadow: 0 0 0 2px #cbd5e0;
    }
    .agent-badge {
        display: inline-block;
        padding: 0.15rem 0.5rem;
        border-radius: 6px;
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        color: white;
        margin: 0 0.4rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .agent-badge-coordinator { background: #6366f1; } /* Indigo */
    .agent-badge-task { background: #3b82f6; }        /* Blue */
    .agent-badge-schedule { background: #10b981; }    /* Green */
    .agent-badge-notes { background: #f59e0b; }       /* Amber */
    .agent-badge-default { background: #64748b; }     /* Slate */
    .tool-badge {
        display: inline-block;
        background: #059669;
        color: white;
        padding: 0.2rem 0.6rem;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 700;
        margin-right: 0.5rem;
        text-transform: lowercase;
    }

    /* === Metric cards === */
    .metric-row {
        display: flex;
        gap: 1.25rem;
        margin-bottom: 2rem;
    }
    .metric-card {
        flex: 1;
        background-color: var(--background-color);
        border: 1px solid var(--secondary-background-color);
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        transition: transform 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
    }
    .metric-card .number {
        font-size: 2.5rem;
        font-weight: 800;
        line-height: 1.2;
        color: var(--primary-color, #4338ca);
    }
    .metric-card .label {
        font-size: 0.85rem;
        font-weight: 600;
        opacity: 0.7;
        margin-top: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* === Tag chips === */
    .tag-chip {
        display: inline-block;
        background-color: rgba(102, 126, 234, 0.15);
        color: #818CF8;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 0.4rem;
        margin-top: 0.5rem;
        border: 1px solid rgba(102, 126, 234, 0.2);
    }

    /* Fix tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 0.5rem 1.5rem;
        border-radius: 10px;
    }
    
    /* === Smooth UX Animations === */
    @keyframes slideIn {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulse {
        0% { opacity: 0.4; }
        50% { opacity: 1; }
        100% { opacity: 0.4; }
    }
    .blink {
        animation: pulse 1.5s ease-in-out infinite;
        position: relative;
        padding-left: 0.5rem;
    }
    .blink::before {
        content: '';
        position: absolute;
        left: -1.75rem;
        top: 0.5rem;
        width: 8px;
        height: 8px;
        background: #3182ce;
        border-radius: 50%;
        box-shadow: 0 0 8px #3182ce;
        animation: pulse 1s infinite;
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []
if "activity_log" not in st.session_state:
    st.session_state.activity_log = []
if "audio_key" not in st.session_state:
    st.session_state.audio_key = 0


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>🚀 Productivity Assistant</h1>
    <p>Powered by Google ADK • Multi-Agent AI System with Tasks, Schedule & Notes</p>
</div>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_chat, tab_tasks, tab_schedule, tab_notes = st.tabs([
    "💬 Chat", "✅ Tasks", "📅 Schedule", "📝 Notes"
])


# ---------------------------------------------------------------------------
# Tab 1: Chat
# ---------------------------------------------------------------------------
with tab_chat:
    chat_col, feed_col = st.columns([3, 2], gap="large")

    # ── Helper: build activity feed HTML ────────────────────────────────────
    def build_feed_html(prompt_label, time_label, events, is_live=False):
        items = "".join([f'<div class="timeline-item">{e}</div>' for e in events])
        if is_live:
            items += '<div class="timeline-item" style="opacity:0.7">🔄 Processing...</div>'
        elif not items:
            items = '<div class="timeline-item" style="opacity:0.5">No events recorded.</div>'
        else:
            items += '<div class="timeline-item">✨ Response generated</div>'
        short = (prompt_label[:52] + "...") if len(prompt_label) > 52 else prompt_label
        return (
            f'<div class="prompt-group">'
            f'<div class="prompt-header">💬 "{short}"'
            f'<span class="prompt-time">{time_label}</span></div>'
            f'<div class="timeline">{items}</div>'
            f'</div>'
        )

    # ── Helper: map agent name to CSS class ──────────────────────────────────
    def get_agent_class(agent_name):
        name = str(agent_name).lower()
        if "coordinator" in name: return "coordinator"
        if "task" in name: return "task"
        if "schedule" in name: return "schedule"
        if "note" in name: return "notes"
        return "default"

    # ── RIGHT: persistent activity feed panel ────────────────────────────────
    with feed_col:
        st.markdown("### 🔍 Agent Activity Feed")
        st.caption("Real-time sub-agent coordination")
        activity_placeholder = st.empty()
        if st.session_state.activity_log:
            latest = st.session_state.activity_log[0]
            if isinstance(latest, dict):
                activity_placeholder.markdown(
                    build_feed_html(latest["prompt"], latest["time"], latest.get("events", [])),
                    unsafe_allow_html=True,
                )
        else:
            activity_placeholder.info("Agent activity will appear here when you send a prompt.")

    # ── LEFT: chat history + live response + pinned input ────────────────────
    with chat_col:

        # ① VOICE — collapsible, top of column
        with st.expander("🎙️ Use Voice Command"):
            audio_value = st.audio_input(
                "Record your command",
                label_visibility="collapsed",
                key=f"audio_{st.session_state.audio_key}",
            )

        # ② TEXT INPUT — form so we can clear it and put it at top
        with st.form("prompt_form", clear_on_submit=True):
            p_col, b_col = st.columns([5, 1])
            with p_col:
                prompt_input = st.text_input(
                    "prompt",
                    placeholder="Ask me to manage tasks, schedule, or notes...",
                    label_visibility="collapsed",
                )
            with b_col:
                submitted = st.form_submit_button("Send →", use_container_width=True)

        prompt_text = prompt_input if submitted and prompt_input.strip() else None

        # Parse which input is active
        has_new_input = False
        audio_b64 = None
        user_display_text = ""
        prompt_to_send = ""

        if prompt_text:
            has_new_input = True
            prompt_to_send = prompt_text
            user_display_text = prompt_text
            st.session_state.pop("last_audio", None)
        elif audio_value and st.session_state.get("last_audio") != audio_value.getvalue():
            has_new_input = True
            prompt_to_send = "Please listen to my voice command and execute my request."
            user_display_text = "🎙️ [Voice Command Sent]"
            audio_b64 = base64.b64encode(audio_value.getvalue()).decode()
            st.session_state["last_audio"] = audio_value.getvalue()

        # Place the LIVE AREA container at the top of the history list
        live_area = st.container()

        # Render History (Reverse chronological) immediately so it stays on screen
        msgs = st.session_state.messages
        pairs = [(msgs[i], msgs[i + 1]) for i in range(0, len(msgs) - 1, 2) if i + 1 < len(msgs)]
        for user_msg, asst_msg in reversed(pairs):
            with st.chat_message("user"):
                st.markdown(user_msg["content"])
            with st.chat_message("assistant"):
                st.markdown(asst_msg["content"])

        # Process new input inside the live area container
        if has_new_input:
            with live_area:
                with st.chat_message("user"):
                    st.markdown(user_display_text)
                with st.chat_message("assistant"):
                    response_placeholder = st.empty()

                activity_events = []
                final_text = ""
                prompt_time = datetime.now().strftime("%I:%M %p")

                activity_placeholder.markdown(
                    build_feed_html(user_display_text, prompt_time, [], is_live=True),
                    unsafe_allow_html=True,
                )

                def update_live_feed():
                    activity_placeholder.markdown(
                        build_feed_html(user_display_text, prompt_time, activity_events, is_live=True),
                        unsafe_allow_html=True,
                    )

                try:
                    with httpx.Client(timeout=120.0) as client:
                        with client.stream(
                            "POST",
                            f"{BACKEND_URL}/chat",
                            json={
                                "message": prompt_to_send,
                                "session_id": st.session_state.session_id,
                                "audio_data": audio_b64,
                            },
                        ) as stream:
                            buffer = ""
                            for chunk in stream.iter_text():
                                buffer += chunk
                                while "\n\n" in buffer:
                                    event_block, buffer = buffer.split("\n\n", 1)
                                    lines = event_block.strip().split("\n")
                                    event_data = None
                                    for line in lines:
                                        if line.startswith("data: "):
                                            try:
                                                event_data = json.loads(line[6:])
                                            except json.JSONDecodeError:
                                                continue

                                    if event_data:
                                        evt_type = event_data.get("type", "")

                                        if evt_type == "agent_start":
                                            agent = event_data.get("agent", "")
                                            cls = get_agent_class(agent)
                                            activity_events.append(
                                                f"🏃‍♂️ <span class='agent-badge agent-badge-{cls}'>{agent}</span> activated"
                                            )
                                            update_live_feed()
                                            response_placeholder.markdown(f"⏳ *Delegating to {agent}...*")

                                        elif evt_type == "tool_call":
                                            tool = event_data.get("tool", "")
                                            agent = event_data.get("agent", "")
                                            cls = get_agent_class(agent)
                                            activity_events.append(
                                                f"🛠️ <span class='agent-badge agent-badge-{cls}'>{agent}</span> → <span class='tool-badge'>{tool}()</span>"
                                            )
                                            update_live_feed()
                                            response_placeholder.markdown(f"🔧 *Running {tool}...*")

                                        elif evt_type == "tool_result":
                                            tool = event_data.get("tool", "")
                                            activity_events.append(
                                                f"✅ <span class='tool-badge'>{tool}</span> returned data"
                                            )
                                            update_live_feed()
                                            response_placeholder.markdown(f"✅ *{tool} completed*")

                                        elif evt_type == "agent_response":
                                            final_text = event_data.get("text", "")

                                        elif evt_type == "final_response":
                                            final_text = event_data.get("text", "")
                                            sid = event_data.get("session_id", "")
                                            if sid:
                                                st.session_state.session_id = sid

                                        elif evt_type == "error":
                                            final_text = f"❌ Error: {event_data.get('message', 'Unknown error')}"

                except httpx.ConnectError:
                    final_text = "❌ **Cannot connect to backend.** Make sure the API server is running."
                except Exception as e:
                    final_text = f"❌ Error: {str(e)}"

                response_placeholder.markdown(final_text or "*No response received.*")

                activity_placeholder.markdown(
                    build_feed_html(user_display_text, prompt_time, activity_events, is_live=False),
                    unsafe_allow_html=True,
                )

                st.session_state.messages.append({"role": "user", "content": user_display_text})
                st.session_state.messages.append({"role": "assistant", "content": final_text})
                st.session_state.activity_log.insert(0, {
                    "prompt": user_display_text,
                    "time": prompt_time,
                    "events": activity_events,
                })

                if audio_value:
                    st.session_state.audio_key += 1
                st.rerun()

# ---------------------------------------------------------------------------
# Tab 2: Tasks Dashboard
# ---------------------------------------------------------------------------
with tab_tasks:
    st.markdown("### ✅ Task Dashboard")

    if st.button("🔄 Refresh Tasks", key="refresh_tasks"):
        st.cache_data.clear()
        st.rerun()

    @st.cache_data(ttl=3)
    def fetch_tasks():
        return httpx.get(f"{BACKEND_URL}/tasks", timeout=10).json()

    try:
        tasks = fetch_tasks()
    except Exception:
        tasks = []
        st.warning("Cannot fetch tasks. Is the backend running?")

    if tasks:
        # Metrics
        todo = len([t for t in tasks if t["status"] == "todo"])
        in_progress = len([t for t in tasks if t["status"] == "in_progress"])
        done = len([t for t in tasks if t["status"] == "done"])

        st.markdown(f"""
        <div class="metric-row">
            <div class="metric-card">
                <div class="number">{todo}</div>
                <div class="label">⬜ To Do</div>
            </div>
            <div class="metric-card">
                <div class="number">{in_progress}</div>
                <div class="label">🔄 In Progress</div>
            </div>
            <div class="metric-card">
                <div class="number">{done}</div>
                <div class="label">✅ Done</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Kanban Board
        col_todo, col_inprog, col_done = st.columns(3)

        def render_task(task):
            priority_class = f"priority-{task['priority']}"
            status_class = f"status-{task['status']}"
            # Prepare card content by converting simple markdown to HTML
            desc_html = task.get('description', '').replace("\n", "<br>").replace("•", "&bull;").replace("**", "<b>").replace("</b>", "</b>").replace("◦", "&nbsp;&nbsp;&nbsp;&bull;")
            priority_tag = f"<span class='status-{task['priority']}'>{task['priority'].upper()}</span>"
            due_html = f"⏳ Due: {task['due_date']}" if task.get("due_date") else ""

            st.markdown(f"""
<div class="data-card task-card">
    <h4>✅ {task['title']}</h4>
    <div class="content">{desc_html}</div>
    <div class="meta">
        <div>Priority: {priority_tag}</div>
        <div>{due_html}</div>
    </div>
</div>
""", unsafe_allow_html=True)

        with col_todo:
            st.markdown("#### ⬜ To Do")
            for task in tasks:
                if task["status"] == "todo": render_task(task)

        with col_inprog:
            st.markdown("#### 🔄 In Progress")
            for task in tasks:
                if task["status"] == "in_progress": render_task(task)

        with col_done:
            st.markdown("#### ✅ Done")
            for task in tasks:
                if task["status"] == "done": render_task(task)

    else:
        st.info("No tasks yet. Use the chat to create some! Try: *\"Add a task to buy groceries with high priority\"*")


# ---------------------------------------------------------------------------
# Tab 3: Schedule
# ---------------------------------------------------------------------------
with tab_schedule:
    st.markdown("### 📅 Schedule")

    col_filter, _ = st.columns([1, 2])
    with col_filter:
        date_filter = st.date_input("Filter by date", value=None, key="schedule_date")

    if st.button("🔄 Refresh Events", key="refresh_events"):
        st.cache_data.clear()
        st.rerun()

    @st.cache_data(ttl=3)
    def fetch_events(date_iso):
        params = {"date": date_iso} if date_iso else {}
        return httpx.get(f"{BACKEND_URL}/events", params=params, timeout=10).json()

    try:
        events = fetch_events(date_filter.isoformat() if date_filter else None)
    except Exception:
        events = []
        st.warning("Cannot fetch events. Is the backend running?")

    if events:
        for event in events:
            try:
                start = datetime.fromisoformat(event["start_time"])
                end = datetime.fromisoformat(event["end_time"])
                time_str = f"{start.strftime('%b %d, %Y')} · {start.strftime('%I:%M %p')} – {end.strftime('%I:%M %p')}"
            except (ValueError, KeyError):
                time_str = f"{event.get('start_time', '?')} – {event.get('end_time', '?')}"

            desc_html = event.get('description', '').replace("\n", "<br>").replace("•", "&bull;").replace("**", "<b>").replace("◦", "&nbsp;&nbsp;&nbsp;&bull;")
            location = f" · 📍 {event['location']}" if event.get("location") else ""
            with st.container():
                st.markdown(f"""
<div class="data-card schedule-card">
    <h4>📅 {event['title']}</h4>
    <div class="content">{desc_html}</div>
    <div class="meta">{time_str}{location}</div>
</div>
""", unsafe_allow_html=True)
    else:
        st.info("No events scheduled. Try: *\"Schedule a team meeting for tomorrow at 10am\"*")


# ---------------------------------------------------------------------------
# Tab 4: Notes
# ---------------------------------------------------------------------------
with tab_notes:
    st.markdown("### 📝 Notes")

    col_search, col_tag = st.columns([2, 1])
    with col_search:
        search_query = st.text_input("🔍 Search notes", key="notes_search", placeholder="Search titles and content...")
    with col_tag:
        tag_filter = st.text_input("🏷️ Filter by tag", key="notes_tag", placeholder="e.g. work")

    if st.button("🔄 Refresh Notes", key="refresh_notes"):
        st.cache_data.clear()
        st.rerun()

    @st.cache_data(ttl=3)
    def fetch_notes(search, tag):
        params = {}
        if search: params["search"] = search
        if tag: params["tag"] = tag
        return httpx.get(f"{BACKEND_URL}/notes", params=params, timeout=10).json()

    try:
        notes = fetch_notes(search_query, tag_filter)
    except Exception:
        notes = []
        st.warning("Cannot fetch notes. Is the backend running?")

    if notes:
        for note in notes:
            tags_html = ""
            if note.get("tags"):
                for tag in note["tags"].split(","):
                    tag = tag.strip()
                    if tag:
                        tags_html += f'<span class="tag-chip">{tag}</span>'

            # Truncate content for preview (more generous limit)
            content_preview = note.get("content", "")[:1500]
            if len(note.get("content", "")) > 1500:
                content_preview += "..."

            try:
                updated = datetime.fromisoformat(note["updated_at"])
                time_str = updated.strftime("%b %d, %Y %I:%M %p")
            except (ValueError, KeyError):
                time_str = note.get("updated_at", "")

            # Prepare card content
            preview_html = content_preview.replace("\n", "<br>").replace("•", "&bull;").replace("**", "<b>").replace("◦", "&nbsp;&nbsp;&nbsp;&bull;")
            
            with st.container():
                st.markdown(f"""
<div class="data-card note-card">
    <h4>📝 {note['title']}</h4>
    <div class="content">{preview_html}</div>
    <div class="meta">
        <div>{tags_html}</div>
        <div>Updated: {time_str}</div>
    </div>
</div>
""", unsafe_allow_html=True)
    else:
        st.info("No notes yet. Try: *\"Take a note about project requirements\"*")


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.text_input("Backend URL", value=BACKEND_URL, disabled=True)
    st.text_input("Session ID", value=st.session_state.session_id, disabled=True)
    st.markdown("---")
    st.markdown("### 🏗️ Architecture")
    st.markdown("""
    ```
    Coordinator Agent
    ├── 🗂️ TaskManager
    │   └── MCP: task_server
    ├── 📅 ScheduleManager
    │   └── MCP: schedule_server
    └── 📝 NotesManager
        └── MCP: notes_server
    ```
    """)
    st.markdown("---")
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.session_state.activity_log = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()
