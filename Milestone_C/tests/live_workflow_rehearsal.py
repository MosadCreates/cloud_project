"""Timed rehearsal of the live staff/manager workflow (standard library only).

Usage:  python tests/live_workflow_rehearsal.py [base_url] [runs]
Passwords are taken from the STAFF_PASSWORD / MANAGER_PASSWORD environment variables
if they are set, otherwise from .env (never printed).
Example for EC2 (PowerShell):
  $env:STAFF_PASSWORD="..."; $env:MANAGER_PASSWORD="..."
  python tests\\live_workflow_rehearsal.py http://<EC2 IP> 2
Mirrors the five demonstration steps and prints PASS/FAIL plus elapsed seconds.
"""
import http.cookiejar
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080").rstrip("/")
RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 2
ROOT = Path(__file__).resolve().parent.parent
env_file = ROOT / ".env"
env = dict(l.split("=", 1) for l in env_file.read_text().split() if "=" in l) if env_file.exists() else {}


def secret(name):
    return os.environ.get(name) or env[name]


PHOTO = ROOT / "docs" / "demo_photo_synthetic.png"


class Client:
    def __init__(self):
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def req(self, path, data=None, files=None):
        headers, body = {}, None
        if files:
            b = uuid.uuid4().hex
            parts = []
            for k, v in (data or {}).items():
                parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
            for k, (fn, content, ctype) in files.items():
                parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{fn}"\r\n'
                             f'Content-Type: {ctype}\r\n\r\n'.encode() + content + b"\r\n")
            body = b"".join(parts) + f"--{b}--\r\n".encode()
            headers["Content-Type"] = f"multipart/form-data; boundary={b}"
        elif data is not None:
            body = urllib.parse.urlencode(data).encode()
        try:
            r = self.op.open(urllib.request.Request(BASE + path, data=body, headers=headers))
            return r.status, r.read().decode("utf-8", "replace"), r.geturl()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace"), path

    def csrf(self, path):
        _, html, _ = self.req(path)
        return re.search(r'name="csrf" value="([^"]+)"', html).group(1)

    def login(self, user, pw):
        return self.req("/login", {"csrf": self.csrf("/login"), "username": user, "password": pw})


def step(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    return ok


def one_run(n):
    print(f"\n--- run {n} ---")
    results = []
    t0 = time.perf_counter()
    staff = Client()
    # Step 1: open the login page and log in as staff1
    s, body, url = staff.login("staff1", secret("STAFF_PASSWORD"))
    results.append(step("1 staff1 login", s == 200 and "Stock" in body, url))
    # Step 2: add an item with the demo photo
    name = f"Demo item {uuid.uuid4().hex[:6]}"
    s, body, url = staff.req("/items/new", {
        "csrf": staff.csrf("/items/new"), "name": name, "category": "Demo",
        "quantity": "6", "min_quantity": "5", "location": "Demo shelf"},
        files={"photo": (PHOTO.name, PHOTO.read_bytes(), "image/png")})
    m = re.search(r"/items/(\d+)", url)
    item_url = url
    results.append(step("2 add item with photo", bool(m) and name in body, item_url))
    # Step 3: open the item and its photo link
    s, item_html, _ = staff.req(f"/items/{m.group(1)}") if m else (0, "", "")
    photo = re.search(r'src="([^"]+)"', item_html)
    s2, img, _ = staff.req(photo.group(1)) if photo else (0, "", "")
    results.append(step("3 photo link opens", bool(photo) and s2 == 200,
                        (photo.group(1)[:80] if photo else "no photo link")))
    # Step 4: change quantity (Apply) and download the low-stock CSV
    s, body, _ = staff.req(f"/items/{m.group(1)}/quantity",
                           {"csrf": staff.csrf(f"/items/{m.group(1)}"), "delta": "2"}) if m else (0, "", "")
    results.append(step("4 quantity updated 6 -> 8", "Quantity:</b> 8" in body))
    s, csv_text, _ = staff.req("/report/low-stock.csv")
    results.append(step("4 low-stock CSV downloads", s == 200 and csv_text.startswith("id,name")))
    # Step 5: log out, log in as manager1; no Add item link, report still works
    staff.req("/logout", {})
    mgr = Client()
    s, body, url = mgr.login("manager1", secret("MANAGER_PASSWORD"))
    no_add = "Add item" not in body
    results.append(step("5 manager1 has no Add item link", s == 200 and no_add, url))
    s, body, _ = mgr.req("/report/low-stock.csv")
    results.append(step("5 manager1 downloads the report", s == 200 and body.startswith("id,name")))
    elapsed = time.perf_counter() - t0
    print(f"run {n}: {sum(results)}/{len(results)} steps passed in {elapsed:.1f} s (limit 150 s)")
    return all(results) and elapsed <= 150


runs_ok = [one_run(i) for i in range(1, RUNS + 1)]
print(f"\n{sum(runs_ok)}/{len(runs_ok)} timed runs passed within 150 s")
sys.exit(0 if all(runs_ok) else 1)
