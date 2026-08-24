"""
UI coverage for the board.

Every test here starts from `signed_in_page`, which seeds auth via the API.
Nothing re-drives the login form: that is already covered once, in
test_ui_login.py, and repeating it in every test buys nothing but runtime.
"""

import pytest
from playwright.sync_api import expect

from pages import BoardPage

pytestmark = pytest.mark.ui


@pytest.fixture
def board(signed_in_page):
    return BoardPage(signed_in_page)


@pytest.mark.smoke
def test_seeded_todos_render(board):
    expect(board.items).to_have_count(2)
    assert board.titles() == ["Wire up GitHub Actions", "Add API coverage for /todos"]


def test_add_a_todo(board):
    board.add("Learn GitHub Actions")
    expect(board.item("Learn GitHub Actions")).to_be_visible()
    expect(board.items).to_have_count(3)


def test_input_clears_after_a_successful_add(board):
    board.add("Clear me")
    expect(board.new_todo).to_have_value("")


def test_blank_title_is_rejected_in_the_ui(board):
    board.add("   ")
    expect(board.error).to_have_text("title is required")
    expect(board.items).to_have_count(2)


def test_toggling_marks_the_row_complete(board):
    row = board.item("Wire up GitHub Actions")
    expect(row).to_have_attribute("data-done", "0")
    board.toggle("Wire up GitHub Actions")
    expect(row).to_have_attribute("data-done", "1")


def test_remaining_counter_tracks_completion(board):
    expect(board.remaining).to_have_text("1 remaining of 2")
    board.toggle("Wire up GitHub Actions")
    # expect(board.remaining).to_have_text("0 remaining of 2")
    assert board.remaining.text_content() == "0 remaining of 2"
    board.add("Something new")
    expect(board.remaining).to_have_text("1 remaining of 3")


def test_delete_removes_the_row(board):
    board.delete("Wire up GitHub Actions")
    expect(board.items).to_have_count(1)
    expect(board.item("Wire up GitHub Actions")).to_have_count(0)


@pytest.mark.db
def test_ui_add_is_actually_persisted(board, db):
    """Close the loop: the UI said it worked, so the database should agree."""
    board.add("End to end for real")
    expect(board.item("End to end for real")).to_be_visible()
    row = db.execute(
        "SELECT user_id, done FROM todos WHERE title = ?", ("End to end for real",)
    ).fetchone()
    assert row is not None, "row rendered in the UI but was never written to the database"
    assert (row["user_id"], row["done"]) == (1, 0)


def test_no_console_errors_during_a_normal_session(signed_in_page):
    """A cheap guard that catches a whole class of regressions for free."""
    errors: list[str] = []
    signed_in_page.on(
        "console", lambda msg: errors.append(msg.text) if msg.type == "error" else None
    )
    signed_in_page.on("pageerror", lambda exc: errors.append(str(exc)))

    board = BoardPage(signed_in_page)
    board.add("Console check")
    board.toggle("Console check")
    board.delete("Console check")
    expect(board.items).to_have_count(2)

    assert errors == [], f"console errors during a clean flow: {errors}"
