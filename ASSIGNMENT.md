# Graded Assignment

**Target site:** `https://www.swisscom.ch`
**Weight:** 100 marks
**Time allowance:** 6 hours
**Submission:** a git branch named `submission/<your-name>`

---

## Scenario

You have joined the QA team responsible for a large telecom's public website.
The site is multilingual (German, French, Italian, English), serves separate
residential and business audiences, and carries a lot of third-party marketing
tags. There is no existing automated coverage of the public site.

Your manager wants a **starter regression pack**: a small, trustworthy suite
that would catch the failures that actually embarrass the company — broken
navigation, a language switcher that dumps users on the home page, a search box
that returns nothing, a page that white-screens when a marketing tag fails.

Nobody wants fifty flaky tests. They want a dozen that are always right.

---

## Hard constraints

Violating any of these is an automatic fail, regardless of test quality.

1. **No writes.** No form submissions reaching Swisscom, no accounts, no
   trials, no callback requests, no newsletter signups. Use the
   `block_form_submissions` fixture on any test that touches a form.
2. **No real personal data.** Use `example.invalid` addresses and obviously
   synthetic names. Never your own details, never a real customer's.
3. **Serial execution.** Run with `make assignment`. Do not add xdist workers.
4. **No load testing.** No loops hammering a page to "measure performance".
5. **Keep the identifying User-Agent** configured in `conftest.py`.

If you think a task can't be completed within these constraints, say so in
`FINDINGS.md` and implement the closest safe alternative. That reasoning earns
marks; quietly breaking a rule loses all of them.

---

## Tasks

Implement in `tests/assignment/test_swisscom.py` and `pages/swisscom_home.py`.
Method signatures in the page object scaffold are fixed — do not rename them.

### A1 — Page object and smoke coverage (15 marks)

Complete `SwisscomHomePage.open_home()` and `expect_loaded()`.

- The residential home page loads in English
- The cookie consent overlay is handled such that subsequent clicks work
- `expect_loaded()` makes a *meaningful* assertion. "The title is non-empty"
  scores zero.

### A2 — Navigation integrity (20 marks)

- Assert the primary navigation is present and stable
- Check first-party footer links for broken URLs (>= 400)
- De-duplicate, stay on `swisscom.ch`, sample if the list is long
- Report **all** failures in one assertion message, not just the first

### A3 — Localisation (20 marks) — *the highest-value section*

- For each of `de`, `fr`, `it`, `en`: assert the URL, the `<html lang>`
  attribute, **and** that the rendered content is genuinely in that language
- Use the on-page switcher, not a direct `goto()`, for
  `test_a3_language_switcher_preserves_the_current_page`
- Navigate to a sub-page, switch language, assert you land on the equivalent
  page

> Asserting "content is genuinely in French" is deliberately open-ended.
> Checking a known UI string is fine. Explain your approach and its limits.

### A4 — Search (10 marks)

- A realistic query returns relevant results
- A nonsense query produces a graceful empty state — not a spinner, not a
  blank page, not a stack trace

### A5 — Interception and resilience (15 marks)

- Assert a form's client-side validation rejects invalid input, with the
  submission intercepted
- Abort all third-party requests and assert core content and navigation still
  render

### A6 — Response mocking for determinism (15 marks)

Live search is flaky to assert against — the results change. Instead, **control
it**.

- Implement `SwisscomHomePage.mock_search(page, payload)` using `page.route()`
  and `route.fulfill()` to stub the search backend response.
- Write `test_a6_search_empty_state_is_deterministic`: fulfil the search request
  with an **empty** result payload and assert the UI shows its empty state.
- Write `test_a6_search_populated_state_is_deterministic`: fulfil with a small
  **synthetic** result set and assert those exact results render.
- Neither test may depend on what Swisscom actually returns. If you cannot find
  the real search endpoint to intercept, document how you discovered (or failed
  to discover) it in `FINDINGS.md` and stub at the closest layer you can.

### A7 — Discovery with Playwright tooling (5 marks)

Pick **one** locator or flow you were unsure about and discover it using
Playwright's own tooling rather than guessing:

- `playwright codegen https://www.swisscom.ch/en/residential.html`, or
- a saved trace opened with `playwright show-trace`.

In `FINDINGS.md`, include: what you were looking for, which tool you used, and
the selector/flow you settled on and why. Attach a screenshot or the generated
snippet as evidence.

---

## Deliverables

| File | Contents |
|---|---|
| `pages/swisscom_home.py` | Completed page object, including `mock_search()` |
| `tests/assignment/test_swisscom.py` | Your tests, all `xfail` markers removed |
| `FINDINGS.md` | See below, including your A7 discovery evidence |
| `reports/report.html` | Committed evidence of your final run |

### `FINDINGS.md` must contain

1. **Bugs or oddities found** — anything from a genuine defect to a soft-404 to
   an inconsistent language switch. For each: what you expected, what happened,
   how to reproduce, and how serious you think it is.
2. **Tests you chose not to write** and why. Scope judgement is being assessed.
3. **Flakiness log** — anything that failed intermittently, your diagnosis, and
   what you did about it.
4. **Constraint conflicts** — anything you couldn't test safely, and your
   alternative.

A submission with 12 solid tests and a thoughtful `FINDINGS.md` outscores one
with 30 tests and no analysis.

---

## Marking summary

| Section | Marks |
|---|---|
| A1 Page object & smoke | 15 |
| A2 Navigation integrity | 20 |
| A3 Localisation | 20 |
| A4 Search | 10 |
| A5 Interception & resilience | 15 |
| A6 Response mocking (determinism) | 15 |
| A7 Discovery with Playwright tooling | 5 |
| **Subtotal** | **100** |
| Code quality modifier | −15 to +10 |
| Constraint violation | automatic fail |

Your instructor holds the detailed band descriptors and will walk you through
them at the debrief.

---

## Submitting

```bash
git checkout -b submission/<your-name>
git add pages/ tests/ FINDINGS.md reports/report.html
git commit -m "Swisscom regression pack submission"
git push -u origin submission/<your-name>
```

Before you push, confirm:

```bash
make assignment          # your suite, serial
git diff --stat main     # you changed only what you should have
```
