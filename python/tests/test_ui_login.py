"""UI coverage for the login flow — the one place the form itself is the SUT."""

import pytest
from playwright.sync_api import expect

from pages import BoardPage, LoginPage

pytestmark = pytest.mark.ui


@pytest.fixture
def login(page, base_url):
    return LoginPage(page, base_url).open()


@pytest.mark.smoke
def test_valid_credentials_reach_the_board(login, page):
    login.sign_in("terry", "Passw0rd!")
    board = BoardPage(page)
    expect(board.view).to_be_visible()
    expect(board.current_user).to_have_text("terry")
    expect(login.view).to_be_hidden()


def test_invalid_password_shows_an_error_and_stays_put(login):
    login.sign_in("terry", "nope")
    expect(login.error).to_have_text("Invalid username or password.")
    expect(login.view).to_be_visible()


def test_error_message_does_not_leak_whether_the_user_exists(login):
    """
    Same wording for a bad password and an unknown account.

    Both paths are asserted against one expected string rather than capturing
    the first message and comparing the second to it: `text_content()` does not
    auto-wait, so capture-then-compare can read an empty node and then "pass"
    against its own empty capture.
    """
    expected = "Invalid username or password."

    login.sign_in("terry", "nope")  # account exists, wrong password
    expect(login.error).to_have_text(expected)

    login.open().sign_in("ghost", "nope")  # account does not exist
    expect(login.error).to_have_text(expected)


def test_sign_out_returns_to_the_login_form(login, page):
    login.sign_in("terry", "Passw0rd!")
    board = BoardPage(page)
    expect(board.view).to_be_visible()
    page.get_by_test_id("logout").click()
    expect(login.view).to_be_visible()
    expect(login.username).to_have_value("")
