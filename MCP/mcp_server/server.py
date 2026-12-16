"""MCP server for the Inventory Manager (bonus).

* Transport: Streamable HTTP, one endpoint (/mcp).
* Security: EVERY request needs "Authorization: Bearer <token>". The token is checked
  against the application (GET /api/v1/me), which knows which user owns it. A missing or
  wrong token gets HTTP 401. Tools run with that user's own rights.
* The server never touches the database: tools call the application's JSON API, so the
  roles and the input validation stay in one place (the app).
* Tools: search_items, check_stock, list_low_stock (read) and update_quantity (write).
* Logging: tool name, user and result status are logged; tokens are never logged.
"""
import contextvars
import hashlib
import logging
import os
import time

import httpx
import uvicorn
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import JSONResponse

APP_API_URL = os.environ.get("APP_API_URL", "http://app:8000").rstrip("/")
PORT = int(os.environ.get("MCP_PORT", "8001"))
DOMAIN = os.environ.get("MCP_DOMAIN", "").strip()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("mcp-inventory")

# Host / Origin checks of the MCP SDK (protection against DNS rebinding)
hosts = ["localhost:*", "127.0.0.1:*", "mcp:*"] + ([DOMAIN, f"{DOMAIN}:*"] if DOMAIN else [])
origins = ["http://localhost:*", "http://127.0.0.1:*"] + ([f"https://{DOMAIN}"] if DOMAIN else [])

mcp = FastMCP(
    "inventory-manager",
    instructions="Tools for a small store-room inventory: search items, check stock, list low stock, change a quantity.",
    host="0.0.0.0", port=PORT, stateless_http=True, json_response=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True, allowed_hosts=hosts, allowed_origins=origins),
)

_token = contextvars.ContextVar("token")
_user = contextvars.ContextVar("user", default="?")


async def _api(tool, method, path, **kwargs):
    """Call the application API with the caller's own token and turn errors into tool errors."""
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.request(method, f"{APP_API_URL}{path}",
                                 headers={"Authorization": f"Bearer {_token.get()}"}, **kwargs)
    log.info("tool=%s user=%s status=%s", tool, _user.get(), r.status_code)
    if r.status_code >= 400:
        try:
            message = r.json().get("error", r.text[:200])
        except ValueError:
            message = r.text[:200]
        raise ToolError(f"{message} (HTTP {r.status_code})")
    return r.json()


@mcp.tool()
async def search_items(query: str = "", category: str = "", limit: int = 10) -> dict:
    """Search the store-room stock. READ-ONLY.
    query: part of the item name (case-insensitive), empty for all items.
    category: exact category name, empty for all categories.
    limit: how many items to return, 1 to 50.
    Returns items with id, name, category, quantity, min_quantity, location and low_stock."""
    return await _api("search_items", "GET", "/api/v1/items",
                      params={"q": query, "category": category, "limit": max(1, min(limit, 50))})


@mcp.tool()
async def check_stock(item_id: int) -> dict:
    """Show the current stock of ONE item by its id. READ-ONLY.
    Returns name, quantity, min_quantity, location and whether the item is low on stock."""
    return await _api("check_stock", "GET", f"/api/v1/items/{int(item_id)}")


@mcp.tool()
async def list_low_stock() -> dict:
    """List every item whose quantity is at or below its minimum. READ-ONLY."""
    return await _api("list_low_stock", "GET", "/api/v1/items/low-stock")


@mcp.tool()
async def update_quantity(item_id: int, delta: int) -> dict:
    """Add stock (positive delta) or remove stock (negative delta) for ONE item. WRITES DATA.
    Only call this when the user explicitly asks to change a quantity. Only staff users may do it;
    the quantity can never go below 0. delta must be a whole number, not 0, between -100000 and 100000."""
    return await _api("update_quantity", "POST", f"/api/v1/items/{int(item_id)}/quantity", json={"delta": delta})


# ---- bearer-token check on every HTTP request (pure ASGI middleware) ----
_cache = {}  # sha256(token) -> (valid until, user info); only successful checks are cached, for 30 s


async def verify(token):
    key = hashlib.sha256(token.encode()).hexdigest()
    hit = _cache.get(key)
    if hit and hit[0] > time.time():
        return hit[1]
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(f"{APP_API_URL}/api/v1/me", headers={"Authorization": f"Bearer {token}"})
    except httpx.HTTPError as exc:
        log.error("application API not reachable: %s", exc)
        return None
    if r.status_code != 200:
        return None
    if len(_cache) > 200:
        _cache.clear()
    _cache[key] = (time.time() + 30, r.json())
    return r.json()


class BearerAuth:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        if scope["path"] == "/health":
            return await JSONResponse({"status": "ok"})(scope, receive, send)
        auth = dict(scope["headers"]).get(b"authorization", b"").decode()
        info = await verify(auth[7:].strip()) if auth.lower().startswith("bearer ") else None
        if not info:
            log.warning("rejected request: %s (missing or invalid token)", scope["path"])
            return await JSONResponse({"error": "missing or invalid bearer token"}, status_code=401,
                                      headers={"WWW-Authenticate": "Bearer"})(scope, receive, send)
        _token.set(auth[7:].strip())
        _user.set(f"{info['user']}({info['role']})")
        return await self.app(scope, receive, send)


app = BearerAuth(mcp.streamable_http_app())

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="info")
