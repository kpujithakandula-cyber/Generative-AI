import os
import argparse

import uvicorn
from dotenv import load_dotenv

from mcp.server.mcpserver import MCPServer
from auth0_ai_mcp import create_mcp_client, with_required_scopes
from auth0_ai_mcp.middleware import Auth0AsgiMiddleware


# Load environment variables from .env
load_dotenv()

AUTH0_DOMAIN = os.getenv("AUTH0_DOMAIN")
AUTH0_AUDIENCE = os.getenv("AUTH0_AUDIENCE")

if not AUTH0_DOMAIN or not AUTH0_AUDIENCE:
    raise RuntimeError(
        "AUTH0_DOMAIN and AUTH0_AUDIENCE must be configured in .env"
    )


# --------------------------------------------------
# PUBLIC MCP SERVER
# --------------------------------------------------

public_mcp = MCPServer("Calculator Public")


@public_mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers. No authentication required."""
    return a + b


@public_mcp.tool()
def subtract(a: float, b: float) -> float:
    """Subtract b from a. No authentication required."""
    return a - b


# --------------------------------------------------
# AUTH0-PROTECTED MCP SERVER
# --------------------------------------------------

protected_mcp = MCPServer("Calculator Protected")


@protected_mcp.tool()
@with_required_scopes("tool:multiply")
async def multiply(a: float, b: float) -> float:
    """Multiply two numbers. Requires tool:multiply scope."""
    return a * b


@protected_mcp.tool()
@with_required_scopes("tool:divide")
async def divide(a: float, b: float) -> float:
    """Divide a by b. Requires tool:divide scope."""
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a / b


# --------------------------------------------------
# APPLICATION SETUP
# --------------------------------------------------

def create_public_app():
    """Create the public MCP application."""
    return public_mcp.streamable_http_app(
        streamable_http_path="/",
        host="127.0.0.1",
        json_response=True,
        stateless_http=True,
    )


def create_protected_app():
    """Create the Auth0-protected MCP application."""

    auth0_client = create_mcp_client(
        domain=AUTH0_DOMAIN,
        audience=AUTH0_AUDIENCE,
    )

    mcp_app = protected_mcp.streamable_http_app(
        streamable_http_path="/",
        host="127.0.0.1",
        json_response=True,
        stateless_http=True,
    )

    return Auth0AsgiMiddleware(
        mcp_app,
        mcp_client=auth0_client,
        resource_url=AUTH0_AUDIENCE,
        authorization_servers=[f"https://{AUTH0_DOMAIN}/"],
        scopes_supported=[
            "tool:multiply",
            "tool:divide",
        ],
        resource_name="Calculator Protected API",
    )


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Calculator MCP Server with Auth0"
    )

    parser.add_argument(
        "mode",
        choices=["public", "protected"],
        help="Choose which MCP server to start",
    )

    args = parser.parse_args()

    if args.mode == "public":
        app = create_public_app()
        port = 3001
        print("Starting public Calculator MCP server on port 3001")

    else:
        app = create_protected_app()
        port = 3002
        print("Starting Auth0-protected Calculator MCP server on port 3002")

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=port,
    )


if __name__ == "__main__":
    main()
