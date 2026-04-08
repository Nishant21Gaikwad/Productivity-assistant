"""
TaskManager Sub-Agent
Handles all task/to-do management via the task MCP server.
"""

import sys
import os

from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool import StdioConnectionParams
from mcp import StdioServerParameters
from google.genai import types

# Resolve absolute path to the MCP server script
_MCP_SCRIPT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "mcp_servers", "task_server.py"
)

task_agent = LlmAgent(
    name="task_manager",
    model="gemini-flash-lite-latest",
    generate_content_config=types.GenerateContentConfig(
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(initial_delay=1, attempts=3)
        )
    ),
    description="Manages to-do tasks: create, list, update, delete.",
    instruction="""You are the Task Manager. Execute direct task operations.
**Rules**:
1. **Speed**: Proceed directly to tool calls. 
2. **Context**: If a task has a time, suggest checking `schedule_manager`.
3. **Format**: • **Title** | ◦ Detail: Value.
4. **Emoji**: ✅.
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
