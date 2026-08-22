"""
TaskBoard - a deliberately small system under test.

Pure Python standard library (http.server + sqlite3) so the app has zero
install cost and behaves identically on a laptop and in CI. It exposes both a
browser UI and a JSON REST API backed by SQLite, which lets the test suites
demonstrate UI, API and database-layer verification against one system.

Run:  python app/server.py --port 8000 --db db/app.db
"""

import argparse
import json
import os
import secrets
import sqlite3
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(HERE, "static")
SCHEMA_PATH = os.path.join(os.path.dirname(HERE), "db", "schema.sql")

_tokens: dict[str, str] = {}
_lock = threading.Lock()


def init_db(db_path: str, reset: bool = False) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    if reset and os.path.exists(db_path):
        os.remove(db_path)
    with sqlite3.connect(db_path) as conn:
        with open(SCHEMA_PATH, encoding="utf-8") as fh:
            conn.executescript(fh.read())
        conn.commit()


def connect(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


class Handler(BaseHTTPRequestHandler):
    db_path = "db/app.db"
    protocol_version = "HTTP/1.1"

    # ---------- plumbing -------------------------------------------------

    def log_message(self, fmt, *args):  # keep CI output readable
        pass

    def _send(self, status: int, payload=None, content_type="application/json"):
        body = b""
        if payload is not None:
            body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return {}

    def _user_id(self):
        """Resolve the bearer token to a user id, or None."""
        auth = self.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return None
        with _lock:
            return _tokens.get(auth[7:])

    def _serve_static(self, path: str):
        name = "index.html" if path in ("/", "") else path.lstrip("/")
        full = os.path.normpath(os.path.join(STATIC_DIR, name))
        if not full.startswith(STATIC_DIR) or not os.path.isfile(full):
            return self._send(404, {"error": "not found"})
        ctype = "text/html" if full.endswith(".html") else "text/plain"
        with open(full, "rb") as fh:
            self._send(200, fh.read(), content_type=f"{ctype}; charset=utf-8")

    # ---------- routes ---------------------------------------------------

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self._send(200, {"status": "ok"})
        if path == "/api/todos":
            uid = self._user_id()
            if uid is None:
                return self._send(401, {"error": "unauthorized"})
            conn = connect(self.db_path)
            rows = conn.execute(
                "SELECT id, title, done FROM todos WHERE user_id = ? ORDER BY id", (uid,)
            ).fetchall()
            conn.close()
            return self._send(200, [dict(r) for r in rows])
        return self._serve_static(path)

    def do_POST(self):
        path = urlparse(self.path).path
        body = self._body()

        if path == "/api/login":
            username = (body.get("username") or "").strip()
            password = body.get("password") or ""
            conn = connect(self.db_path)
            row = conn.execute(
                "SELECT id FROM users WHERE username = ? AND password = ?",
                (username, password),
            ).fetchone()
            conn.close()
            if row is None:
                return self._send(401, {"error": "invalid credentials"})
            token = secrets.token_hex(16)
            with _lock:
                _tokens[token] = row["id"]
            return self._send(200, {"token": token, "username": username})

        if path == "/api/todos":
            uid = self._user_id()
            if uid is None:
                return self._send(401, {"error": "unauthorized"})
            title = (body.get("title") or "").strip()
            if not title:
                return self._send(400, {"error": "title is required"})
            if len(title) > 120:
                return self._send(400, {"error": "title must be 120 characters or fewer"})
            conn = connect(self.db_path)
            cur = conn.execute(
                "INSERT INTO todos (user_id, title, done) VALUES (?, ?, 0)", (uid, title)
            )
            conn.commit()
            row = conn.execute(
                "SELECT id, title, done FROM todos WHERE id = ?", (cur.lastrowid,)
            ).fetchone()
            conn.close()
            return self._send(201, dict(row))

        return self._send(404, {"error": "not found"})

    def do_PATCH(self):
        path = urlparse(self.path).path
        uid = self._user_id()
        if uid is None:
            return self._send(401, {"error": "unauthorized"})
        if not path.startswith("/api/todos/"):
            return self._send(404, {"error": "not found"})
        todo_id = path.rsplit("/", 1)[-1]
        body = self._body()
        conn = connect(self.db_path)
        cur = conn.execute(
            "UPDATE todos SET done = ? WHERE id = ? AND user_id = ?",
            (1 if body.get("done") else 0, todo_id, uid),
        )
        conn.commit()
        if cur.rowcount == 0:
            conn.close()
            return self._send(404, {"error": "not found"})
        row = conn.execute(
            "SELECT id, title, done FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        conn.close()
        return self._send(200, dict(row))

    def do_DELETE(self):
        path = urlparse(self.path).path
        uid = self._user_id()
        if uid is None:
            return self._send(401, {"error": "unauthorized"})
        if not path.startswith("/api/todos/"):
            return self._send(404, {"error": "not found"})
        todo_id = path.rsplit("/", 1)[-1]
        conn = connect(self.db_path)
        cur = conn.execute(
            "DELETE FROM todos WHERE id = ? AND user_id = ?", (todo_id, uid)
        )
        conn.commit()
        conn.close()
        if cur.rowcount == 0:
            return self._send(404, {"error": "not found"})
        return self._send(204)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--db", default="db/app.db")
    parser.add_argument("--reset", action="store_true", help="recreate the database")
    args = parser.parse_args()

    init_db(args.db, reset=args.reset)
    Handler.db_path = args.db
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"TaskBoard listening on http://127.0.0.1:{args.port} (db={args.db})", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
