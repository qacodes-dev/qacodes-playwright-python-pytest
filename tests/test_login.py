"""Login flow — data-driven with @pytest.mark.parametrize over credential sets.

Readable ids per variant let `pytest -k invalid_password` target one case.
"""
import re

import pytest
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage

LOGIN_CASES = [
    pytest.param("standard_user", "secret_sauce", None, id="valid_standard_user"),
    pytest.param(
        "standard_user",
        "wrong_password",
        "Username and password do not match",
        id="invalid_password",
    ),
    pytest.param(
        "locked_out_user",
        "secret_sauce",
        "Sorry, this user has been locked out",
        id="locked_out_user",
    ),
]


@pytest.mark.parametrize("username, password, expected_error", LOGIN_CASES)
def test_login(page: Page, base_url: str, username, password, expected_error) -> None:
    login = LoginPage(page)
    login.navigate(base_url)
    login.login(username, password)

    if expected_error is None:
        expect(page).to_have_url(re.compile(r".*inventory\.html"))
    else:
        expect(login.error_banner).to_contain_text(expected_error)
