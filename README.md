# qacodes-playwright-python-pytest

[![CI](https://github.com/qacodes-dev/qacodes-playwright-python-pytest/actions/workflows/ci.yml/badge.svg)](https://github.com/qacodes-dev/qacodes-playwright-python-pytest/actions/workflows/ci.yml)

A production-style end-to-end suite built with **Playwright's Python bindings driven entirely through pytest** — the plugin-based [`pytest-playwright`](https://playwright.dev/python/docs/test-runners) model, **not** Playwright's own JavaScript runner.

It runs against the public [Sauce Demo](https://www.saucedemo.com) e-commerce app and shows the idiomatic pytest workflow end to end: the built-in `page`/`browser` fixtures, custom `conftest.py` fixtures for authenticated state and API-seeded data, markers (`smoke`, `regression`) for selective runs, `@pytest.mark.parametrize` for data-driven cases, parallel execution with `pytest-xdist`, and both `pytest-html` and Allure reports.

The takeaway is idiomatic pytest: **fixtures over setup/teardown, markers over duplicated suites, page fixtures over per-test browser boilerplate** — a framework you could hand to a colleague.

> Part of the [qa.codes Project Samples](https://qa.codes/practice/project-samples/playwright-python-pytest).

## Tech stack

- **Language:** Python 3.10+ (CI pins 3.11)
- **Framework:** Playwright + pytest (via the `pytest-playwright` plugin)
- **Runner:** pytest
- **Parallelism:** `pytest-xdist`
- **Reporting:** `pytest-html` and Allure (`allure-pytest`)
- **CI:** GitHub Actions
- **Package manager:** pip

## Prerequisites

- Python 3.10 or newer
- pip
- (Optional, for the interactive Allure report) the [Allure CLI](https://allurereport.org/docs/install/)

## Install

1. Clone: `git clone https://github.com/qacodes-dev/qacodes-playwright-python-pytest.git && cd qacodes-playwright-python-pytest`
2. Create a virtual environment: `python -m venv .venv`
3. Activate it: `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
4. Install dependencies: `pip install -r requirements.txt` (includes `pytest-playwright`, `pytest-xdist`, `pytest-html`, `allure-pytest`)
5. Install Playwright browsers: `playwright install --with-deps`
6. Copy environment config: `cp .env.example .env` and set `BASE_URL`
7. Verify setup: `pytest --collect-only`

## Run commands

| What | Command |
| --- | --- |
| Run the full suite (headless) | `pytest` |
| Run only smoke tests | `pytest -m smoke` |
| Run in headed mode | `pytest --headed` |
| Run against a specific browser | `pytest --browser firefox` (accepts `chromium`, `firefox`, `webkit`; repeatable) |
| Run in parallel across CPU cores | `pytest -n auto` |
| Run a single parametrized case | `pytest tests/test_login.py -k invalid_password` |
| Run a specific test file | `pytest tests/test_checkout.py` |
| Generate a pytest-html report | `pytest --html=reports/report.html --self-contained-html` |
| Generate Allure results, then open | `pytest --alluredir=reports/allure-results && allure serve reports/allure-results` |

`pytest` alone runs headless Chromium using the defaults from `pytest.ini`. Make sure the virtualenv is active first (`source .venv/bin/activate`; Windows: `.venv\Scripts\activate`).

Because `addopts` in `pytest.ini` supplies the base URL, browser, tracing, and retry flags, the bare `pytest` command expands to:

```bash
pytest --base-url=https://www.saucedemo.com --browser=chromium \
  --tracing=retain-on-failure --screenshot=only-on-failure --video=retain-on-failure \
  --output=reports/test-results --reruns=1 --reruns-delay=1 -ra
```

You never need to type that out — it's what you get from `pytest` — but it shows what the short command actually does. Any flag in the run-commands table above (e.g. `-m smoke`, `-n auto`, `--headed`) is simply appended to it.

## Environment config

Copy `.env.example` to `.env` and adjust. `.env` and any `env/<ENV>.env` are gitignored.

| Variable | Required | Example | Purpose |
| --- | --- | --- | --- |
| `BASE_URL` | yes | `https://www.saucedemo.com` | Root URL of the app under test; read by the `base_url` fixture |
| `ENV` | no | `staging` | Target environment name; selects which `env/<ENV>.env` file to load |
| `TEST_USER_USERNAME` | yes | `standard_user` | Username for the standard test account |
| `TEST_USER_PASSWORD` | yes | `secret_sauce` | Password for the standard test account |
| `HEADLESS` | no | `true` | Set to `false` to force headed runs locally without passing `--headed` |

Config precedence is `os.environ` > `env/<ENV>.env` > `.env` > built-in defaults, so the suite runs against Sauce Demo with zero configuration.

## Folder structure

```
pytest.ini                    Registered markers, addopts (base URL, tracing), plugin defaults
requirements.txt              Pinned deps: pytest-playwright, pytest-xdist, pytest-html, allure-pytest
.env.example                  Template for environment variables — copy to .env
.gitignore                    Python + Playwright + reports/ + .env
conftest.py                   Shared fixtures: authenticated page, API client, seeded data, env resolution
tests/                        All test_*.py modules — one file per user journey
  test_login.py               Login flow with @pytest.mark.parametrize over credential sets
  test_checkout.py            Add-to-cart and checkout flow, marked @pytest.mark.regression
  test_product_filters.py     Product sort and filter behaviour, marked @pytest.mark.smoke
pages/                        Page Object Model classes
  login_page.py               Locators and actions for the login page
  product_page.py             Product listing interactions: sort, filter, add to cart
  checkout_page.py            Multi-step checkout: cart → address → payment → confirmation
utils/                        Shared helpers not tied to any page
  api_client.py               Thin Playwright APIRequestContext wrapper for pre-test data setup
  data_factory.py             Builds valid user and order dicts for test data
reports/                      Generated pytest-html and Allure output (gitignored)
README.md
LICENSE                       MIT, holder "qa.codes"
.github/workflows/ci.yml
```

### Architecture

Page Object Model with `conftest.py` fixtures:

- **`tests/`** hold only user-journey steps and assertions. Assertions use Playwright's `expect()` polling assertions — never `time.sleep()`.
- **`pages/`** own locators and single page-level actions. No assertions live in page objects. Locators prefer role-based selectors (`get_by_role`, `get_by_placeholder`, `get_by_test_id`).
- **`conftest.py`** holds shared setup as fixtures with deliberately chosen scopes: a session-scoped `api_client` (stateless, so session scope is safe) and a function-scoped `authenticated_page` (it depends on the plugin's function-scoped `page` fixture — mismatching scopes would raise `ScopeMismatch`).
- **`utils/`** hold API helpers and data factories. `data_factory` appends a timestamp (and PID) to emails so parallel `xdist` workers never collide.
- **`pytest.ini`** declares markers and `addopts` so the command line stays short.

## Reporting

- **pytest-html** — self-contained HTML: `pytest --html=reports/report.html --self-contained-html`
- **Allure** — raw results then an interactive report with history/trends: `pytest --alluredir=reports/allure-results && allure serve reports/allure-results`
- On failure the suite retains a Playwright **trace, screenshot, and video** (configured via `--tracing`/`--screenshot`/`--video` in `pytest.ini`, written under `reports/test-results/`).
- CI uploads the entire `reports/` directory as an artifact so failures are debuggable without a local environment.

## Continuous integration

`.github/workflows/ci.yml` runs on every `push` and `pull_request`:

- `actions/setup-python@v5` pinned to Python 3.11 with pip caching
- `pip install -r requirements.txt`
- `playwright install --with-deps chromium` (Chromium only, for speed)
- `pytest -n auto -m 'smoke or regression' --html=reports/report.html --alluredir=reports/allure-results`
- Uploads `reports/` with `actions/upload-artifact@v4` using `if: always()` so reports are published even on failure

Pass `BASE_URL`, `TEST_USER_USERNAME`, and `TEST_USER_PASSWORD` as repository secrets to point CI at a different environment; without them the workflow falls back to the public Sauce Demo defaults.

## License

[MIT](LICENSE) © qa.codes

---

Part of the qa.codes Project Samples → **https://qa.codes/practice/project-samples/playwright-python-pytest**
