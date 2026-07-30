"""Base page object.

Design rule enforced throughout this suite: page objects expose *intent*
("open the pricing page", "accept cookies") and never leak Playwright
locators to tests. If a test contains a CSS selector, the page object is
incomplete.
"""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect


class BasePage:
    #: Overridden by subclasses; used by `open()`.
    path: str = "/"
    base_url: str = ""

    def __init__(self, page: Page) -> None:
        self.page = page

    # ----------------------------------------------------------------- nav
    def open(self, path: str | None = None) -> "BasePage":
        target = path if path is not None else self.path
        url = target if target.startswith("http") else f"{self.base_url}/{target.lstrip('/')}"
        self.page.goto(url, wait_until="domcontentloaded")
        return self

    @property
    def title(self) -> str:
        return self.page.title()

    # ------------------------------------------------------------- consent
    #: Ordered candidates. Consent tooling differs per vendor (OneTrust,
    #: Usercentrics, custom), and sites swap vendors without notice — so we try
    #: several accessible-name patterns rather than one brittle CSS id.
    CONSENT_ACCEPT_PATTERNS = (
        "Accept all",
        "Accept All Cookies",
        "Alle akzeptieren",
        "Tout accepter",
        "Accetta tutti",
        "I agree",
        "Allow all",
    )

    def dismiss_cookie_banner(self, timeout: int = 6000) -> bool:
        """Best-effort consent dismissal. Returns True if a banner was handled.

        Deliberately non-fatal: not every visit shows a banner (it may be
        suppressed by an existing cookie, or by region), so a missing banner is
        a normal outcome, not an error.
        """
        for pattern in self.CONSENT_ACCEPT_PATTERNS:
            button = self.page.get_by_role("button", name=pattern, exact=False)
            try:
                button.first.wait_for(state="visible", timeout=timeout // len(self.CONSENT_ACCEPT_PATTERNS) + 500)
            except Exception:
                continue
            try:
                button.first.click()
                self.page.wait_for_timeout(500)  # let the overlay unmount
                return True
            except Exception:
                continue
        return False

    # --------------------------------------------------------------- utils
    def link_by_name(self, name: str) -> Locator:
        return self.page.get_by_role("link", name=name, exact=False)

    def expect_loaded(self) -> None:
        """Subclasses override with a meaningful readiness assertion."""
        expect(self.page).to_have_title(__import__("re").compile(r".+"))
