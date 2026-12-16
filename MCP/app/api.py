"""Token-protected JSON API used by the optional MCP server (bonus).

Loaded only when BONUS_ENABLED=1, so the core application is unchanged without it.
Every request needs "Authorization: Bearer <token>". A token belongs to ONE user and
the user's role (staff or manager) decides what it may do. The rules and the input
validation live here, in one place, so the MCP server never touches the database.

Tokens come from the API_TOKENS environment variable ("staff1:tokenA,manager1:tokenB")
or are short-lived internal tokens that the in-app agent makes for the logged-in user.
"""
import hashlib
import hmac
import os
from functools import wraps

from flask import Blueprint, g, jsonify, request

bp = Blueprint("api", __name__, url_prefix="/api/v1")
_db = None
_log = None
MAX_QTY = 100000


def internal_token(username):
    """Token the in-app agent uses on behalf of the logged-in user (not stored anywhere)."""
    key = os.environ["SECRET_KEY"].encode()
    return f"agent.{username}." + hmac.new(key, f"agent:{username}".encode(), hashlib.sha256).hexdigest()


def _same(a, b):
    return hmac.compare_digest(a.encode(), b.encode())


def user_for_token(token):
    """Return the username that owns this token, or None."""
    for pair in os.environ.get("API_TOKENS", "").split(","):
        user, _, tok = pair.strip().partition(":")
        if user and tok and _same(tok, token):
            return user
    if token.startswith("agent."):
        parts = token.split(".", 2)
        if len(parts) == 3 and _same(internal_token(parts[1]), token):
            return parts[1]
    return None


def _err(status, message, **extra):
    return jsonify({"error": message, **extra}), status


def api_auth(*roles):
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            header = request.headers.get("Authorization", "")
            if not header.lower().startswith("bearer "):
                _log.warning("api %s %s: missing token", request.method, request.path)
                return _err(401, "missing bearer token")
            user = user_for_token(header[7:].strip())
            row = _db().execute("SELECT username, role FROM users WHERE username = %s", (user,)).fetchone() if user else None
            if not row:
                _log.warning("api %s %s: invalid token", request.method, request.path)
                return _err(401, "invalid token")
            if roles and row["role"] not in roles:
                _log.warning("api %s %s: role %s not allowed (user=%s)", request.method, request.path, row["role"], row["username"])
                return _err(403, f"the {row['role']} role is not allowed to do this")
            g.api_user = row
            return fn(*a, **kw)
        return wrapper
    return deco


def _item(r):
    return {"id": r["id"], "name": r["name"], "category": r["category"], "quantity": r["quantity"],
            "min_quantity": r["min_quantity"], "location": r["location"],
            "low_stock": r["quantity"] <= r["min_quantity"], "updated_at": r["updated_at"].isoformat()}


@bp.get("/me")
@api_auth()
def me():
    return jsonify({"user": g.api_user["username"], "role": g.api_user["role"]})


@bp.get("/items")
@api_auth()
def items():
    q = request.args.get("q", "").strip()[:80]
    cat = request.args.get("category", "").strip()[:40]
    try:
        limit = max(1, min(int(request.args.get("limit", "10")), 50))
    except ValueError:
        return _err(422, "limit must be a whole number")
    sql, params = "SELECT * FROM items WHERE TRUE", []
    if q:
        sql += " AND name ILIKE %s"
        params.append(f"%{q}%")
    if cat:
        sql += " AND category = %s"
        params.append(cat)
    rows = _db().execute(sql + " ORDER BY name LIMIT %s", params + [limit]).fetchall()
    return jsonify({"count": len(rows), "items": [_item(r) for r in rows]})


@bp.get("/items/low-stock")
@api_auth()
def low_stock():
    rows = _db().execute("SELECT * FROM items WHERE quantity <= min_quantity ORDER BY name").fetchall()
    return jsonify({"count": len(rows), "items": [_item(r) for r in rows]})


@bp.get("/items/<int:item_id>")
@api_auth()
def item(item_id):
    r = _db().execute("SELECT * FROM items WHERE id = %s", (item_id,)).fetchone()
    return jsonify(_item(r)) if r else _err(404, f"no item with id {item_id}")


@bp.post("/items/<int:item_id>/quantity")
@api_auth("staff")
def change_quantity(item_id):
    delta = (request.get_json(silent=True) or {}).get("delta")
    if isinstance(delta, bool) or not isinstance(delta, int):
        return _err(422, "delta must be a whole number")
    if delta == 0 or abs(delta) > MAX_QTY:
        return _err(422, f"delta must not be 0 and must be between -{MAX_QTY} and {MAX_QTY}")
    db = _db()
    row = db.execute(
        "UPDATE items SET quantity = quantity + %s, updated_at = now() "
        "WHERE id = %s AND quantity + %s BETWEEN 0 AND %s RETURNING id, name, quantity",
        (delta, item_id, delta, MAX_QTY)).fetchone()
    if not row:
        cur = db.execute("SELECT quantity FROM items WHERE id = %s", (item_id,)).fetchone()
        db.rollback()
        if not cur:
            return _err(404, f"no item with id {item_id}")
        if cur["quantity"] + delta < 0:
            return _err(409, "cannot remove more than the current stock", quantity=cur["quantity"])
        return _err(409, f"the quantity would exceed {MAX_QTY}", quantity=cur["quantity"])
    db.commit()
    _log.info("api quantity changed id=%s delta=%s by=%s", item_id, delta, g.api_user["username"])
    return jsonify({"id": row["id"], "name": row["name"], "quantity": row["quantity"], "delta": delta})


def register(app, db, log):
    global _db, _log
    _db, _log = db, log
    app.register_blueprint(bp)
