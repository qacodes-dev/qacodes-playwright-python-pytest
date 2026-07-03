"""Page Object for the Sauce Demo multi-step checkout flow.

Steps: cart -> address (information) -> payment (overview) -> confirmation.
Owns locators and single actions only — no assertions here.
"""
from playwright.sync_api import Locator, Page


class CheckoutPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.checkout_button = page.get_by_test_id("checkout")
        self.first_name_input = page.get_by_test_id("firstName")
        self.last_name_input = page.get_by_test_id("lastName")
        self.postal_code_input = page.get_by_test_id("postalCode")
        self.continue_button = page.get_by_test_id("continue")
        self.finish_button = page.get_by_test_id("finish")
        # Exposed for the test to assert on with expect().
        self.complete_header: Locator = page.locator(".complete-header")

    def checkout(self) -> None:
        """From the cart page, start the checkout flow."""
        self.checkout_button.click()

    def fill_information(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.first_name_input.fill(first_name)
        self.last_name_input.fill(last_name)
        self.postal_code_input.fill(postal_code)
        self.continue_button.click()

    def finish(self) -> None:
        """Confirm payment / place the order from the overview step."""
        self.finish_button.click()
