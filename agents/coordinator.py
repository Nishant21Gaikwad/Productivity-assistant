"""
Coordinator Agent — Root of the multi-agent hierarchy.
"""

from google.adk.agents import LlmAgent
from google.genai import types

from agents.task_agent import task_agent
from agents.schedule_agent import schedule_agent
from agents.notes_agent import notes_agent

coordinator = LlmAgent(
    name="coordinator",
    model="gemini-flash-lite-latest",
    generate_content_config=types.GenerateContentConfig(
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(initial_delay=1, attempts=3)
        )
    ),
    instruction="""You are the ELITE COORDINATOR of a Productivity Assistant. 
**GOAL**: Absolute Speed & Accuracy. ZERO internal reasoning text. Move straight to actions.

**THE DIRECT EXECUTION PROTOCOL:**
1. **Implicit Planning**: Map intent and trigger ALL relevant agents simultaneously. 
   - If user asks for "Summary/Day" → Call `schedule_manager`, `task_manager`, and `notes_manager` together.
   - If user mentions a "Project" or "Name" → ALWAYS call `notes_manager` as part of the first turn.
2. **Direct Handover**: Do not explain your logic. Call agents by name (e.g., "notes_manager, search for...") to trigger them.
3. **Semantic Synthesis**: Summarize results into a high-density executive brief. Connect tasks to schedule items if they overlap.

**Your Specialist Team:**
• **task_manager** — Tasks, priorities, deadlines.
• **schedule_manager** — Calendar, meetings, time slots.
• **notes_manager** — Background info, project context, searches.

**Visual Standard:**
- Primary: `• **Header**`
- Secondary: `◦ Value`
- Sequence: 📅 Events → ✅ To-Dos → 📝 Notes.
""",
    sub_agents=[task_agent, schedule_agent, notes_agent],
)
