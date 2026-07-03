"""Shared pytest fixtures: env resolution, API client, authenticated page, seeded data.

This is the heart of the sample — setup lives in fixtures with deliberately
chosen scopes (session vs function) instead of setup/teardown methods.
"""
from pathlib import Path
import os

import pytest

from pages.login_page import LoginPage
from utils.api_client import ApiClient
from utils.data_factory import build_order

ROOT = Path(__file__).parent

# Sensible defaults so the suite runs against the public SUT with zero config.
_DEFAULTS = {
    "BASE_URL": "https://www.saucedemo.com",
    "TEST_USER_USERNAME": "standard_user",
    "TEST_USER_PASSWORD": "secret_sauce",
    "HEADLESS": "true",
}

_CONFIG_KEYS = ("BASE_URL", "ENV", "TEST_USER_USERNAME", "TEST_USER_PASSWORD", "HEADLESS")


def _load_env_file(path: Path) -> dict:
    """Minimal .env parser (KEY=VALUE, # comments, optional quotes)."""
    values: dict = {}
    if not path.exists():
        return values
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


@pytest.fixture(scope="session")
def test_config() -> dict:
    """Resolve config with precedence: os.environ > env/<ENV>.env > .env > defaults."""
    values = dict(_DEFAULTS)
    values.update(_load_env_file(ROOT / ".env"))

    env_name = os.environ.get("ENV") or values.get("ENV")
    if env_name:
        values["ENV"] = env_name
        values.update(_load_env_file(ROOT / "env" / f"{env_name}.env"))

    # Real environment variables win — but only when non-empty (unset CI secrets
    # arrive as "" and must not clobber the defaults above).
    for key in _CONFIG_KEYS:
        if os.environ.get(key):
            values[key] = os.environ[key]
    return values


@pytest.fixture(scope="session")
def base_url(test_config: dict) -> str:
    """Override pytest-base-url's fixture so BASE_URL from the environment wins."""
    return test_config["BASE_URL"]


@pytest.fixture(scope="session")
def standard_credentials(test_config: dict) -> dict:
    return {
        "username": test_config["TEST_USER_USERNAME"],
        "password": test_config["TEST_USER_PASSWORD"],
    }


@pytest.fixture(scope="session", autouse=True)
def _configure_test_id_attribute(playwright):
    """Sauce Demo tags elements with data-test, so get_by_test_id() targets it."""
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict, test_config: dict) -> dict:
    """Honour HEADLESS=false for headed local runs; otherwise respect --headed/default."""
    args = dict(browser_type_launch_args)
    if str(test_config.get("HEADLESS", "")).lower() == "false":
        args["headless"] = False
    return args


@pytest.fixture(scope="session")
def api_client(playwright, test_config: dict) -> ApiClient:
    """Session-scoped API client for pre-test data setup (stateless — session scope is safe)."""
    request_context = playwright.request.new_context(base_url=test_config["BASE_URL"])
    client = ApiClient(request_context, test_config["BASE_URL"])
    yield client
    request_context.dispose()


@pytest.fixture
def authenticated_page(page, base_url: str, standard_credentials: dict):
    """Start each test from a known logged-in state without repeating UI login steps.

    Function-scoped because it depends on the plugin's function-scoped `page`
    fixture — mismatching scopes would raise ScopeMismatch.
    """
    login = LoginPage(page)
    login.navigate(base_url)
    login.login(standard_credentials["username"], standard_credentials["password"])
    page.wait_for_url("**/inventory.html")
    return page


@pytest.fixture
def seeded_order(api_client: ApiClient) -> dict:
    """Seed order preconditions via the API client instead of clicking through the UI.

    Sauce Demo is a client-side demo with no writable backend, so we verify the
    app is reachable and hand the test a per-worker-unique order to drive.
    """
    api_client.health_check()
    return build_order()
