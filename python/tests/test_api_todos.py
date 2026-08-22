"""
API-layer coverage.

These run without a browser, in milliseconds, and cover the cases that are
expensive and flaky to reach through the UI: auth failures, validation
boundaries, and cross-user data isolation.
"""

import pytest

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_health_endpoint_reports_ok(api):
    res = api.get("/api/health")
    assert res.ok
    assert res.json() == {"status": "ok"}


@pytest.mark.smoke
def test_login_returns_a_token(api):
    res = api.post("/api/login", data={"username": "terry", "password": "Passw0rd!"})
    assert res.status == 200
    body = res.json()
    assert body["username"] == "terry"
    assert len(body["token"]) == 32


@pytest.mark.parametrize(
    "username,password",
    [
        ("terry", "wrong"),
        ("nobody", "Passw0rd!"),
        ("", ""),
        ("terry", ""),
    ],
    ids=["bad-password", "unknown-user", "both-empty", "empty-password"],
)
def test_login_rejects_bad_credentials(api, username, password):
    res = api.post("/api/login", data={"username": username, "password": password})
    assert res.status == 401
    assert res.json()["error"] == "invalid credentials"


def test_todos_requires_authentication(api):
    assert api.get("/api/todos").status == 401
    assert api.post("/api/todos", data={"title": "x"}).status == 401


def test_list_returns_only_the_callers_todos(auth_api):
    titles = [t["title"] for t in auth_api.get("/api/todos").json()]
    assert titles == ["Wire up GitHub Actions", "Add API coverage for /todos"]
    assert "Should never be visible to terry" not in titles


def test_create_todo_returns_201_and_the_created_resource(auth_api):
    res = auth_api.post("/api/todos", data={"title": "Learn k6"})
    assert res.status == 201
    body = res.json()
    assert body["title"] == "Learn k6"
    assert body["done"] == 0
    assert isinstance(body["id"], int)


@pytest.mark.parametrize(
    "title,expected",
    [("", "title is required"), ("   ", "title is required")],
    ids=["empty", "whitespace-only"],
)
def test_create_rejects_blank_titles(auth_api, title, expected):
    res = auth_api.post("/api/todos", data={"title": title})
    assert res.status == 400
    assert res.json()["error"] == expected


def test_title_length_boundary(auth_api):
    """120 characters is allowed; 121 is not. Boundaries are where bugs live."""
    assert auth_api.post("/api/todos", data={"title": "a" * 120}).status == 201
    over = auth_api.post("/api/todos", data={"title": "a" * 121})
    assert over.status == 400
    assert "120 characters" in over.json()["error"]


def test_toggle_updates_done_flag(auth_api):
    created = auth_api.post("/api/todos", data={"title": "Toggle me"}).json()
    res = auth_api.patch(f"/api/todos/{created['id']}", data={"done": True})
    assert res.status == 200
    assert res.json()["done"] == 1


def test_delete_removes_the_todo(auth_api):
    created = auth_api.post("/api/todos", data={"title": "Temporary"}).json()
    assert auth_api.delete(f"/api/todos/{created['id']}").status == 204
    remaining = [t["title"] for t in auth_api.get("/api/todos").json()]
    assert "Temporary" not in remaining


def test_cannot_delete_another_users_todo(auth_api):
    """Todo id 3 belongs to dakota. Terry must not be able to touch it."""
    assert auth_api.delete("/api/todos/3").status == 404
    assert auth_api.patch("/api/todos/3", data={"done": True}).status == 404


@pytest.mark.db
def test_created_todo_is_persisted_with_the_right_owner(auth_api, db):
    """Trust the database, not just the response body."""
    created = auth_api.post("/api/todos", data={"title": "Persisted?"}).json()
    row = db.execute(
        "SELECT user_id, title, done FROM todos WHERE id = ?", (created["id"],)
    ).fetchone()
    assert row is not None, "API returned 201 but nothing was written"
    assert (row["user_id"], row["title"], row["done"]) == (1, "Persisted?", 0)


@pytest.mark.db
def test_delete_leaves_no_orphan_row(auth_api, db):
    created = auth_api.post("/api/todos", data={"title": "Gone soon"}).json()
    auth_api.delete(f"/api/todos/{created['id']}")
    count = db.execute(
        "SELECT COUNT(*) AS n FROM todos WHERE id = ?", (created["id"],)
    ).fetchone()["n"]
    assert count == 0
