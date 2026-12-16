"""Builds the bonus report (Bonus_Report.docx) from the files of the MCP folder.
Run:  python report/build_bonus_report.py      (from the MCP folder; then export to PDF in Word)
Separate from the core technical report (Milestone_C/report), which is not changed."""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "Bonus_Report.docx"
SHOTS = ROOT / "evidence" / "screenshots"
REPO = "https://github.com/MosadCreates/cloud_project/tree/main/MCP"
URL = "https://team16-inventory.duckdns.org"

doc = Document()
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Inches(0.9)
sec.top_margin = sec.bottom_margin = Inches(0.8)
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
for name, size in (("Heading 1", 15), ("Heading 2", 12)):
    h = doc.styles[name]
    h.font.name = "Calibri"
    h.font.size = Pt(size)
    h.font.bold = True
    h.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def para(text, bold=False, italic=False, size=None, align=None, after=4):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    if align:
        p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    return p


def bullets(items):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(it)
        p.paragraph_format.space_after = Pt(1)


def table(header, rows, widths=None, size=9.5):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(size)
        shade(c, "DCE6F1")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(v))
            r.font.size = Pt(size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def picture(path, width, caption):
    doc.add_picture(str(path), width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(caption, italic=True, size=9, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)


# ---------------------------------------------------------------- title
para("Bonus Report", bold=True, size=26, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("AI agent and MCP server for the Inventory Manager", bold=True, size=15,
     align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("Alamein International University - Cloud Computing - Team 16", size=11,
     align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("Optional extension. This document is separate from the Milestone C technical report, which is not changed.",
     italic=True, size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)
table(["Team member", "ID"], [
    ["Mohamed Essam Mohamed", "21100810"],
    ["Youssef Mohammed Elbasosy", "23101518"],
    ["Emadaldin Mohamed Emad Aref", "23101425"],
    ["Mohamed Abdin Hegazy", "23101465"],
    ["Mohamed Mosad", "23101471"],
    ["Youssef Hesham", "23101520"],
], widths=[3.6, 1.6])
table(["Item", "Where"], [
    ["Code, scripts, tests, README", REPO],
    ["Live application / MCP endpoint", f"{URL}/   and   {URL}/mcp   (available while the lab session is running)"],
    ["Evidence (test outputs, screenshots)", "MCP/evidence/ in the repository"],
], widths=[2.2, 4.6])

# ---------------------------------------------------------------- 1
doc.add_heading("1. Summary", 1)
para("The Inventory Manager (Flask + PostgreSQL in Docker Compose on one EC2 instance) was extended so that an AI agent "
     "can read and change the stock. Four tools are published by an MCP server (Model Context Protocol, Streamable HTTP) "
     "behind HTTPS. Two kinds of client use them: the application's own agent page, which calls a Gemini language model, "
     "and external MCP clients (a Claude custom connector and MCP Inspector).")
bullets([
    "4 tools: 3 read (search_items, check_stock, list_low_stock) and 1 write (update_quantity).",
    "HTTPS on port 443 with a free Let's Encrypt certificate for team16-inventory.duckdns.org; the certificate is valid (no -k in the checks).",
    "A bearer token is required on every request: no token or a wrong token gives HTTP 401; the manager role cannot write (HTTP 403).",
    "The agent discovers the tools at run time and chains calls: list_low_stock then update_quantity.",
    "Deployed on the same EC2 instance as the core project; extra cost: $0 (free certificate, free DuckDNS name, free Gemini tier, no Elastic IP).",
    "Checks: 23 of 23 local tests, 9 of 9 tests from outside over HTTPS on AWS, and the core project still passes 13 of 13.",
])

# ---------------------------------------------------------------- 2
doc.add_heading("2. How it relates to the core project", 1)
para("The bonus is additive and is switched off by default. The core stack (compose.yaml) is the same as in Milestone C. "
     "The extension runs as two more containers next to the same application and uses its users, roles and database through "
     "the application's API.")
table(["Question", "Answer"], [
    ["Does the core need the bonus?", "No. With compose.yaml alone the application runs as before: image 258 MiB, /agent and /api/v1 return 404, the bonus libraries are not installed, 13 of 13 core checks pass."],
    ["Does the bonus need the core?", "Yes. If the core stack is down, the bonus is down too: it reads and writes the same inventory."],
    ["How is it switched on?", "compose.bonus.yaml sets BONUS_ENABLED=1 and a build argument that installs the extra libraries; only then are /agent and /api/v1 registered."],
    ["Where is it in the repository?", "A separate folder, MCP/, a self-contained copy of the project with the bonus added. Milestone_C/ is unchanged."],
], widths=[1.9, 4.9])

# ---------------------------------------------------------------- 3
doc.add_heading("3. Architecture", 1)
picture(ROOT / "bonus_architecture.png", 6.4, "Figure 1 - Bonus architecture (numbered flows 1-6).")
table(["Part", "What it does"], [
    ["Caddy (container)", "The only service that publishes ports (80, 443). Gets and renews the certificate automatically. /mcp goes to the MCP server, everything else to the application. Streaming is not buffered."],
    ["MCP server (mcp_server/server.py)", "Python MCP SDK (FastMCP), Streamable HTTP, one endpoint /mcp. Checks the bearer token, then calls the application API with the caller's own token. It never touches the database."],
    ["JSON API (app/api.py)", "Token-protected API inside the existing Flask application: one token = one user; the role comes from the application; validation and stock limits live here."],
    ["AI agent (app/agent.py, page /agent)", "Connects to the MCP server, discovers the tools, asks the Gemini model which tool to call, reads the result and continues (at most 6 steps). Runs with the logged-in user's own rights."],
    ["DuckDNS", "Free dynamic DNS name; the server updates it with its current public IP before the certificate is requested."],
], widths=[2.1, 4.7])

# ---------------------------------------------------------------- 4
doc.add_heading("4. The four tools", 1)
table(["Tool", "Type", "Purpose", "Typed input"], [
    ["search_items", "read", "Find items by part of the name and/or exact category", "query: string, category: string, limit: integer 1-50"],
    ["check_stock", "read", "Stock of one item", "item_id: integer"],
    ["list_low_stock", "read", "Every item at or below its minimum", "none"],
    ["update_quantity", "write", "Add (positive) or remove (negative) stock", "item_id: integer, delta: integer (not 0, between -100000 and 100000)"],
], widths=[1.4, 0.6, 2.5, 2.3])
para("Each tool has a name, a description written for the model and a typed input schema built from the function signature.")

# ---------------------------------------------------------------- 5
doc.add_heading("5. Security", 1)
table(["Requirement", "How it is met"], [
    ["Token on every request", "Middleware in the MCP server verifies the token with the application (GET /api/v1/me). Missing or wrong token: HTTP 401 with WWW-Authenticate: Bearer. /health is the only open path."],
    ["One token per user", "API_TOKENS holds staff1 and manager1; the application finds the user and reads the role from the database."],
    ["Least privilege", "Read tools work for both roles. update_quantity only for staff; a manager gets 403 (the check is in the application, not only in the MCP layer)."],
    ["Server-side validation", "The API checks types and ranges and the stock limits (422 invalid, 409 stock would leave the allowed range, 404 unknown item)."],
    ["Data protection per user", "The store room is shared by design, so access is separated by role instead of by owner."],
    ["Secrets", "Gemini key, DuckDNS token and API tokens are typed with hidden prompts on the server and stored in its .env (mode 600). Not in Git: .env, tokens file and keys are ignored; .env.example has placeholders."],
    ["Untrusted tool results", "The agent's system prompt treats tool output as data. Only a clear user request may call update_quantity. At most 6 steps per request."],
    ["Logging", "Tool name, user and HTTP status are logged; tokens are never logged."],
    ["Network", "Only 80/443 and SSH from admin addresses are open (the database port has no rule). App, MCP server and database stay on the Compose network."],
], widths=[1.8, 5.0])

# ---------------------------------------------------------------- 6
doc.add_heading("6. Deployment on AWS", 1)
para("Run in CloudShell from the MCP folder (aws/ scripts, numbered in running order):", after=2)
table(["Step", "Script", "Result"], [
    ["1", "01_open_443.sh", "Security group opened for port 443 (5432 still has no rule)."],
    ["2", "02_set_secrets.sh", "Secrets and generated user tokens stored on the server, values never shown."],
    ["3", "03_deploy_bonus.sh", "DuckDNS updated, images built, core + MCP + Caddy started, certificate issued; https://team16-inventory.duckdns.org/health returned HTTP 200 without -k."],
    ["4", "05_bonus_tests.sh", "9 of 9 tests from outside over HTTPS (section 7)."],
], widths=[0.5, 1.9, 4.4])
doc.add_heading("Problems found during the deployment and how they were fixed", 2)
table(["Problem", "Cause", "Fix"], [
    ["Scripts failed with 'invalid option name: pipefail'", "The upload zip had Windows line endings", "Zip rebuilt with Linux line endings; checked that no carriage returns remain"],
    ["MCP container 'unhealthy' (python: can't open file server.py, permission denied)", "File mode in the zip left server.py unreadable for the non-root container user", "Dockerfile now copies it owned by that user (COPY --chown); zip keeps normal modes"],
    ["Secrets script said 'both values are required' after pasting", "A paste into a hidden prompt arrived empty", "The prompts now repeat until a value arrives and show only its length"],
    ["Agent page returned HTTP 503 from the language model", "The free model was temporarily overloaded", "Retry up to 3 times, then a fallback model; tested with a simulated overloaded service"],
    ["MCP Inspector: 'Dynamic Client Registration rejected (404)'", "The Authorization header held only the word Bearer (token missing), so the server correctly answered 401 and the client then tried OAuth", "Header re-entered as 'Bearer <token>'; connected"],
], widths=[2.3, 2.3, 2.2], size=9)

# ---------------------------------------------------------------- 7
doc.add_heading("7. Tests and results", 1)
doc.add_heading("7.1 Local tests (before deployment)", 2)
para("tests/test_bonus.py: 23 of 23 passed (token checks, roles, validation, tool discovery, an agent run with two chained tool "
     "calls using a scripted stand-in for the language model). The deployed-test script also passed 9 of 9 through a local HTTPS "
     "proxy. Evidence: evidence/bonus_local_tests.txt and evidence/bonus_local_edge_tests.txt.")
doc.add_heading("7.2 Tests from outside over HTTPS on AWS (2026-12-16)", 2)
table(["Check", "Result"], [
    ["Web application health through HTTPS", "PASS"],
    ["MCP request without a token", "PASS - HTTP 401"],
    ["MCP request with a wrong token", "PASS - HTTP 401"],
    ["Tools listed for the manager token", "PASS - check_stock, list_low_stock, search_items, update_quantity"],
    ["manager: search_items finds an item", "PASS - item id 1"],
    ["manager: update_quantity refused", "PASS - 'the manager role is not allowed to do this (HTTP 403)'"],
    ["staff: add 1", "PASS - 12 to 13"],
    ["staff: remove 1 (restores the quantity)", "PASS - 13 to 12"],
    ["Input validation: a huge removal", "PASS - refused (HTTP 422)"],
], widths=[3.3, 3.5])
para("9 passed, 0 failed. Evidence: evidence/bonus_deployed_tests.txt.")

doc.add_heading("7.3 The application's own agent (real Gemini model)", 2)
para("Request: \"Which items are low on stock? Then add 1 to the first one\". The page lists the tools it discovered "
     "(search_items, check_stock, list_low_stock, update_quantity) and the steps it took:", after=2)
table(["#", "Tool", "Arguments", "Result"], [
    ["1", "list_low_stock", "{}", "2 items: Arduino Uno board (4, minimum 5) and Raspberry Pi 4 (2, minimum 3)"],
    ["2", "update_quantity", "item_id 2, delta 1", "Arduino Uno board: quantity 5"],
], widths=[0.4, 1.5, 1.6, 3.3])
para("Two chained calls: the second call depends on the result of the first. Evidence: evidence/bonus_agent_run.txt.")

doc.add_heading("7.4 External MCP clients", 2)
table(["Client", "Result"], [
    ["Claude custom connector", "Connected with a bearer token. One request ('Which items are low on stock, and add 1 to the Raspberry Pi 4?') made Claude call the tools in a chain; Raspberry Pi 4 went from 2 to 3."],
    ["MCP Inspector (free alternative approved by the teaching team)", "Connected over Streamable HTTP with the Authorization header; Tools (4) listed; search_items with 'arduino' returned the Arduino Uno record from the live database."],
    ["Codex CLI", "Configured in config.toml with the token in an environment variable. Its free usage limit was reached on the day of the test (it asked to retry on 26 December 2026), so it was not used for the demonstration; MCP Inspector was used instead, as approved."],
], widths=[2.1, 4.7])
picture(SHOTS / "bonus_4_claude_connector_chat.png", 5.2, "Figure 2 - Claude using the connector: a read and a write in one request.")
picture(SHOTS / "bonus_2_inspector_tools.png", 5.6, "Figure 3 - MCP Inspector connected to the deployed server: Tools (4).")
picture(SHOTS / "bonus_3_inspector_search_items.png", 4.8, "Figure 4 - search_items result from the live database.")
picture(SHOTS / "bonus_1_inspector_connected.png", 3.6, "Figure 5 - the connection to https://team16-inventory.duckdns.org/mcp.")

# ---------------------------------------------------------------- 8
doc.add_heading("8. Demo video", 1)
para("The demo video has four parts; tokens are hidden in all of them:", after=2)
bullets([
    "The application's own agent: logged in as staff, a request that makes two chained tool calls, with the steps table.",
    "Claude with the custom connector: the tool calls are visible.",
    "MCP Inspector: the four tools are listed and search_items is run.",
    "A rejected request: the endpoint without a token and with a wrong token returns 401; the manager token cannot call update_quantity (403).",
])

# ---------------------------------------------------------------- 9
doc.add_heading("9. Limits", 1)
bullets([
    "The endpoint is available only while the lab session and the instance are running; the public IP changes after a stop and start, so 03_deploy_bonus.sh is run again (it updates DuckDNS first).",
    "Free tiers (Gemini, Let's Encrypt, DuckDNS) have rate limits; the agent retries and falls back to a second model when the first is busy.",
    "A token is a shared secret per user: anyone holding it acts as that user until it is rotated (delete the tokens file and run 02_set_secrets.sh again).",
    "The guide asks for HTTPS on 443; port 80 stays open as well because the core application uses it and the certificate is issued through it.",
    "The demonstration data was changed by the write tests and the demo (quantities of two items).",
])

# ---------------------------------------------------------------- 10
doc.add_heading("10. AI assistance declaration", 1)
para("An AI assistant (Claude, by Anthropic, used through Claude Code) helped to draft the code, the scripts, the tests, the diagram and this report, "
     "in line with the course rules on declaring AI use. A team member created the accounts and keys personally, ran the deployment in "
     "the team's AWS Academy lab and connected the clients; the results shown here are the real outputs of those runs. "
     "The Gemini model is used by the application at run time and is part of the system, not of the authoring process.")

doc.save(OUT)
print("saved", OUT)
