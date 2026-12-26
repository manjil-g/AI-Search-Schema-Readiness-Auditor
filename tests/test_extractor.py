# library imports
from decimal import Decimal

# imports
from extractor import extract_prices


# test cases
def test_price():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>£48</p>
    <button>Add to basket</button>
    """
    assert extract_prices(url, html) == [48]


def test_price_with_pence():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>£48.99</p>
    <button>Add to basket</button>
    """
    assert extract_prices(url, html) == [Decimal("48.99")]


def test_price_with_comma():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>£1,250</p>
    <button>Add to basket</button>
    """
    assert extract_prices(url, html) == [Decimal("1250")]


def test_price_without_comma():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>£1250.99</p>
    <button>Add to basket</button>
    """
    assert extract_prices(url, html) == [Decimal("1250.99")]


def test_ignores_numbers_without_currency():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>Width 40.50cm</p>
    <p>Price: £48</p>
    <button>Add to basket</button>
    """
    assert extract_prices(url, html) == [48]


def test_multiple_prices():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>£48</p>
    <button>Add to basket</button>
    <section>
    <h2>Complete the look</h2>
    <div class="card"><h3>Linen Shade</h3><span>£12</span><button>Add</button></div>
    <div class="card"><h3>LED Bulb</h3><span>£6</span><button>Add</button></div>
    <div class="card"><h3>Wall Hook</h3><span>£9</span><button>Add</button></div>
    <div class="card"><h3>Cable Tidy</h3><span>£5</span><button>Add</button></div>
    </section>
    """
    assert extract_prices(url, html) == [48, 12, 6, 9, 5]


def test_no_prices():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <p>Price not available</p>
    <button>Add to basket</button>
    """
    assert extract_prices(url, html) == []