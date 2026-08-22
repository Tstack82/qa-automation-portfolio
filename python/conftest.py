"""
Shared fixtures for the pytest-playwright suite.

Design notes worth reading if you're reviewing this repo:

* The app under test is started once per session on an ephemeral port, against
  a throwaway SQLite file. Tests never depend on a machine-local server being
  up, and never share state with a developer's manual poking.
* Each test gets a freshly seeded database (`clean_db`), so tests are order
  independent and safe to run with `-n auto`.
* Auth is obtained through the API, not through the login form. Only the tests
  that are *about* login go through the UI. This is the single biggest lever on
  suite speed and flake rate.
"""

from __future__ import annotations

import os
import socket
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SERVER = REPO_ROOT / "app" / "server.py"
SCHEMA = REPO_ROOT / "db" / "schema.sql"

USERNAME = "terry"
PASSWORD = "Passw0rd!"


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_for(url: str, timeout: float = 20.0) -> None:
    deadline = time.monotonic() + timeout
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1) as res:
                if res.status == 200:
                    return
        except (urllib.error.URLError, OSError) as exc:  # not up yet
            last_error = exc
        time.sleep(0.1)
    raise RuntimeError(f"App never became healthy at {url}: {last_error}")


@pytest.fixture(scope="session")
def db_path(tmp_path_factory) -> Path:
    return tmp_path_factory.mktemp("taskboard") / "app.db"


@pytest.fixture(scope="session")
def base_url(db_path: Path):
    """Start the system under test; yield its base URL; always tear it down."""
    port = _free_port()
    proc = subprocess.Popen(
        [sys.executable, str(SERVER), "--port", str(port), "--db", str(db_path), "--reset"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env={**os.environ, "PYTHONUNBUFFERED": "1"},
    )
    url = f"http://127.0.0.1:{port}"
    try:
        _wait_for(f"{url}/api/health")
        yield url
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


@pytest.fixture(autouse=True)
def clean_db(db_path: Path):
    """Reset to the seeded baseline before every test."""
    conn = sqlite3.connect(db_path)
    conn.executescript("DELETE FROM todos; DELETE FROM users;")
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    conn.commit()
    conn.close()
    yield


@pytest.fixture
def db(db_path: Path):
    """Read-only handle for asserting on persisted state."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    yield conn
    conn.close()


@pytest.fixture
def api(playwright, base_url: str):
    """An unauthenticated APIRequestContext."""
    context = playwright.request.new_context(base_url=base_url)
    yield context
    context.dispose()


@pytest.fixture
def token(api) -> str:
    res = api.post("/api/login", data={"username": USERNAME, "password": PASSWORD})
    assert res.ok, f"seed login failed: {res.status} {res.text()}"
    return res.json()["token"]


@pytest.fixture
def auth_api(playwright, base_url: str, token: str):
    """An APIRequestContext already carrying a valid bearer token."""
    context = playwright.request.new_context(
        base_url=base_url, extra_http_headers={"Authorization": f"Bearer {token}"}
    )
    yield context
    context.dispose()


@pytest.fixture
def signed_in_page(page, base_url: str, token: str):
    """
    A browser page already past the login screen.

    The token is injected before any app script runs, so no test pays the cost
    of driving the login form unless login is what it is testing.
    """
    page.add_init_script(f"window.__seedToken = {token!r};")
    page.goto(base_url)
    page.evaluate(
        """async () => {
            token = window.__seedToken;
            document.querySelector('[data-testid="current-user"]').textContent = 'terry';
            document.getElementById('login-view').hidden = true;
            document.getElementById('board-view').hidden = false;
            await render();
        }"""
    )
    return page
