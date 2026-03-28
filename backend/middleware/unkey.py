"""Unkey API key verification + rate limiting middleware.

Uses pure ASGI middleware (not BaseHTTPMiddleware) to properly support WebSockets.
"""

import os
import httpx
from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.requests import Request
from starlette.responses import JSONResponse

UNKEY_API_ID = os.environ.get("UNKEY_API_ID", "")

SKIP_PATHS = {"/api/health", "/docs", "/openapi.json"}


class UnkeyMiddleware:
    """Validates API keys via Unkey on all /api/* HTTP routes.

    WebSocket connections and non-API routes pass through unmodified.
    """

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        # Only intercept HTTP requests to /api/* paths
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        if not path.startswith("/api") or path in SKIP_PATHS:
            await self.app(scope, receive, send)
            return

        # Skip if Unkey is not configured (local dev)
        if not UNKEY_API_ID:
            await self.app(scope, receive, send)
            return

        # Extract API key from headers or query params
        request = Request(scope)
        api_key = request.headers.get("x-api-key") or request.query_params.get("api_key")

        if not api_key:
            response = JSONResponse(status_code=401, content={"detail": "Missing API key"})
            await response(scope, receive, send)
            return

        # Verify key with Unkey
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    "https://api.unkey.dev/v1/keys.verifyKey",
                    json={"apiId": UNKEY_API_ID, "key": api_key},
                    timeout=5.0,
                )
                data = resp.json()

                if not data.get("valid"):
                    code = data.get("code", "UNKNOWN")
                    if code == "RATE_LIMITED":
                        response = JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})
                    else:
                        response = JSONResponse(status_code=401, content={"detail": f"Invalid API key: {code}"})
                    await response(scope, receive, send)
                    return

                # Store metadata in scope state for downstream use
                scope.setdefault("state", {})
                scope["state"]["unkey_meta"] = data.get("meta", {})
                scope["state"]["unkey_owner"] = data.get("ownerId", "")

        except httpx.TimeoutException:
            # Fail open on timeout
            pass
        except Exception:
            # Fail open on unexpected errors
            pass

        await self.app(scope, receive, send)
