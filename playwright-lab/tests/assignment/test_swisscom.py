"""ASSIGNMENT — Swisscom (www.swisscom.ch)

Read ASSIGNMENT.md before starting. Write your solutions here.

Ground rules, enforced by conftest.py:
  * The `block_form_submissions` fixture aborts every non-GET request to
    swisscom.ch. Use it on any test that touches a form. Do not remove it.
  * Serial execution only:  make assignment
  * No real personal data anywhere in this file.

Delete the `xfail` markers as you implement each task.
"""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import expect

from config import SETTINGS, SWISSCOM_LANGUAGES
from pages.swisscom_home import SwisscomHomePage

pytestmark = [pytest.mark.assignment, pytest.mark.swisscom]


@pytest.fixture
def swisscom(page, site_available) -> SwisscomHomePage:
    site_available(SETTINGS.swisscom_base_url)
    return SwisscomHomePage(page)


# ===========================================================================
# WORKED EXAMPLE — the safety pattern you must reuse in Task A5
# ===========================================================================


def test_form_submissions_are_blocked_by_the_harness(page, block_form_submissions):
    """Proof that the safety net works. Runs entirely locally.

    This is the pattern for Task A5: trigger the submit, then assert on the
    *intercepted* request rather than on a server response.
    """
    page.set_content(
        """
        <form method="POST" action="https://www.swisscom.ch/fake-endpoint">
          <input name="email" required />
          <button type="submit">Send</button>
        </form>
        """
    )
    page.get_by_role("textbox").fill("lab-user@example.invalid")
    page.get_by_role("button", name="Send").click()
    page.wait_for_timeout(500)

    assert block_form_submissions, "Expected the POST to be intercepted and recorded"
    assert "swisscom.ch" in block_form_submissions[0]


def test_route_fulfill_serves_a_stubbed_response(page):
    """WORKED EXAMPLE for A6 — runs entirely offline.

    Shows the pattern you must apply to the real search endpoint: intercept a
    request and *fulfil* it with your own body, so the assertion depends on
    your data, not on the network.
    """
    page.route(
        "**/api/results*",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body='{"results": ["alpha", "beta"]}',
        ),
    )
    page.set_content(
        """
        <div id="out">loading…</div>
        <script>
          fetch('https://stub.example.invalid/api/results?q=x')
            .then(r => r.json())
            .then(d => { document.getElementById('out').textContent = d.results.join(','); });
        </script>
        """
    )
    # Web-first assertion: auto-waits for the fetch to resolve. No sleeps.
    expect(page.locator("#out")).to_have_text("alpha,beta")


# ===========================================================================
# TASK A1 — Page object + smoke  
# ===========================================================================


@pytest.mark.xfail(reason="Not implemented", strict=False)
def test_a1_home_page_loads(swisscom):
    """Implement SwisscomHomePage.open_home() and expect_loaded(), then assert
    the residential home page loads in English with a meaningful title."""
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented", strict=False)
def test_a1_cookie_banner_is_handled(page, site_available):
    """Assert that after open_home(), no consent overlay is intercepting clicks.

    Hint: a good assertion here is behavioural — can you actually click a nav
    item? — not just "the banner element is gone".
    """
    raise NotImplementedError


# ===========================================================================
# TASK A2 — Navigation integrity  
# ===========================================================================


@pytest.mark.xfail(reason="Not implemented", strict=False)
def test_a2_primary_navigation_is_present(swisscom):
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented", strict=False)
def test_a2_no_broken_first_party_links_in_footer(swisscom):
    """De-duplicate, restrict to swisscom.ch, sample if large, report all
    failures at once."""
    raise NotImplementedError


# ===========================================================================
# TASK A3 — Localisation  
# ===========================================================================


@pytest.mark.xfail(reason="Not implemented", strict=False)
@pytest.mark.parametrize("lang", SWISSCOM_LANGUAGES)
def test_a3_each_language_serves_correct_locale(page, site_available, lang):
    """For each of de/fr/it/en assert the URL, <html lang>, and that the page
    content is actually in that language (not just the URL)."""
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented", strict=False)
def test_a3_language_switcher_preserves_the_current_page(swisscom):
    """Navigate to a sub-page, switch language via the switcher, and assert you
    remain on the equivalent page rather than being dumped on the home page.

    If the site does NOT preserve it, that is a legitimate finding — document
    it in FINDINGS.md and assert the actual behaviour."""
    raise NotImplementedError


# ===========================================================================
# TASK A4 — Search  
# ===========================================================================


@pytest.mark.xfail(reason="Not implemented", strict=False)
def test_a4_search_returns_relevant_results(swisscom):
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented", strict=False)
def test_a4_search_with_no_results_is_handled_gracefully(swisscom):
    """Search for a nonsense string. Assert a helpful empty state — not a
    crash, not an infinite spinner, not a blank page."""
    raise NotImplementedError


# ===========================================================================
# TASK A5 — Interception & resilience  
# ===========================================================================


@pytest.mark.xfail(reason="Not implemented", strict=False)
def test_a5_form_validation_without_submitting(page, site_available, block_form_submissions):
    """Find a form on the site. Assert its client-side validation rejects an
    invalid input. The `block_form_submissions` fixture guarantees nothing
    reaches Swisscom — but you must still not enter real personal data."""
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented", strict=False)
def test_a5_page_survives_a_failing_third_party_script(page, site_available):
    """Abort all requests to third-party domains, then assert core content and
    navigation still render. This is a real resilience property."""
    raise NotImplementedError


# ===========================================================================
# TASK A6 — Response mocking for determinism
# ===========================================================================


@pytest.mark.xfail(reason="Not implemented", strict=False)
def test_a6_search_empty_state_is_deterministic(swisscom):
    """Use SwisscomHomePage.mock_search() to fulfil the search request with an
    EMPTY payload, run search(), then assert the empty-state UI with a
    web-first `expect(...)`. The result must not depend on the live backend."""
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented", strict=False)
def test_a6_search_populated_state_is_deterministic(swisscom):
    """Fulfil the search request with a small SYNTHETIC result set and assert
    those exact results render. Assert on YOUR data, not Swisscom's."""
    raise NotImplementedError
