"""Tests of the bonus: token security, MCP tools, roles, input validation and the agent loop.

Run against the local stack (needs the libraries in tests/requirements.txt):
  docker compose -f compose.yaml -f compose.bonus.yaml -f compose.bonus.local.yaml up -d --build
  python tests/test_bonus.py [mcp_base_url] [app_base_url]

Tokens are read from the .env file (never printed). The agent loop is tested with a scripted
stand-in for the language model, so no API key is needed here; the real Gemini call is
checked on the server through the /agent page.
"""
import asyncio
import json
import os
import re
import sys
from pathlib import Path

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

ROOT = Path(__file__).resolve().parents[1]
env = {}
for line in (ROOT / ".env").read_text().splitlines():
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
os.environ.update({"SECRET_KEY": env["SECRET_KEY"], "MCP_URL": "http://localhost:8001/mcp"})
sys.path.insert(0, str(ROOT / "app"))
import agent  # noqa: E402  (the real agent module of the application)

MCP = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8001").rstrip("/")
APP = (sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8080").rstrip("/")
TOKENS = dict(p.split(":", 1) for p in env["API_TOKENS"].split(","))
STAFF, MANAGER = TOKENS["staff1"], TOKENS["manager1"]
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")


async def tool(token, name, args=None):
    """Call one tool through the real MCP client. Returns (is_error, parsed_json_or_text)."""
    async with streamablehttp_client(f"{MCP}/mcp", headers={"Authorization": f"Bearer {token}"}) as (r, w, _):
        async with ClientSession(r, w) as s:
            await s.initialize()
            res = await s.call_tool(name, args or {})
            text = "".join(b.text for b in res.content if getattr(b, "type", "") == "text")
            try:
                return res.isError, json.loads(text)
            except ValueError:
                return res.isError, text


async def main():
    # ---- security: token on every request ----
    h = httpx.get(f"{MCP}/health")
    check("MCP server health endpoint", h.status_code == 200)
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    hdr = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}
    r = httpx.post(f"{MCP}/mcp", json=body, headers=hdr)
    check("MCP: request without token is rejected (401)", r.status_code == 401, f"status={r.status_code}")
    r = httpx.post(f"{MCP}/mcp", json=body, headers={**hdr, "Authorization": "Bearer not-a-real-token"})
    check("MCP: request with a wrong token is rejected (401)", r.status_code == 401, f"status={r.status_code}")
    r = httpx.get(f"{APP}/api/v1/items")
    check("API: request without token is rejected (401)", r.status_code == 401, f"status={r.status_code}")
    r = httpx.get(f"{APP}/api/v1/me", headers={"Authorization": "Bearer nope"})
    check("API: wrong token is rejected (401)", r.status_code == 401)
    me = httpx.get(f"{APP}/api/v1/me", headers={"Authorization": f"Bearer {STAFF}"}).json()
    check("API: a token belongs to one user and role", me == {"user": "staff1", "role": "staff"}, str(me))

    # ---- discovery ----
    async with streamablehttp_client(f"{MCP}/mcp", headers={"Authorization": f"Bearer {MANAGER}"}) as (r_, w_, _):
        async with ClientSession(r_, w_) as s:
            await s.initialize()
            tools = (await s.list_tools()).tools
    names = sorted(t.name for t in tools)
    check("MCP: 4 tools are listed, each with description and typed schema",
          names == ["check_stock", "list_low_stock", "search_items", "update_quantity"]
          and all(t.description and t.inputSchema.get("properties") is not None for t in tools), str(names))

    # ---- read tools ----
    err, data = await tool(MANAGER, "search_items", {"query": "arduino"})
    check("search_items finds the Arduino board", not err and data["count"] >= 1 and "Arduino" in data["items"][0]["name"])
    item_id = data["items"][0]["id"]
    err, data = await tool(MANAGER, "check_stock", {"item_id": item_id})
    start_qty = data["quantity"]
    check("check_stock returns the quantity", not err and data["id"] == item_id and isinstance(start_qty, int), f"qty={start_qty}")
    err, data = await tool(MANAGER, "list_low_stock")
    check("list_low_stock returns low items", not err and data["count"] >= 1 and all(i["low_stock"] for i in data["items"]))
    err, data = await tool(MANAGER, "check_stock", {"item_id": 99999999})
    check("check_stock on an unknown id is a clear error", err and "no item" in str(data), str(data)[:80])

    # ---- write tool: roles and validation ----
    err, data = await tool(MANAGER, "update_quantity", {"item_id": item_id, "delta": 1})
    check("manager cannot change stock (role check)", err and "403" in str(data), str(data)[:90])
    err, data = await tool(STAFF, "update_quantity", {"item_id": item_id, "delta": 2})
    check("staff can add stock", not err and data["quantity"] == start_qty + 2, f"qty={data.get('quantity') if isinstance(data, dict) else data}")
    err, data = await tool(STAFF, "update_quantity", {"item_id": item_id, "delta": -2})
    check("staff can remove stock again", not err and data["quantity"] == start_qty)
    err, data = await tool(STAFF, "update_quantity", {"item_id": item_id, "delta": -(start_qty + 1000)})
    check("removing more than the stock is refused (409)", err and "409" in str(data), str(data)[:90])
    err, data = await tool(STAFF, "update_quantity", {"item_id": item_id, "delta": 0})
    check("delta 0 is refused (422)", err and "422" in str(data))
    err, data = await tool(STAFF, "update_quantity", {"item_id": item_id, "delta": 10**9})
    check("huge delta is refused (422)", err and "422" in str(data))
    err, data = await tool(STAFF, "update_quantity", {"item_id": 99999999, "delta": 1})
    check("unknown item is refused (404)", err and "404" in str(data))
    err, _ = await tool(STAFF, "check_stock", {"item_id": "abc"})
    check("wrong argument type is rejected by the typed schema", err)

    # ---- the in-app agent: discovers tools, chains at least two calls ----
    seen = {}

    def fake_llm(contents, declarations):
        """Scripted stand-in for the language model: search, then check stock, then answer."""
        seen["declared"] = [d["name"] for d in declarations]
        calls = sum(1 for c in contents for p in c.get("parts", []) if "functionResponse" in p)
        if calls == 0:
            return {"candidates": [{"content": {"role": "model", "parts": [{"functionCall": {"name": "search_items", "args": {"query": "arduino"}}}]}}]}
        if calls == 1:
            last = [p["functionResponse"]["response"]["result"] for c in contents for p in c.get("parts", []) if "functionResponse" in p][-1]
            found = json.loads(last)["items"][0]["id"]
            return {"candidates": [{"content": {"role": "model", "parts": [{"functionCall": {"name": "check_stock", "args": {"item_id": found}}}]}}]}
        return {"candidates": [{"content": {"role": "model", "parts": [{"text": "The Arduino board is in stock."}]}}]}

    out = await agent.run_agent(agent.api.internal_token("staff1"), "How many Arduino boards are there?", llm=fake_llm)
    check("agent discovered the tools from the MCP server (not hard-coded)",
          sorted(seen["declared"]) == names and sorted(out["tools"]) == names)
    check("agent finished a multi-step task (2 chained tool calls)",
          [s["tool"] for s in out["steps"]] == ["search_items", "check_stock"] and "Arduino" in out["answer"], str([s["tool"] for s in out["steps"]]))
    bad = await agent.run_agent(agent.api.internal_token("manager1"), "Add 3 Arduino boards", llm=lambda c, d: {"candidates": [{"content": {"role": "model", "parts": [
        {"functionCall": {"name": "update_quantity", "args": {"item_id": item_id, "delta": 3}}}] if not any("functionResponse" in p for x in c for p in x.get("parts", [])) else [{"text": "Not allowed."}]}}]})
    check("agent acts with the user's own rights (manager write is refused)", bad["steps"] and bad["steps"][0]["error"])
    check("clean_schema keeps only keys the language model accepts",
          agent.clean_schema({"type": "object", "title": "X", "properties": {"a": {"type": "string", "default": "", "title": "A"}}, "required": []})
          == {"type": "object", "properties": {"a": {"type": "string"}}, "required": []})


asyncio.run(main())
print(f"\n{sum(results)}/{len(results)} checks passed")
sys.exit(0 if all(results) else 1)
