"""Shared pytest fixtures.

Notably this file is where the Rules of Engagement are *enforced*, not just
documented: `block_form_submissions` aborts any non-GET request to a target
site so a stray `.click()` on a submit button can never reach production.
"""

from __future__ import annotations

import socket
import urllib.error
import urllib.parse
import urllib.request
from typing import Iterator

import pytest
from playwright.sync_api import Page, Route

from config import SETTINGS

# --------------------------------------------------------------------------- #
# Browser / context configuration
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict) -> dict:
    """Extend pytest-playwright's launch args.

    --disable-dev-shm-usage matters on small VMs: Chromium's default /dev/shm
    is 64 MB in many container/VM images and it will crash mid-run without this.
    """
    return {
        **browser_type_launch_args,
        "headless": SETTINGS.headless,
        "slow_mo": SETTINGS.slow_mo,
        "args": [
            "--disable-dev-shm-usage",
            "--no-sandbox",
            "--disable-gpu",
        ],
    }


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict, playwright) -> dict:
    default_ua = (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
    return {
        **browser_context_args,
        "viewport": {"width": SETTINGS.viewport_width, "height": SETTINGS.viewport_height},
        "user_agent": f"{default_ua} {SETTINGS.user_agent_suffix}",
        "locale": "en-GB",
        "timezone_id": "Europe/Zurich",
        "ignore_https_errors": False,
    }


@pytest.fixture(autouse=True)
def _apply_timeouts(page: Page) -> None:
    page.set_default_timeout(SETTINGS.default_timeout)
    page.set_default_navigation_timeout(SETTINGS.navigation_timeout)


# --------------------------------------------------------------------------- #
# Safety net — enforced, not advisory
# --------------------------------------------------------------------------- #

_PROTECTED_HOSTS = ("swisscom.ch", "swisscom.com")


@pytest.fixture
def block_form_submissions(page: Page) -> Iterator[list[str]]:
    """Abort every state-changing request to a protected host.

    Yields the list of blocked URLs so a test can assert the submission was
    *attempted* — which is what you actually want to verify — without the
    request ever leaving the VM.
    """
    blocked: list[str] = []

    def handler(route: Route) -> None:
        request = route.request
        host = urllib.parse.urlparse(request.url).netloc.lower()
        is_protected = any(host.endswith(h) for h in _PROTECTED_HOSTS)

        if is_protected and request.method.upper() not in {"GET", "HEAD"}:
            blocked.append(request.url)
            route.abort("blockedbyclient")
            return
        route.continue_()

    page.route("**/*", handler)
    yield blocked
    page.unroute("**/*", handler)


# --------------------------------------------------------------------------- #
# Live-site guard
# --------------------------------------------------------------------------- #


def _site_reachable(url: str, timeout: float = 8.0) -> tuple[bool, str]:
    """Real HTTP probe, not just a TCP connect.

    A TCP connect to :443 succeeds even when a corporate proxy is intercepting
    and serving a deny page — which would let tests run and fail confusingly.
    Checking the status code catches that case.
    """
    request = urllib.request.Request(
        url,
        method="GET",
        headers={"User-Agent": SETTINGS.user_agent_suffix},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            if response.status >= 400:
                return False, f"HTTP {response.status}"
            return True, "ok"
    except urllib.error.HTTPError as exc:
        # 403/429 from a WAF still proves the real site is answering, but the
        # suite will not behave — treat it as unavailable and say so.
        return False, f"HTTP {exc.code} (WAF or rate limit?)"
    except (urllib.error.URLError, socket.timeout, OSError) as exc:
        return False, f"{type(exc).__name__}: {exc}"


@pytest.fixture(scope="session")
def site_available():
    """Skip (don't fail) when a target site is unreachable.

    A trainee whose VM lost egress should see 'skipped: unreachable', not a wall
    of red that looks like their own code is broken.
    """
    cache: dict[str, tuple[bool, str]] = {}

    def _check(url: str) -> None:
        parsed = urllib.parse.urlparse(url)
        origin = f"{parsed.scheme or 'https'}://{parsed.netloc or url}"
        if origin not in cache:
            cache[origin] = _site_reachable(origin)
        ok, detail = cache[origin]
        if not ok:
            pytest.skip(f"{origin} not reachable from this VM ({detail}) — check egress on :443")

    return _check


# --------------------------------------------------------------------------- #
# Reporting
# --------------------------------------------------------------------------- #


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach the page URL to failures — the single most useful debugging clue
    when a marketing site has silently redirected or geo-fenced you."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page:
            try:
                report.sections.append(("Page URL at failure", page.url))
            except Exception:
                pass
