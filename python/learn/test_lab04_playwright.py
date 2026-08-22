"""
LAB 04 — Playwright

Read docs/labs/04-playwright.md first.

Fixtures:

    page             a fresh browser page (from pytest-playwright)
    base_url         the running app's URL
    signed_in_page   a page already past the login screen
    auth_api         authenticated API context, for setting up data fast

Page objects (python/pages/) — reuse them rather than re-deriving locators:

    from pages import LoginPage, BoardPage
    login = LoginPage(page, base_url).open()
    board = BoardPage(signed_in_page)

Assertions — always the `expect()` form, never a bare assert on a locator:

    from playwright.sync_api import expect
    expect(board.items).to_have_count(3)
    expect(board.error).to_have_text("title is required")
    expect(row).to_have_attribute("data-done", "1")

`expect()` retries until it passes or times out. A bare
`assert locator.text_content() == "x"` reads once, immediately, and is the
single largest source of flake in browser suites. If you write only one thing
down from this lab, write that down.

Run just this lab:   run learn-lab 04
Watch it happen:     run learn-lab 04 --headed --slowmo 500
"""

import pytest
from playwright.sync_api import expect

from pages import BoardPage, LoginPage

pytestmark = pytest.mark.ui


# ---------------------------------------------------------------------------
# Locators
# ---------------------------------------------------------------------------

def test_4_1_sign_in_through_the_form(page, base_url):
    """
    4.1 — Use LoginPage to sign in as terry / Passw0rd!, then assert the board
    is visible and shows 'terry' as the current user.

    Look at pages/login_page.py first — the methods are already written.
    """
    pytest.fail("TODO: sign in via the page object and assert you reached the board")


def test_4_2_find_a_row_by_its_text(signed_in_page):
    """
    4.2 — Assert the row whose label is exactly 'Wire up GitHub Actions' is
    visible, and that there are exactly 2 rows.

    BoardPage.item(title) already does the filtering. Read how it works:
    it filters the list of rows down to the one *containing* an exact-text
    match, rather than indexing into the list by position.

    Why that matters: `items.nth(0)` breaks the moment sort order changes or
    someone inserts a row. Locating by meaningful content does not.
    """
    pytest.fail("TODO: assert the row is visible and the count is 2")


# ---------------------------------------------------------------------------
# Auto-waiting — the thing Selenium made you write by hand
# ---------------------------------------------------------------------------

def test_4_3_add_a_todo_and_watch_it_appear(signed_in_page):
    """
    4.3 — Add a todo, then assert it is visible and the count went to 3.

    Note what you did NOT have to write: no explicit wait, no WebDriverWait,
    no polling loop, no sleep. `expect()` retries for you.

    If you are coming from Selenium, this is the single biggest day-to-day
    difference and it is worth being able to say out loud in an interview.
    """
    pytest.fail("TODO: add a todo and assert it appears")


def test_4_4_the_remaining_counter_updates(signed_in_page):
    """
    4.4 — The footer reads '<n> remaining of <total>'.

    Assert it starts at '1 remaining of 2', then toggle
    'Wire up GitHub Actions' complete and assert it becomes
    '0 remaining of 2'.

    This one fails intermittently if you write it wrong. Do it with
    expect(...).to_have_text(...) and it is rock solid; do it with
    `assert board.remaining.text_content() == ...` and you are racing the
    re-render. Try the wrong version once on purpose so you have seen the
    failure — that is the lesson.
    """
    pytest.fail("TODO: assert the counter before and after toggling")


# ---------------------------------------------------------------------------
# Route interception — testing what you cannot reproduce by hand
# ---------------------------------------------------------------------------

def test_4_5_the_ui_handles_a_server_error(signed_in_page):
    """
    4.5 — Force POST /api/todos to return a 500, then assert the UI shows the
    error and does NOT add a row.

    Pattern:

        def handler(route):
            if route.request.method == "POST":
                route.fulfill(status=500,
                              content_type="application/json",
                              body='{"error": "server exploded"}')
            else:
                route.continue_()

        signed_in_page.route("**/api/todos", handler)

    Note `route.continue_()` with the trailing underscore — `continue` is a
    Python keyword.

    This is the argument for route interception in one test: you cannot ask a
    backend to fail on demand, but error handling is exactly the code that is
    never exercised and therefore never right.
    """
    pytest.fail("TODO: intercept the POST, force a 500, assert the UI copes")


def test_4_6_the_ui_handles_a_slow_response(signed_in_page):
    """
    4.6 — Intercept GET /api/todos and delay it, then assert the page still
    ends up correct.

    Use `page.route` with a handler that sleeps briefly before
    `route.continue_()`.

    The point is not the delay. The point is proving your assertions are not
    quietly depending on the app being fast — which is why a suite that is
    green on your laptop goes red on a loaded CI runner.
    """
    pytest.fail("TODO: delay the response and assert the page still renders correctly")


# ---------------------------------------------------------------------------
# Guarding against a whole class of regressions, cheaply
# ---------------------------------------------------------------------------

def test_4_7_no_console_errors_during_a_normal_flow(signed_in_page):
    """
    4.7 — Collect console errors and page errors while you add, toggle and
    delete a todo. Assert the list is empty at the end.

        errors = []
        signed_in_page.on("console",
                          lambda m: errors.append(m.text) if m.type == "error" else None)
        signed_in_page.on("pageerror", lambda e: errors.append(str(e)))

    Cheap, and it catches a category of breakage no functional assertion will:
    the feature still works, but something is throwing on every render.
    """
    pytest.fail("TODO: capture console errors during a normal flow and assert none")


# ---------------------------------------------------------------------------
# Speed
# ---------------------------------------------------------------------------

def test_4_8_seed_data_through_the_api_not_the_ui(auth_api, signed_in_page):
    """
    4.8 — You need a board with five todos. Create them via `auth_api`, then
    reload the page and assert the UI shows seven rows (five plus the two
    seeded).

    Hint: after creating via the API, call signed_in_page.reload() — but the
    reload drops you back to the login screen, since the token lives in a
    page variable. Think about what that means and solve it: either create the
    todos BEFORE the page renders, or re-run the app's render() from the test.
    Look at how conftest.py's signed_in_page fixture does it.

    The principle is the one that matters most for suite runtime: set up state
    through the fastest interface available, and use the browser only for the
    thing you are actually testing.
    """
    pytest.fail("TODO: seed via the API, assert the UI reflects it")


# ---------------------------------------------------------------------------
# Traces
# ---------------------------------------------------------------------------

def test_4_9_deliberately_fail_this_one_and_read_the_trace(signed_in_page):
    """
    4.9 — Write an assertion you KNOW is wrong. For example, assert the board
    has 99 rows.

    Then run the lab and open the trace:

        run learn-lab 04 -k trace
        npx playwright show-trace python/artifacts/<test-name>/trace.zip

    Step through it. You get a DOM snapshot at every action, the network log,
    and the console. This is what makes a red CI build diagnosable without
    reproducing it locally — and "I read the trace" is a genuinely strong
    interview answer to 'how do you debug a flaky test?'

    Once you have opened the trace, change the assertion to something true so
    the lab goes green.
    """
    pytest.fail("TODO: fail on purpose, open the trace, then make it pass")
