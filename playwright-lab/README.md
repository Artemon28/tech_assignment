# Playwright + Python — Assignment

A self-contained training environment for browser automation with **Playwright (Python)** and **pytest**.
Designed to be dropped onto a Linux VM (provisioned by your existing Terraform) and handed to a trainee.

| Part | File | Target site | Purpose |
|---|---|---|---|
| Graded assignment | [`ASSIGNMENT.md`](../ASSIGNMENT.md) | `swisscom.ch` | Assessed deliverable |
| Grading | `RUBRIC.md` | — | Instructor-only — distributed separately, not on the trainee VM |

---

## ⚠️ Rules of engagement — read before running anything

This assignment drives a **real, third-party production website**. That is deliberate (real sites are messy,
and that is the lesson), but it comes with hard rules. Breaking them can get your VM's IP blocked and
is a fail condition.

1. **Read-only.** Never submit a form, create an account, start a trial, or trigger an email/callback.
   Where a task involves a form, you must intercept and block the request with `page.route()`.
2. **No load testing.** Serial execution only for the assignment. Never raise `-n` (xdist workers)
   above 2. Do not loop a test to "measure performance".
3. **No real personal data.** No real names, emails, phone numbers, or addresses — yours or anyone's.
   Use the `tests/_fixtures.py` synthetic data helpers.
4. **Respect the site.** A polite `User-Agent` identifying the assignment is set in `conftest.py`. Leave it on.
5. **Expect drift.** Marketing sites change weekly. A test that broke because the site changed is not
   necessarily a bad test — diagnosing *why* it broke is part of the assessment.

If a site is unreachable, the suite skips rather than fails — see the `site_available` fixture.

---

## Quick start (on the VM)

```bash
cd /opt/playwright-lab
source .venv/bin/activate

make check          # verify the environment is sane
make assignment     # run your submission
make report         # open reports/report.html
```

If you are setting up by hand instead of via Terraform:

```bash
sudo bash provisioning/bootstrap.sh
```

## Layout

```
playwright-lab/
├── provisioning/
│   ├── bootstrap.sh                     cloud-init / user_data script
│   └── terraform-snippet.tf             how to wire into your existing TF
├── config.py                            base URLs, timeouts, env handling
├── conftest.py                          fixtures: browser args, tracing, guards
├── pages/                               Page Object Model
├── tests/assignment/                    Trainee writes here
└── reports/                             HTML report, traces, screenshots
```

## Why headless Chromium only?

The bootstrap installs Chromium plus Firefox. WebKit needs a much heavier dependency set and is
disabled by default to keep VM image size and boot time down. Enable it in `bootstrap.sh` if your
curriculum needs cross-browser work.
