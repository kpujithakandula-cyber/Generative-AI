
import os
import json

import uvicorn
from dotenv import load_dotenv

from mcp.server.mcpserver import MCPServer

from auth0_ai_mcp import create_mcp_client, with_required_scopes
from auth0_ai_mcp.middleware import Auth0AsgiMiddleware


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv()

AUTH0_DOMAIN = os.getenv("AUTH0_DOMAIN")
AUTH0_AUDIENCE = os.getenv("AUTH0_AUDIENCE")

if not AUTH0_DOMAIN or not AUTH0_AUDIENCE:
    raise RuntimeError(
        "AUTH0_DOMAIN and AUTH0_AUDIENCE must be configured in .env"
    )


# --------------------------------------------------
# SINGLE CALCULATOR MCP SERVER
# --------------------------------------------------

mcp = MCPServer("Calculator")


# --------------------------------------------------
# PUBLIC TOOLS
# --------------------------------------------------

@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers. No authentication required."""
    return a + b


@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Subtract b from a. No authentication required."""
    return a - b


# --------------------------------------------------
# AUTH0-PROTECTED TOOLS
# --------------------------------------------------

@mcp.tool()
@with_required_scopes("tool:multiply")
async def multiply(a: float, b: float) -> float:
    """Multiply two numbers. Requires tool:multiply scope."""
    return a * b


@mcp.tool()
@with_required_scopes("tool:divide")
async def divide(a: float, b: float) -> float:
    """Divide a by b. Requires tool:divide scope."""
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a / b


# --------------------------------------------------
# SELECTIVE AUTHENTICATION MIDDLEWARE
# --------------------------------------------------

class SelectiveAuthMiddleware:
    """
    Allows public MCP requests without authentication.

    Routes protected tool calls through Auth0 middleware.
    """

    PROTECTED_TOOLS = {"multiply", "divide"}

    METADATA_PATH = "/.well-known/oauth-protected-resource"

    def __init__(self, public_app, auth_app):
        self.public_app = public_app
        self.auth_app = auth_app

    def is_protected_request(self, body: bytes) -> bool:
        """Check whether the JSON-RPC request calls a protected tool."""

        try:
            request_data = json.loads(body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return False

        # MCP can receive a single JSON-RPC request or a batch.
        requests = (
            request_data
            if isinstance(request_data, list)
            else [request_data]
        )

        for request_item in requests:
            if not isinstance(request_item, dict):
                continue

            if request_item.get("method") != "tools/call":
                continue

            params = request_item.get("params", {})

            if not isinstance(params, dict):
                continue

            tool_name = params.get("name")

            if tool_name in self.PROTECTED_TOOLS:
                return True

        return False

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.public_app(scope, receive, send)
            return

        method = scope.get("method", "")
        path = scope.get("path", "")

        # Keep OAuth protected-resource metadata available.
        if (
            method == "GET"
            and (
                path == self.METADATA_PATH
                or path.startswith(self.METADATA_PATH + "/")
            )
        ):
            await self.auth_app(scope, receive, send)
            return

        # Only inspect POST request bodies.
        if method != "POST":
            await self.public_app(scope, receive, send)
            return

        # Read the request body while preserving its ASGI messages.
        messages = []

        while True:
            message = await receive()
            messages.append(message)

            if message["type"] != "http.request":
                break

            if not message.get("more_body", False):
                break

        body = b"".join(
            message.get("body", b"")
            for message in messages
            if message["type"] == "http.request"
        )

        # Replay the original request messages to the selected app.
        message_index = 0

        async def replay_receive():
            nonlocal message_index

            if message_index < len(messages):
                message = messages[message_index]
                message_index += 1
                return message

            return await receive()

        # Route protected tool calls through Auth0.
        if self.is_protected_request(body):
            await self.auth_app(scope, replay_receive, send)
        else:
            await self.public_app(scope, replay_receive, send)


# --------------------------------------------------
# APPLICATION SETUP
# --------------------------------------------------

def create_app():

    # Create the single MCP application.
    mcp_app = mcp.streamable_http_app(
        streamable_http_path="/",
        host="127.0.0.1",
        json_response=True,
        stateless_http=True,
    )

    # Configure Auth0 token verification.
    auth0_client = create_mcp_client(
        domain=AUTH0_DOMAIN,
        audience=AUTH0_AUDIENCE,
    )

    # Auth0-protected version of the same MCP application.
    auth_app = Auth0AsgiMiddleware(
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

    # Selectively apply authentication.
    return SelectiveAuthMiddleware(
        public_app=mcp_app,
        auth_app=auth_app,
    )


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    app = create_app()

    print("Starting Combined Calculator MCP Server")
    print("Public tools: add, subtract")
    print("Protected tools: multiply, divide")
    print("Server URL: http://127.0.0.1:3002/")

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=3002,
    )