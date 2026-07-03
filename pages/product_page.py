"""Page Object for the Sauce Demo inventory / product listing page.

Owns sort, add/remove to cart, and open-cart actions. No assertions here.
"""
from __future__ import annotations

from playwright.sync_api import Locator, Page


class ProductPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.sort_dropdown = page.get_by_test_id("product-sort-container")
        self.cart_badge: Locator = page.locator(".shopping_cart_badge")
        self.cart_link = page.locator(".shopping_cart_link")
        self._item_names = page.locator(".inventory_item_name")
        self._item_prices = page.locator(".inventory_item_price")

    def sort_by(self, value: str) -> None:
        """value is one of: az, za, lohi, hilo."""
        self.sort_dropdown.select_option(value)

    def add_item_to_cart(self, item_id: str) -> None:
        self.page.get_by_test_id(f"add-to-cart-{item_id}").click()

    def remove_item_from_cart(self, item_id: str) -> None:
        self.page.get_by_test_id(f"remove-{item_id}").click()

    def open_cart(self) -> None:
        self.cart_link.click()

    def item_names(self) -> list[str]:
        return self._item_names.all_inner_texts()

    def item_prices(self) -> list[float]:
        return [float(text.replace("$", "")) for text in self._item_prices.all_inner_texts()]
