from __future__ import annotations

from playwright.sync_api import Page


class BasePage:
    """
    Thin base for page objects.

    Page objects here expose *locators and intent*, never assertions. Keeping
    `expect(...)` in the tests is what makes failures read as
    "test_x failed because y" rather than "helper method blew up somewhere".
    """

    def __init__(self, page: Page, base_url: str = "") -> None:
        self.page = page
        self.base_url = base_url

    def testid(self, name: str):
        return self.page.get_by_test_id(name)
