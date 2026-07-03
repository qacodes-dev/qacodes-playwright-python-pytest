"""Add-to-cart and full checkout journey — regression suite."""
import pytest
from playwright.sync_api import expect

from pages.checkout_page import CheckoutPage
from pages.product_page import ProductPage


@pytest.mark.regression
def test_add_to_cart_updates_badge(authenticated_page) -> None:
    products = ProductPage(authenticated_page)
    products.add_item_to_cart("sauce-labs-backpack")

    expect(products.cart_badge).to_have_text("1")


@pytest.mark.regression
def test_checkout_completes(authenticated_page, seeded_order: dict) -> None:
    products = ProductPage(authenticated_page)
    for item in seeded_order["items"]:
        products.add_item_to_cart(item)
    products.open_cart()

    checkout = CheckoutPage(authenticated_page)
    checkout.checkout()
    checkout.fill_information(
        seeded_order["first_name"],
        seeded_order["last_name"],
        seeded_order["postal_code"],
    )
    checkout.finish()

    expect(checkout.complete_header).to_have_text("Thank you for your order!")
