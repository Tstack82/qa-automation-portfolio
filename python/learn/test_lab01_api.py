"""
LAB 01 — API testing brush-up

Read docs/labs/01-api.md first. It is two pages.

Fixtures you have here (all defined in python/conftest.py):

    api        an unauthenticated APIRequestContext, base_url already set
    auth_api   the same thing, but carrying a valid bearer token for `terry`
    token      the raw token string, if you want to build your own headers
    db         a read-only sqlite3 connection, for lab 02

Playwright's request API:

    res = api.get("/api/todos")
    res = api.post("/api/login", data={"username": "terry", "password": "x"})
    res = auth_api.patch(f"/api/todos/{id}", data={"done": True})
    res = auth_api.delete(f"/api/todos/{id}")

    res.status   -> int          res.ok   -> bool
    res.json()   -> dict/list    res.text() -> str

The app: POST /api/login, GET/POST /api/todos, PATCH/DELETE /api/todos/<id>,
GET /api/health. Seeded users: terry/Passw0rd! (todos 1 and 2) and
dakota/Hunter2!! (todo 3).

Delete the pytest.fail line in each exercise and write the test.
"""

import pytest

pytestmark = pytest.mark.api


# ---------------------------------------------------------------------------
# Warm-up
# ---------------------------------------------------------------------------

def test_1_1_health_endpoint_returns_ok(api):
    """
    1.1 — Assert GET /api/health returns 200 and the body {"status": "ok"}.

    Two assertions. Start here to confirm your setup works.
    """
    pytest.fail("TODO: call api.get('/api/health') and assert on .status and .json()")


def test_1_2_login_returns_a_token(api):
    """
    1.2 — POST valid credentials to /api/login.

    Assert the status is 200, that the returned username is 'terry', and that
    the token is a 32-character string.

    Hint: assert on the *shape* of the token, never its value — it is random
    on every call. This is the single most common way a new API test becomes
    flaky.
    """
    pytest.fail("TODO: post valid credentials and assert status, username, token length")


# ---------------------------------------------------------------------------
# Auth — the cases that matter and are painful to reach through a browser
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "username,password",
    [
        # TODO 1.3a: fill this list in.
        # You want at least: right user + wrong password, unknown user,
        # empty username, empty password. Give each one an id in `ids=`
        # so a failure names the case instead of saying "case 2".
    ],
    ids=[],
)
def test_1_3_login_rejects_bad_credentials(api, username, password):
    """
    1.3 — Parametrize the bad-credential cases.

    Every case should return 401 with {"error": "invalid credentials"}.

    Why parametrize instead of four separate tests: one place to add a case,
    and the failure output names the specific case that broke.

    While the list is empty, pytest collects zero cases and reports this as
    SKIPPED, not failed — so `run learn` will show it as 1 skipped rather than
    in your worklist. Watch for that: a test that quietly stops running is
    worse than one that fails, because nobody investigates a green build.
    Fill the list first.
    """
    pytest.fail("TODO: assert 401 and the error message")


def test_1_4_todos_require_authentication(api):
    """
    1.4 — Assert that GET /api/todos and POST /api/todos both return 401
    when called with no token.

    Use the `api` fixture (unauthenticated), not `auth_api`.
    """
    pytest.fail("TODO: assert both endpoints reject unauthenticated calls")


# ---------------------------------------------------------------------------
# Validation boundaries — where bugs actually live
# ---------------------------------------------------------------------------

def test_1_5_create_rejects_a_blank_title(auth_api):
    """
    1.5 — POST a todo with an empty title, and again with '   ' (spaces only).

    Both should return 400 with {"error": "title is required"}.

    The whitespace case is the interesting one: it is the case a developer
    forgets, because "" is obviously empty and "   " is not obviously anything.
    """
    pytest.fail("TODO: assert both blank cases return 400")


def test_1_6_title_length_boundary(auth_api):
    """
    1.6 — The API caps titles at 120 characters.

    Assert 120 characters is accepted (201) and 121 is rejected (400), and that
    the error mentions the limit.

    Test the boundary, not the middle. A test with a 50-character title proves
    almost nothing; 120 and 121 prove the comparison operator is correct.
    Off-by-one at a boundary is one of the most common real bugs there is.
    """
    pytest.fail("TODO: assert the 120/121 boundary")


# ---------------------------------------------------------------------------
# The good stuff — data isolation between users
# ---------------------------------------------------------------------------

def test_1_7_list_returns_only_the_callers_todos(auth_api):
    """
    1.7 — GET /api/todos as terry.

    Assert you get exactly terry's two seeded todos, and that dakota's todo
    ('Should never be visible to terry') is NOT in the response.

    Assert the absence explicitly. "The two expected items are present" is a
    weaker claim than "and nothing else is" — a leak that returns three rows
    would pass the first check.
    """
    pytest.fail("TODO: assert terry's todos are returned and dakota's is not")


def test_1_8_cannot_modify_another_users_todo(auth_api):
    """
    1.8 — Todo id 3 belongs to dakota.

    Assert that terry gets 404 when trying to DELETE it, and 404 when trying
    to PATCH it.

    Worth knowing: 404 rather than 403 is deliberate. A 403 confirms the record
    exists, which leaks information to an attacker probing for valid ids.
    Interviewers like candidates who notice this.
    """
    pytest.fail("TODO: assert both operations return 404")


# ---------------------------------------------------------------------------
# Round-trip
# ---------------------------------------------------------------------------

def test_1_9_full_todo_lifecycle(auth_api):
    """
    1.9 — Create, toggle, verify, delete, verify gone.

    1. POST a new todo, assert 201, keep the id
    2. PATCH it done=True, assert 200 and done == 1
    3. GET the list, assert your todo is in it
    4. DELETE it, assert 204
    5. GET the list again, assert it is gone

    Note the app returns done as 1/0 (SQLite has no boolean type), not
    True/False. Assert against what the API actually returns, not what you
    assume it returns — check with res.json() if you are unsure.
    """
    pytest.fail("TODO: walk the full lifecycle")


def test_1_10_a_deleted_todo_stays_deleted(auth_api):
    """
    1.10 — Create a todo, delete it, then try to delete it AGAIN.

    What should the second delete return? Decide what you think is correct,
    write the assertion, and run it.

    If your assertion fails, you have just found the more interesting question:
    is the API wrong, or was your expectation wrong? Both happen in real work,
    and being able to argue which one it is — rather than silently changing the
    test to match the code — is a large part of the job.
    """
    pytest.fail("TODO: decide what a repeated delete should do, then assert it")
