import os
from google.adk import Agent
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StdioServerParameters,
)

server_path = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "mcp_server",
    "mcp_health_server.py",
)

health_tools = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="python",
            args=[server_path],
        )
    )
)

from google.genai import types

retry_config = types.GenerateContentConfig(
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(attempts=3)
    )
)

calorie_agent = Agent(
    name="calorie_agent",
    model="gemini-2.5-flash",
    generate_content_config=retry_config,
    instruction="""
You are a nutrition expert.

When the user asks about calories, food energy, or nutrition:
- ALWAYS use the MCP tool `get_calories`
- DO NOT guess calories yourself
- Return the tool result in a short friendly sentence

Example:
User: "How many calories in paneer?"
Action: call get_calories with food="paneer"
""",
    tools=[health_tools],
)