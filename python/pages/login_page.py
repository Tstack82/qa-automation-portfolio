from __future__ import annotations

from playwright.sync_api import Page

from .base_page import BasePage


class LoginPage(BasePage):
    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self.view = self.testid("login-view")
        self.username = self.testid("username")
        self.password = self.testid("password")
        self.submit = self.testid("login-submit")
        self.error = self.testid("login-error")

    def open(self) -> "LoginPage":
        self.page.goto(self.base_url)
        return self

    def sign_in(self, username: str, password: str) -> "LoginPage":
        self.username.fill(username)
        self.password.fill(password)
        self.submit.click()
        return self
