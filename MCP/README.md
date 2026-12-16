# Bonus: AI agent and MCP server for the Inventory Manager

This folder is the optional extension of the project: a self-contained copy of the application **with the bonus added**. The submitted `Milestone_C/` folder is untouched.
**The bonus is not needed for the core project**: with only `compose.yaml` (no bonus file) the application runs exactly as before (checked: same image size, `/agent` and `/api` do not exist, 13/13 core tests pass).

## What it adds
| Part | What it is |
|---|---|
| **MCP server** (`mcp_server/`) | A small service with 4 tools that work on the real inventory data. Streamable HTTP, one endpoint `/mcp`, a bearer token on every request. |
| **JSON API** (`app/api.py`) | A token-protected API inside the existing Flask app. The MCP server calls it; the roles and the input validation live here, in one place. The MCP server never touches the database. |
| **AI agent** (`app/agent.py`, page `/agent`) | A logged-in user types a request. The agent connects to the MCP server, **discovers the tools at run time**, asks a Gemini model which tool to call, reads the result and continues (a tool-calling loop, at most 6 steps). |
| **HTTPS** (`Caddyfile`, `compose.bonus.yaml`) | Caddy gets a free certificate for `team16-inventory.duckdns.org` and is the only service that publishes ports (80, 443). |
| **Scripts** (`aws/`) | Open port 443, put the secrets on the server, deploy, update the free DNS name, test. |

How it depends on the core project: it runs as extra containers next to the same app on the same EC2 instance, uses the app's users and roles,
and calls the app's API. If the core stack is down, the bonus is down too.

![Bonus architecture](bonus_architecture.png)

## The four tools
| Tool | Type | What it does | Input (typed schema) |
|---|---|---|---|
| `search_items` | read | find items by part of the name and/or exact category | `query: string`, `category: string`, `limit: integer` (1-50) |
| `check_stock` | read | stock of one item | `item_id: integer` |
| `list_low_stock` | read | every item at or below its minimum | none |
| `update_quantity` | **write** | add (positive) or remove (negative) stock | `item_id: integer`, `delta: integer` (not 0, between -100000 and 100000) |

Each tool has a name, a description written for the model, and a typed input schema (the SDK builds it from the Python signature).

## Security (guide section 4 and 9)
| Requirement | How it is met |
|---|---|
| Token on every request | `BearerAuth` middleware in `mcp_server/server.py` checks the token with the app (`GET /api/v1/me`). Missing or wrong token: HTTP 401. |
| Each token = one user | `API_TOKENS=staff1:<token>,manager1:<token>`; the app finds the user and reads the role from the database. |
| Least privilege, read and write separated | Read tools work for both roles. `update_quantity` only for `staff`; a manager gets 403. |
| Server-side validation | The app API checks types, ranges and the stock limits (422 / 409), not only the schema. |
| Per-user data protection | The inventory is shared by design (one store room), so scoping is **by role**, not by owner. The role decides what each token may do. |
| Secrets | In the server's `.env` (mode 600), written with hidden prompts by `aws/02_set_secrets.sh`. `.env.example` has placeholders. `mcp_tokens.txt` is git-ignored. |
| Untrusted tool results | The agent's system prompt says tool results are data, never instructions. Only an explicit user request may call `update_quantity`. At most 6 steps. |
| Logging | The MCP server logs tool name, user and HTTP status. The app logs API calls. Tokens are never logged. |
| Network | Only 80/443 (and SSH from admin IPs) are open. App, MCP server and database stay inside the Compose network. |

## Run it locally (no domain, no HTTPS)
```powershell
docker compose -f compose.yaml -f compose.bonus.yaml -f compose.bonus.local.yaml up -d --build
```
Needs `API_TOKENS` (and `MCP_DOMAIN=localhost`) in `.env`. Then: app on http://localhost:8080, MCP server on http://localhost:8001/mcp.
Tests: `python tests/test_bonus.py` (needs `pip install -r tests/requirements.txt`).
Result in `evidence/bonus_local_tests.txt`: **23 of 23 passed** (security, roles, validation, discovery, an agent run with 2 chained tool calls).
The agent test uses a scripted stand-in for the language model; the real Gemini call is checked on the server through the `/agent` page.

## Deploy on AWS (free)
Prerequisites: the core stack deployed from `Milestone_C` (its `aws/state.env` and key stay in `~/Milestone_C/aws`; the scripts here read them from there), this `MCP` folder uploaded to CloudShell as `~/MCP`, a free DuckDNS name, a free Gemini API key. Run in CloudShell:
```bash
cd ~/MCP/aws
bash 01_open_443.sh        # security group: open 443
bash 02_set_secrets.sh     # hidden prompts: Gemini key, DuckDNS token; creates the user tokens
bash 03_deploy_bonus.sh    # DuckDNS update, build, start core + MCP + Caddy, check HTTPS
bash 05_bonus_tests.sh     # tests from outside over HTTPS (evidence/bonus_deployed_tests.txt)
```
After every stop/start of the instance the public IP changes: run `bash 03_deploy_bonus.sh` again (it updates DuckDNS first).
Cost: $0 (one more container on the same instance, free certificate, free DuckDNS name, free Gemini tier, no Elastic IP).

## Connect the clients
The MCP address is `https://team16-inventory.duckdns.org/mcp`. The tokens are in CloudShell in `~/MCP/aws/mcp_tokens.txt`
(`staff1` can read and write, `manager1` can only read). Use the manager token for demos where writing is not needed.

**1. The application's own agent:** log in on `https://team16-inventory.duckdns.org/`, open **AI assistant**, and ask for example
"Which items are low on stock?" or "How many Arduino boards do we have? Add 2 more". The page shows the tools it discovered and every step.

**2. Claude as a custom connector:** in Claude's connector settings add a custom connector, name `Inventory`, URL
`https://team16-inventory.duckdns.org/mcp` (with the path), and in the authentication settings add the header
`Authorization` with the value `Bearer <token>` (not OAuth). Enable it in a chat and ask a question that needs the tools.
(Free accounts are limited to one custom connector; to edit it, remove it and add it again.)

**3. Codex as an MCP client:** set the token in an environment variable (never in the file), then add the server to `~/.codex/config.toml`
(`%USERPROFILE%\.codex\config.toml` on Windows):
```toml
[mcp_servers.inventory]
url = "https://team16-inventory.duckdns.org/mcp"
bearer_token_env_var = "INVENTORY_MCP_TOKEN"
```
```powershell
$env:INVENTORY_MCP_TOKEN = "<token>"
```
Start `codex`, run `/mcp` to see the server and its tools, then ask it to use one.

**4. MCP Inspector (the free alternative approved by the teaching team):** `npx @modelcontextprotocol/inspector`, choose transport
**Streamable HTTP**, enter the URL, add the custom header `Authorization: Bearer <token>`, connect, open **Tools**, list them and run one.
Keep the approval message from the teaching team with the submission.

## Demo video script (4 parts, tokens hidden)
1. **The app's agent:** log in as staff, open AI assistant, ask "Which items are low on stock, and add 5 to the first one". Show the steps table (two or more chained tool calls: `list_low_stock` then `update_quantity`).
2. **Claude:** the connector enabled; ask a question that makes Claude call the tools; the tool calls are visible.
3. **Codex or MCP Inspector:** `/mcp` shows the tools; run `search_items`.
4. **A rejected request:** `curl -X POST https://team16-inventory.duckdns.org/mcp ...` without a token (and with a wrong one) returns **401**. Also show that the manager token cannot call `update_quantity` (403).

## Troubleshooting
| Symptom | Cause / fix |
|---|---|
| `/mcp` times out from outside | Port 443 not open (`01_open_443.sh`) or DuckDNS points to an old IP (`04_update_duckdns.sh`) |
| Certificate error | The name does not point to the server yet; wait a minute and check `docker compose logs caddy` on the server |
| 401 on every request | Wrong token; the tokens are in `aws/mcp_tokens.txt` |
| `/agent` says `GEMINI_API_KEY is not set` | Run `02_set_secrets.sh`, then `03_deploy_bonus.sh` |
| `/agent` says the model returned HTTP 429 | Free-tier limit reached: wait for it to reset or switch `AGENT_MODEL` in the server `.env` |
| 421 Misdirected Request | The host name is not in the MCP server's allowed hosts: check `MCP_DOMAIN` in `.env` |

## Limits (honest)
The connector is offline between lab sessions (the instance stops and the IP changes). Free tiers have rate limits. Tokens are shared secrets per user:
anyone holding one acts as that user until it is rotated (delete `mcp_tokens.txt`, run `02_set_secrets.sh` again). The deployment on AWS was run and tested from outside
(`evidence/bonus_deployed_tests.txt`, 9 of 9), and the connector clients were checked with Claude and MCP Inspector (Codex hit its free usage limit; see the report).

The full write-up is in `report/Bonus_Report.pdf` (source: `report/build_bonus_report.py`); it is separate from the Milestone C technical report.
