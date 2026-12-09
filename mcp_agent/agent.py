
import os
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StreamableHTTPConnectionParams,
)
from mcp import StdioServerParameters


# Load environment variables from this agent's .env file
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# GitHub authentication
github_token = os.getenv("GITHUB_TOKEN")

if not github_token:
    raise ValueError("Add GITHUB_TOKEN to mcp_agent/.env")

# Directory accessible to the filesystem MCP server
folder = BASE_DIR / "files"
folder.mkdir(parents=True, exist_ok=True)


# Local filesystem MCP server
filesystem_tools = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="npx",
            args=[
                "-y",
                "@modelcontextprotocol/server-filesystem",
                str(folder),
            ],
        )
    )
)


# GitHub MCP server
github_tools = MCPToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://api.githubcopilot.com/mcp/",
        headers={
            "Authorization": f"Bearer {github_token}",
        },
    )
)


root_agent = Agent(
    name="github_publisher",
    model="gemini-3.5-flash",
    instruction=f"""
You have access to filesystem and GitHub MCP servers.

Use their tools to manage local files and handle GitHub workflows.

Local files are located in:
{folder}

Use absolute paths for filesystem operations.

Do not publish, push, delete, or overwrite remote GitHub
content without explicit user approval.
""",
    tools=[
        filesystem_tools,
        github_tools,
    ],
)
