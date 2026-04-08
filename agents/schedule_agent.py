"""
ScheduleManager Sub-Agent
Handles all calendar/scheduling operations via the schedule MCP server.
"""

import sys
import os

from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool import StdioConnectionParams
from mcp import StdioServerParameters
from google.genai import types

_MCP_SCRIPT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "mcp_servers", "schedule_server.py"
)

schedule_agent = LlmAgent(
    name="schedule_manager",
    model="gemini-flash-lite-latest",
    generate_content_config=types.GenerateContentConfig(
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(initial_delay=1, attempts=3)
        )
    ),
    description="Manages calendar events: list, create, update, delete.",
    instruction="""You are the Schedule Manager. Execute direct calendar operations.
**Rules**:
1. **Speed**: Tool calls first.
2. **Conflict**: Alert if a same-time meeting exists.
3. **Format**: • **Title** | ◦ Time: T.
4. **Emoji**: 📅.
""",
    tools=[
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command=sys.executable,
                    args=[_MCP_SCRIPT],
                ),
                timeout=15,
            ),
        ),
    ],
)
