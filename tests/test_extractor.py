# library imports
from decimal import Decimal

# imports
from extractor import extract_price


# test cases
def test_price():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>£48</p>
    <button>Add to basket</button>
    """
    assert extract_price(url, html) == 48


def test_price_with_pence():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>£48.99</p>
    <button>Add to basket</button>
    """
    assert extract_price(url, html) == Decimal("48.99")


def test_price_with_comma():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>£1,250</p>
    <button>Add to basket</button>
    """
    assert extract_price(url, html) == Decimal("1250")


def test_price_without_comma():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>£1250.99</p>
    <button>Add to basket</button>
    """
    assert extract_price(url, html) == Decimal("1250.99")


def test_ignores_numbers_without_currency():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>Width 40.50cm</p>
    <p>Price: £48</p>
    <button>Add to basket</button>
    """
    assert extract_price(url, html) == 48