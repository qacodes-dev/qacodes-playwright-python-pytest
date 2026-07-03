"""Product sort / filter behaviour — smoke suite."""
import pytest
from playwright.sync_api import expect

from pages.product_page import ProductPage


@pytest.mark.smoke
def test_sort_price_low_to_high(authenticated_page) -> None:
    products = ProductPage(authenticated_page)
    products.sort_by("lohi")

    prices = products.item_prices()
    assert prices == sorted(prices)


@pytest.mark.smoke
def test_sort_name_z_to_a(authenticated_page) -> None:
    products = ProductPage(authenticated_page)
    products.sort_by("za")

    names = products.item_names()
    assert names == sorted(names, reverse=True)


@pytest.mark.smoke
def test_inventory_lists_all_products(authenticated_page) -> None:
    products = ProductPage(authenticated_page)
    expect(authenticated_page.locator(".inventory_item")).to_have_count(6)
