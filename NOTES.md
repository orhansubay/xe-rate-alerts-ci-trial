# NOTES

## 1. Approach

The app is small and partly built: a Vue 3 rates board, a .NET API that calls the Xe Currency Data API, and an in-memory alerts API with no UI. I explored it by hand first (running it, calling the API with curl, watching the browser's network and console) and only then chose what to automate.

Stack: Python, pytest, Playwright (UI and API) and Allure. Python is the language I know best, and Playwright for Python covers both browser and API testing.

Rules I follow:
- Test each behaviour at the lowest layer that can prove it. API tests are faster and more stable than UI tests, so alert logic goes there. UI tests (with mocked rates) cover only what the user sees.
- Never assert an exact live rate, because it changes all the time. Check the response structure and rules that are always true (for example, the rate is a positive number with at most 4 decimals).
- Known defects are written as `xfail(strict=True)` tests with a defect id. The suite stays green, and a test fails once its defect is fixed, so we remember to remove the mark.
- Keep the framework small and readable.

## 2. Environment notes

- .NET 10 SDK must be on `PATH`. Homebrew's cask installs .NET 11 and needs `sudo`, so I used Microsoft's `dotnet-install` script (into `~/.dotnet`).
- `npm install` in `frontend/` failed (npm 10.9.0, `edgesOut` error). `npm install --legacy-peer-deps` worked.
- I used Python 3.12. The tests start the backend and frontend themselves and stop them with `os.killpg`, which works on macOS and Linux, not on Windows.
- pytest prints one harmless deprecation warning, from the `pytest-playwright` plugin (`base_url` fixture), not from this project.

## 3. Exploratory findings

Evidence: **verified** = reproduced by running the app; **observed** = seen, but not fully confirmed; **read** = from reading the code only.

### Alerts API
| Id | Finding | Evidence | Test |
|----|---------|----------|------|
| A-1 | `threshold` is not validated: negative, zero and a huge value return 201. The README gives no valid range, so this is my judgement (rates are always positive) | verified | `known_defects` (xfail) |
| A-2 | A missing `threshold` is accepted and stored as `0`. The README does not cover this; I treat a silent default as a defect | verified | `known_defects` (xfail) |
| A-3 | The `Location` header points to `/api/alerts`, not to the created alert | verified | `known_defects` (xfail) |
| A-4 | `triggered` is false when the threshold equals the rate. Unclear if intended, so it is a question, not a defect | verified | `triggered` (records current behaviour) |

Not defects: `triggered` uses fixed stub rates and alerts are lost on restart (both stated in the README). Invalid pair, direction, type, body and ids return 400/404 as expected.

### Rates API
| Id | Finding | Evidence | Test |
|----|---------|----------|------|
| R-1 | A call takes about 1.2 s: three Xe calls run in sequence with `.Result` | verified time, read cause | none |
| R-2 | `asOf` was always midnight UTC (checked on a Friday and a Sunday), while the values changed during the Friday. It may be a daily date, not the real rate time. Needs confirmation | observed | none |
| R-3 | No handling for Xe errors (401, 429, timeout); likely a 500 | read | none |
| R-4 | Xe credentials are committed in `appsettings.json` | read | none |

### Frontend
| Id | Finding | Evidence | Test |
|----|---------|----------|------|
| UI-1 | A failed refresh shows nothing: old rates and time stay, and the console shows `Uncaught (in promise) TypeError: Failed to fetch` | verified | `rate_board_failures` (2 xfail) |
| UI-2 | No loading state; the button stays enabled during a refresh | verified | none |
| UI-3 | If the first load fails, all three cards stay on `...` and no message is shown | verified | `rate_board_failures` (xfail) |
| UI-4 | Repeated clicks queue requests: about +1 s each, 7.7 s after ten clicks. Cause unknown (backend blocking or Xe limits). Each click also costs three Xe calls | verified, cause unproven | none |

Minor (read): "Last updated" shows the browser clock, not `asOf`; the board always draws three cards, so a pair missing from the API response shows `...` with no message; Pinia is installed but unused; the existing Vitest test mostly checks its own mock.

There is no alert UI. That is an unfinished feature, not a defect.

## 4. Test plan

22 tests in `e2e/tests`: 16 pass and 6 are expected failures (xfail). Listed by risk, highest first:

| Area | File | Tests |
|------|------|-------|
| Alerts API: create, list, delete | `api/test_alerts_create_and_delete.py` | 3 |
| Alerts API: invalid requests are rejected and nothing is saved | `api/test_alerts_invalid_requests.py` | 5 |
| Alerts API: `triggered` flag | `api/test_alerts_triggered.py` | 3 |
| Alerts API: known defects A-1, A-2, A-3 | `api/test_alerts_known_defects.py` | 3 xfail |
| Rates API: structure and rules that are always true | `api/test_rates.py` | 2 |
| Rate board: rates, 4 decimals, refresh (mocked rates) | `ui/test_rate_board.py` | 3 |
| Rate board: failed refresh and failed first load | `ui/test_rate_board_failures.py` | 3 xfail |

How they work:
- API tests call the real backend. The two rates tests also call the real Xe API (three Xe calls per test), so they only check structure and rules. They are marked `live`, and CI leaves them out.
- UI tests mock `/api/rates`, so the rates are known and the failures can be created.
- Each test creates its own alerts and they are deleted afterwards.
- The xfail tests check the correct behaviour. In the Allure report they show as "skipped", with the reason (for example `XFAIL A-1: ...`).
- `ui/test_rate_board_failures.py` expects an error message with `role="alert"`. The app has none today, so this is my assumption of how a fix would look.

## 5. Deliberately not tested

- Visual/CSS, cross-browser (Chromium only) and mobile layout.
- Load and performance. The 1.2 s latency (R-1) and the queued clicks (UI-4) are reported as risks, not tested.
- Real Xe failures (401, 429, timeout): they would use the shared key's quota. The UI tests simulate failed requests with mocks instead.
- Alert persistence after restart (stated as intentional).
- Button state during a refresh (UI-2) and repeated clicks (UI-4): documented, no test.
- A pair missing from the rates response (partial data).
- The existing Vitest test: left untouched.

## 6. Next steps

- When alerts use real rates, test that `triggered` matches the rates shown on the board (mocking the rate source).
- Test the alert UI once it exists.
- Test Xe error handling in the backend once it exists (401, 429, timeout).
- Cover the gaps in section 5: partial rates data, button state during a refresh, and a load test for repeated refresh clicks.
- Run the CI workflow on GitHub and fix anything a Linux runner shows.
- Split the rates rules test by pair (parametrize). The controller repeats the same code for each pair, so one pair could break alone.

## 7. How to run

You need the .NET 10 SDK on `PATH`, Node.js 20+ and Python 3.12. The frontend needs its packages once:

```
cd frontend
npm install --legacy-peer-deps
```

Set up the tests (once):

```
cd e2e
python3 -m venv .venv
source .venv/bin/activate      # in every new terminal
pip install -r requirements.txt
playwright install chromium
cp .env.example .env           # optional: the defaults are the same URLs
```

Run them, from `e2e`, with the virtual environment active:

```
pytest                                  # all tests
pytest tests/api                        # API tests only
pytest tests/ui --headed --slowmo 500   # watch the browser
pytest -m "not live"                    # leave out the tests that call the real Xe API
pytest --runxfail                       # known defects run as normal tests, and fail
```

The tests start the backend (port 5180) and the frontend (port 5173) if they are not running, and stop only what they started. The URLs are read from `e2e/.env`.

CI: `.github/workflows/tests.yml` installs everything and runs `pytest -m "not live"` on every push and pull request, then uploads the Allure results. The `live` tests are left out because CI has no Xe key. I could not run the workflow on GitHub, because this project is delivered as a zip. Instead I ran the same steps on a clean copy of the files on my Mac (14 passed, 6 xfailed, 2 `live` tests left out) and checked that the YAML is valid. It has not run on a real GitHub (Linux) runner yet.

Allure report. The tests run without it, but to build the HTML report you need the Allure CLI (it is not in `requirements.txt`). It needs Java 8 or newer, with `JAVA_HOME` set. Install it once, with one of these:

| System | Command |
|--------|---------|
| macOS | `brew install allure` |
| Linux | `brew install allure`, or download the `.deb` or `.tgz` file from the Allure GitHub releases |
| Windows | `scoop install allure` |
| Any system with Node.js | `npm install -g allure-commandline` |

Check it with `allure --version`. I only ran the CLI on macOS (version 2.24.1). The install commands come from the Allure documentation and I did not run them.

Each test run writes its results to `e2e/reports/allure-results` and replaces the old ones. The report is built into `e2e/reports/allure-report`:

```
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report
```

## 8. AI usage

I used Claude Code (Claude Sonnet 5.5) in VS Code to explore the app, plan the work, and write the tests and these notes. We worked step by step: I decided what to test, reviewed every change and approved each commit.

Kept:
- Manual exploration before planning; defects tied to evidence.
- Starting the backend and frontend from `conftest.py`.
- One commit per step, with this file growing alongside.

Changed or rejected:
- Claude suggested TypeScript; I chose Python.
- Claude suggested skipping a page object; I asked for one.
- Claude suggested `@allure.step` in the page object; I use `with allure.step(...)` in tests, for meaningful steps only.
- Claude suggested about 45 tests; I cut it to about 25. The final suite has 22.
- I rejected Faker and random data; the test data is fixed.
- I removed a card-count check that could not catch missing data, because the page always draws three cards.

Claude's mistakes I caught:
- Claude said the cards keep showing the `...` placeholder after any failure. In the browser, a failed refresh keeps the old rates instead.
