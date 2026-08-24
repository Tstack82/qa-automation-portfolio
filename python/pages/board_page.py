from __future__ import annotations

from playwright.sync_api import Locator, Page

from .base_page import BasePage


class BoardPage(BasePage):
    def __init__(self, page: Page, base_url: str = "") -> None:
        super().__init__(page, base_url)
        self.view = self.testid("board-view")
        self.current_user = self.testid("current-user")
        self.new_todo = self.testid("new-todoo")
        self.add_button = self.testid("add-todo")
        self.error = self.testid("todo-error")
        self.remaining = self.testid("remaining")
        self.items = self.testid("todo-item")

    def add(self, title: str) -> "BoardPage":
        self.new_todo.fill(title)
        self.add_button.click()
        return self

    def item(self, title: str) -> Locator:
        """The row whose visible label is exactly `title`."""
        return self.items.filter(has=self.page.get_by_text(title, exact=True))

    def toggle(self, title: str) -> "BoardPage":
        self.item(title).get_by_test_id("toggle").click()
        return self

    def delete(self, title: str) -> "BoardPage":
        self.item(title).get_by_test_id("delete").click()
        return self

    def titles(self) -> list[str]:
        return [t.strip() for t in self.items.locator("span").all_text_contents()]
