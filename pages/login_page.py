"""Page Object for the Sauce Demo login page.

Owns locators and single page-level actions only — no assertions live here.
"""
from playwright.sync_api import Locator, Page


class LoginPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.username_input = page.get_by_placeholder("Username")
        self.password_input = page.get_by_placeholder("Password")
        self.login_button = page.get_by_role("button", name="Login")
        # Exposed so tests can assert against the banner with expect().
        self.error_banner: Locator = page.get_by_test_id("error")

    def navigate(self, base_url: str) -> None:
        self.page.goto(base_url)

    def login(self, username: str, password: str) -> None:
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()
