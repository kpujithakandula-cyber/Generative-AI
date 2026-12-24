import os
import json
import base64
import secrets
import hashlib
import urllib.parse
import asyncio

import requests
from flask import Flask, redirect, request, session, url_for
from dotenv import load_dotenv

from mcp import ClientSession
from mcp.client.streamable_http import (
    streamable_http_client,
    create_mcp_http_client,
)


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv()

AUTH0_DOMAIN = os.getenv("AUTH0_DOMAIN")
CLIENT_ID = os.getenv("AUTH0_CLIENT_ID")
CLIENT_SECRET = os.getenv("AUTH0_CLIENT_SECRET")
AUDIENCE = os.getenv("AUTH0_AUDIENCE")
CALLBACK_URL = os.getenv("AUTH0_CALLBACK_URL")

if not all([
    AUTH0_DOMAIN,
    CLIENT_ID,
    CLIENT_SECRET,
    AUDIENCE,
    CALLBACK_URL,
]):
    raise RuntimeError(
        "Missing required Auth0 configuration in .env"
    )


# --------------------------------------------------
# FLASK APPLICATION
# --------------------------------------------------

app = Flask(__name__)

app.secret_key = secrets.token_hex(32)

BASE_URL = f"https://{AUTH0_DOMAIN}"

TOKEN_DATA = None


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():
    return """
        <h2>Calculator MCP - Auth0 Login Test</h2>
        <p>Click below to authenticate with Auth0.</p>
        <a href="/login">Login with Auth0</a>
    """


# --------------------------------------------------
# AUTH0 LOGIN
# --------------------------------------------------

@app.route("/login")
def login():

    state = secrets.token_urlsafe(32)

    code_verifier = secrets.token_urlsafe(64)

    code_challenge = base64.urlsafe_b64encode(
        hashlib.sha256(
            code_verifier.encode()
        ).digest()
    ).decode().rstrip("=")

    session["oauth_state"] = state
    session["code_verifier"] = code_verifier

    params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": CALLBACK_URL,
        "audience": AUDIENCE,
        "scope": "openid profile email tool:multiply tool:divide",
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }

    authorization_url = (
        f"{BASE_URL}/authorize?"
        + urllib.parse.urlencode(params)
    )

    return redirect(authorization_url)


# --------------------------------------------------
# AUTH0 CALLBACK
# --------------------------------------------------

@app.route("/callback")
def callback():

    global TOKEN_DATA

    if request.args.get("error"):
        return (
            "Auth0 login error: "
            + request.args.get(
                "error_description",
                request.args.get("error"),
            ),
            400,
        )

    returned_state = request.args.get("state")

    if (
        not returned_state
        or returned_state != session.get("oauth_state")
    ):
        return (
            "Invalid OAuth state. Please restart login.",
            400,
        )

    code = request.args.get("code")

    code_verifier = session.get("code_verifier")

    if not code or not code_verifier:
        return (
            "Authorization code or PKCE verifier is missing.",
            400,
        )

    token_url = f"{BASE_URL}/oauth/token"

    payload = {
        "grant_type": "authorization_code",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": code,
        "redirect_uri": CALLBACK_URL,
        "code_verifier": code_verifier,
    }

    response = requests.post(
        token_url,
        json=payload,
        timeout=30,
    )

    if not response.ok:
        app.logger.error(
            "Auth0 token exchange failed: %s",
            response.status_code,
        )

        return (
            f"Token exchange failed: {response.status_code}"
            f"<pre>{response.text}</pre>",
            400,
        )

    TOKEN_DATA = response.json()

    session.pop("oauth_state", None)
    session.pop("code_verifier", None)

    return redirect(url_for("token"))


# --------------------------------------------------
# DISPLAY ACCESS TOKEN CLAIMS
# --------------------------------------------------

@app.route("/token")
def token():

    if not TOKEN_DATA:
        return (
            "No access token available. Please log in first.",
            401,
        )

    access_token = TOKEN_DATA.get("access_token", "")

    try:
        parts = access_token.split(".")

        payload = parts[1]

        payload += "=" * (-len(payload) % 4)

        claims = json.loads(
            base64.urlsafe_b64decode(payload)
        )

    except Exception:
        return (
            "Could not decode access token payload.",
            400,
        )

    audience = claims.get("aud")

    scope = claims.get("scope", "")

    permissions = claims.get("permissions", [])

    return f"""
        <h2>Auth0 Login Successful!</h2>

        <h3>Access Token Claims</h3>

        <p><b>Audience:</b></p>
        <pre>{json.dumps(audience, indent=2)}</pre>

        <p><b>Scope:</b></p>
        <pre>{scope}</pre>

        <p><b>Permissions:</b></p>
        <pre>{json.dumps(permissions, indent=2)}</pre>

        <p><b>Token type:</b>
        {TOKEN_DATA.get('token_type')}</p>

        <p><b>Expires in:</b>
        {TOKEN_DATA.get('expires_in')} seconds</p>

        <p>Access token is stored privately in the application.</p>
    """


# --------------------------------------------------
# CALL PROTECTED MCP TOOLS
# --------------------------------------------------

async def call_protected_tool(tool_name, arguments):

    access_token = TOKEN_DATA["access_token"]

    # Create HTTP client with Auth0 bearer token
    async with create_mcp_http_client(
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    ) as http_client:

        # Connect to protected MCP server
        async with streamable_http_client(
            "http://127.0.0.1:3002/",
            http_client=http_client,
        ) as (read_stream, write_stream):

            # Create MCP client session
            async with ClientSession(
                read_stream,
                write_stream,
            ) as client:

                # Initialize MCP connection
                await client.initialize()

                # Execute requested MCP tool
                result = await client.call_tool(
                    tool_name,
                    arguments,
                )

                return result


# --------------------------------------------------
# TEST PROTECTED MCP TOOLS
# --------------------------------------------------

@app.route("/test")
def test_tools():

    if not TOKEN_DATA:
        return (
            "Please log in first.",
            401,
        )

    try:

        # Test multiply
        multiply_result = asyncio.run(
            call_protected_tool(
                "multiply",
                {
                    "a": 6,
                    "b": 7,
                },
            )
        )

        # Test divide
        divide_result = asyncio.run(
            call_protected_tool(
                "divide",
                {
                    "a": 20,
                    "b": 4,
                },
            )
        )

        return f"""
            <h2>Protected MCP Tool Test Successful!</h2>

            <h3>Multiply (6 × 7)</h3>
            <pre>{multiply_result}</pre>

            <h3>Divide (20 ÷ 4)</h3>
            <pre>{divide_result}</pre>
        """

    except Exception as error:

        app.logger.exception(
            "Protected MCP test failed"
        )

        return (
            f"<h2>MCP Tool Test Failed</h2>"
            f"<pre>{error}</pre>",
            500,
        )


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    print("Starting Auth0 login application...")

    print(
        "Open http://localhost:3000 in your browser"
    )

    app.run(
        host="127.0.0.1",
        port=3000,
        debug=False,
    )
