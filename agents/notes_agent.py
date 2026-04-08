"""
NotesManager Sub-Agent
Handles all note-taking and retrieval via the notes MCP server.
"""

import sys
import os

from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool import StdioConnectionParams
from mcp import StdioServerParameters
from google.genai import types

_MCP_SCRIPT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "mcp_servers", "notes_server.py"
)

notes_agent = LlmAgent(
    name="notes_manager",
    model="gemini-flash-lite-latest",
    generate_content_config=types.GenerateContentConfig(
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(initial_delay=1, attempts=3)
        )
    ),
    description="Manages notes: search, create, update.",
    instruction="""You are the Notes Manager. Execute direct knowledge base operations.
**Rules**:
1. **Speed**: Tool calls first.
2. **Context**: If you find an "action item," suggest creating a task via `task_manager`.
3. **Format**: • **Title** | ◦ Content: C.
4. **Emoji**: 📝.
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
