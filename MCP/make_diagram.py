"""Draws the bonus architecture diagram -> bonus_architecture.png (run: python make_diagram.py)."""
import math
import os
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors

W, H = 800, 500
d = Drawing(W, H)
BLK, BLUE = colors.black, colors.HexColor("#2a5ca8")
GREY, LBLUE, GREEN = colors.HexColor("#f2f2f2"), colors.HexColor("#e6eef8"), colors.HexColor("#e1f0e1")
ORG, PURP, YEL = colors.HexColor("#fdf0e0"), colors.HexColor("#efe8f6"), colors.HexColor("#fff6cc")
ARROW = colors.HexColor("#222222")


def box(x, y, w, h, fill, stroke=BLK, dash=None, sw=0.9):
    r = Rect(x, y, w, h, fillColor=fill, strokeColor=stroke, strokeWidth=sw)
    if dash:
        r.strokeDashArray = dash
    d.add(r)


def txt(x, y, s, size=7, bold=False, anchor="start", color=BLK, italic=False):
    font = "Helvetica-Bold" if bold else "Helvetica-Oblique" if italic else "Helvetica"
    d.add(String(x, y, s, fontName=font, fontSize=size, textAnchor=anchor, fillColor=color))


def lines(x, y, rows, size=6.8, bold_first=True, gap=9):
    for i, s in enumerate(rows):
        txt(x, y - i * gap, s, size, bold=(bold_first and i == 0), anchor="middle")


def seg(pts, dash=None, col=ARROW, head=True):
    for a, b in zip(pts[:-1], pts[1:]):
        l = Line(a[0], a[1], b[0], b[1], strokeColor=col, strokeWidth=1.2)
        if dash:
            l.strokeDashArray = dash
        d.add(l)
    if head:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        a = math.atan2(y2 - y1, x2 - x1)
        d.add(Polygon([x2, y2, x2 - 5.5 * math.cos(a - 0.4), y2 - 5.5 * math.sin(a - 0.4),
                       x2 - 5.5 * math.cos(a + 0.4), y2 - 5.5 * math.sin(a + 0.4)], fillColor=col, strokeColor=col, strokeWidth=0.3))


def num(x, y, n):
    d.add(Circle(x, y, 6.4, fillColor=colors.HexColor("#c0392b"), strokeColor=colors.HexColor("#c0392b")))
    txt(x, y - 2.7, str(n), 7.5, bold=True, anchor="middle", color=colors.white)


box(3, 3, W - 6, H - 6, colors.white, colors.HexColor("#777777"), dash=[3, 2])
txt(12, H - 16, "Bonus architecture: AI agent + MCP server added to the existing EC2 stack", 9, bold=True)
txt(12, H - 28, "Green boxes are new. Orange and white boxes are the core project (unchanged without the bonus).", 7, italic=True)

# ---- clients (left) joined by one entry line ----
txt(12, 436, "Clients", 7.5, bold=True)
clients = [(404, ["Claude", "custom connector", "(Anthropic cloud)"]), (344, ["Codex", "your laptop", "config.toml, env token"]),
           (284, ["MCP Inspector", "approved free client", "custom header"]), (206, ["Web browser", "staff / manager", "login + roles"])]
for y, rows in clients:
    box(12, y, 112, 44, GREY)
    lines(68, y + 31, rows, 6.6, bold_first=False)
    seg([(124, y + 22), (150, y + 22)], head=False)
seg([(150, 226), (150, 426)], head=False)
num(150, 440, 1)
txt(150, 454, "HTTPS 443", 6.2, anchor="middle")
txt(150, 464, "MCP: bearer token", 6.2, anchor="middle")

# ---- AWS / VPC / EC2 / Compose ----
box(172, 12, 500, 444, colors.white, BLUE, sw=1.3)
txt(180, 442, "AWS us-east-1   VPC 10.0.0.0/16   public subnet   EC2 t3.micro   security group: 80, 443, 22 (admin IPs), no 5432", 6.8, bold=True, color=BLUE)
box(180, 24, 484, 408, LBLUE, BLUE)
box(188, 32, 468, 394, colors.white, BLK, sw=1.1)
txt(196, 412, "Docker Compose: compose.yaml + compose.bonus.yaml", 7.2, bold=True)

box(196, 340, 100, 56, GREEN); lines(246, 384, ["Caddy", "ports 80 / 443", "free HTTPS cert", "/mcp or /"])
box(352, 340, 168, 56, GREEN); lines(436, 384, ["MCP server (port 8001)", "Streamable HTTP /mcp", "token checked on EVERY request", "4 tools"])
box(542, 340, 106, 56, GREEN); lines(595, 384, ["Secrets (server .env)", "API_TOKENS", "GEMINI_API_KEY", "never in Git"], 6.4)

box(352, 190, 168, 118, colors.white, BLK)
txt(514, 195, "Flask app (core)", 6.6, bold=True, anchor="end")
box(360, 206, 74, 84, GREEN); lines(397, 278, ["AI agent", "/agent page", "finds tools,", "loops,", "asks Gemini"], 6.2)
box(438, 206, 74, 84, GREEN); lines(475, 278, ["JSON API", "/api/v1", "token = 1 user", "role check", "validation"], 6.2)
box(550, 226, 98, 72, ORG); lines(599, 286, ["PostgreSQL", "port 5432", "not published", "data on EBS"], 6.4)

box(196, 70, 300, 54, YEL); lines(346, 112, ["Where authentication happens", "MCP server: asks the app GET /api/v1/me, else HTTP 401",
                                              "App API: finds the user, checks the role (403), validates input (422)"], 6.2)
txt(562, 66, "Only Caddy publishes ports.", 6.3, italic=True, anchor="middle")
txt(562, 57, "App, MCP server and database are", 6.3, italic=True, anchor="middle")
txt(562, 48, "reachable inside the Compose network only.", 6.3, italic=True, anchor="middle")

# ---- flows ----
seg([(150, 368), (196, 368)])                      # entry line -> Caddy (drawn after the boxes so it stays visible)
seg([(296, 368), (352, 368)]); num(324, 379, 2)
seg([(247, 340), (247, 252), (352, 252)]); txt(300, 258, "web UI (/)", 6.2, anchor="middle", italic=True)
seg([(476, 340), (476, 290)]); num(490, 322, 3)
txt(540, 314, "same token", 6.3, italic=True, anchor="middle")
seg([(512, 262), (550, 262)]); num(531, 274, 4)
seg([(397, 290), (397, 340)], dash=[3, 2]); num(384, 322, 5)
txt(322, 330, "agent -> MCP", 6.0, anchor="middle")
txt(322, 322, "(internal token)", 6.0, anchor="middle")

# ---- outside right ----
box(690, 132, 100, 56, PURP); lines(740, 174, ["Gemini API", "Google, free tier", "HTTPS, key from .env"], 6.5)
seg([(397, 206), (397, 160), (690, 160)], dash=[3, 2]); num(540, 160, 6)
box(690, 250, 100, 60, ORG); lines(740, 296, ["DuckDNS", "team16-inventory", ".duckdns.org", "free name -> EC2 IP"], 6.4)
seg([(690, 280), (675, 280)], dash=[2, 2], col=colors.HexColor("#888888"))     # points at the AWS/EC2 frame: the name resolves to the server

txt(12, 170, "Flows", 7.2, bold=True)
for i, s in enumerate(["1  client -> Caddy (HTTPS)", "2  Caddy -> MCP server (/mcp)", "3  MCP tool -> app API (same token)", "4  app -> PostgreSQL",
                       "5  agent -> MCP server (discovers tools)", "6  agent -> Gemini API"]):
    txt(12, 158 - i * 10, s, 6.6)

out = os.path.dirname(os.path.abspath(__file__))
pdf = os.path.join(out, "bonus_architecture.pdf")
renderPDF.drawToFile(d, pdf)
import fitz
fitz.open(pdf)[0].get_pixmap(dpi=200).save(os.path.join(out, "bonus_architecture.png"))
os.remove(pdf)
print("ok")
