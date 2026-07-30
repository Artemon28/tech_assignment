"""Swisscom page object — SCAFFOLD.

You complete this as part of the assignment. Method signatures are given so the
grader can run a consistent smoke check against every submission; do not rename
them. Add whatever extra methods you need.
"""

from __future__ import annotations

import re

from playwright.sync_api import Locator, Page, expect

from config import SETTINGS, swisscom_url
from pages.base_page import BasePage


class SwisscomHomePage(BasePage):
    """Swisscom residential home page.

    A few load-bearing facts, deliberately minimal — discovering the rest
    (nav labels, the switcher control, the search box, the search request) is
    part of the assessment. Use `playwright codegen` or a trace if you are
    unsure (see Task A7).

    * URL shape is ``/{lang}/residential.html`` with lang in de|fr|it|en.
    * ``swisscom.com`` redirects to ``swisscom.ch``.
    * A cookie consent overlay can appear on first visit and block clicks.
      ``BasePage.dismiss_cookie_banner()`` is a starting point — verify it
      actually works here and extend it if it does not.
    """

    path = "/en/residential.html"

    def __init__(self, page: Page, lang: str = "en") -> None:
        super().__init__(page)
        self.base_url = SETTINGS.swisscom_base_url
        self.lang = lang

    # ------------------------------------------------------------ actions
    def open_home(self, lang: str | None = None) -> "SwisscomHomePage":
        """TODO: navigate to the residential home page in `lang`, then dismiss
        the cookie banner. Return self."""
        raise NotImplementedError("Assignment task A1")

    def switch_language(self, lang: str) -> "SwisscomHomePage":
        """TODO: use the on-page language switcher (NOT a direct goto) to change
        language. Return self."""
        raise NotImplementedError("Assignment task A3")

    def search(self, term: str) -> "SwisscomHomePage":
        """TODO: open the site search and submit `term`."""
        raise NotImplementedError("Assignment task A4")

    def mock_search(self, page: Page, payload: dict) -> None:
        """TODO (A6): intercept the site's search backend request with
        ``page.route()`` and fulfil it deterministically with ``route.fulfill()``
        using `payload`.

        Your tests must then assert on *payload*, not on whatever the live site
        would return. Return nothing; register the route so subsequent
        `search()` calls hit your stub.
        """
        raise NotImplementedError("Assignment task A6")

    # ---------------------------------------------------------- properties
    @property
    def current_language(self) -> str:
        """TODO: return the active language code, derived from the URL or the
        <html lang> attribute. Justify your choice in a comment."""
        raise NotImplementedError("Assignment task A3")

    @property
    def main_navigation_items(self) -> list[str]:
        """TODO: return the visible top-level navigation labels."""
        raise NotImplementedError("Assignment task A2")

    # ---------------------------------------------------------- assertions
    def expect_loaded(self) -> None:
        """TODO: assert the page is genuinely the Swisscom residential page.
        'Title is non-empty' is not good enough."""
        raise NotImplementedError("Assignment task A1")
