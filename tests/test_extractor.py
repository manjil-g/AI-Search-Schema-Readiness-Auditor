# library imports
from decimal import Decimal

import pytest

# imports
from extractor import extract_json_ld, extract_prices, extract_price_evidence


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


def test_price_evidence_keeps_surrounding_text():
    url = "https://example.com/products/arc-lamp"
    html = """
    <p>Free delivery over £50</p>
    <h1>Arc Lamp</h1>
    <p>£48</p>
    """
    expected_evidence = [
        {"price": Decimal("50"), "currency": "GBP", "text": "Free delivery over £50",
         "heading": {"level": 1, "text": "Arc Lamp"}, "path": "p"},
        {"price": Decimal("48"), "currency": "GBP", "text": "£48",
         "heading": {"level": 1, "text": "Arc Lamp"}, "path": "p"},
    ]
    assert extract_price_evidence(url, html) == expected_evidence


def test_sale_prices_are_not_repeated():
    url = "https://example.com"
    html = "<p><s>£60</s> £48</p>"
    expected_evidence = [
        {"price": Decimal("60"), "currency": "GBP", "text": "£60", "heading": None, "path": "p > s"},
        {"price": Decimal("48"), "currency": "GBP", "text": "£60 £48", "heading": None, "path": "p"},
    ]
    assert extract_price_evidence(url, html) == expected_evidence


def test_price_is_not_joined_to_other_text():
    url = "https://example.com"
    html = "<p>£48<span>2 left</span></p>"
    expected_evidence = [
        {"price": Decimal("48"), "currency": "GBP", "text": "£48 2 left", "heading": None, "path": "p"},
    ]
    assert extract_price_evidence(url, html) == expected_evidence


def test_same_price_twice_is_kept():
    url = "https://example.com"
    html = "<p>£48</p><p>£48</p>"
    expected_evidence = [
        {"price": Decimal("48"), "currency": "GBP", "text": "£48", "heading": None, "path": "p"},
        {"price": Decimal("48"), "currency": "GBP", "text": "£48", "heading": None, "path": "p"},
    ]
    assert extract_price_evidence(url, html) == expected_evidence


def test_a_recommendation_is_not_mistaken_for_the_main_product():
    url = "https://example.com/products/arc-lamp"
    html = """
    <main>
      <h1>Arc Lamp</h1>
      <p>£48</p>
      <button>Add to basket</button>
      <section>
        <h2>Complete the look</h2>
        <div class="card"><h3>Linen Shade</h3><p>£12</p><button>Add to basket</button></div>
      </section>
    </main>
    """
    lamp, shade = extract_price_evidence(url, html)
    assert lamp["heading"] == {"level": 1, "text": "Arc Lamp"}
    assert lamp["path"] == "main > p"
    assert shade["heading"] == {"level": 3, "text": "Linen Shade"}
    assert shade["path"] == "main > section > div.card > p"


def test_main_price_after_the_recommendations_keeps_its_heading():
    url = "https://example.com/products/arc-lamp"
    html = """
    <main>
      <h1>Arc Lamp</h1>
      <section><h2>Complete the look</h2><p>£12</p></section>
      <p>£48</p>
    </main>
    """
    shade, lamp = extract_price_evidence(url, html)
    assert shade["heading"] == {"level": 2, "text": "Complete the look"}
    assert lamp["heading"] == {"level": 1, "text": "Arc Lamp"}


def test_heading_can_be_wrapped_or_come_after_the_price():
    url = "https://example.com/products/arc-lamp"
    html = """
    <main>
      <div class="title"><h1>Arc Lamp</h1></div>
      <div class="price">£48</div>
      <div class="card">£12<h3>Linen Shade</h3></div>
    </main>
    """
    lamp, shade = extract_price_evidence(url, html)
    assert lamp["heading"] == {"level": 1, "text": "Arc Lamp"}
    assert shade["heading"] == {"level": 3, "text": "Linen Shade"}


def test_each_price_in_an_article_uses_the_heading_above_it():
    url = "https://example.com/blog/best-lamps"
    html = """
    <article>
      <h1>Best lamps</h1>
      <h2>Arc Lamp</h2><p>Ours cost £48.</p>
      <h2>Globe Lamps from £20</h2><p>We paid £25.</p>
    </article>
    """
    headings = [item["heading"]["text"] for item in extract_price_evidence(url, html)]
    assert headings == ["Arc Lamp", "Globe Lamps from £20", "Globe Lamps from £20"]


def test_path_separates_a_card_that_has_no_heading():
    """Both prices get the lamp's heading here, so only the path shows the second is in a card."""
    url = "https://example.com/products/arc-lamp"
    html = """
    <main>
      <h1>Arc Lamp</h1>
      <p>£48</p>
      <div class="card"><a href="/shade">Linen Shade</a><p>£12</p></div>
    </main>
    """
    lamp, shade = extract_price_evidence(url, html)
    assert lamp["heading"] == shade["heading"] == {"level": 1, "text": "Arc Lamp"}
    assert lamp["path"] == "main > p"
    assert shade["path"] == "main > div.card > p"


def test_prices_nobody_can_see_are_left_out():
    url = "https://example.com/products/arc-lamp"
    html = """
    <style>.price::before { content: "£1" }</style>
    <h1>Arc Lamp</h1>
    <!-- <p>£99</p> -->
    <template><p>£60</p></template>
    <script>const was = "£70"</script>
    <script type="application/ld+json">{"@type": "Product", "description": "Was £80"}</script>
    <p>£48</p>
    """
    assert [item["price"] for item in extract_price_evidence(url, html)] == [48]


def test_page_and_structured_data_prices_stay_separate():
    """The example from the README. Finding the mismatch is a later step's job."""
    url = "https://example.com/shop/cards/limited-print"
    html = """
    <script type="application/ld+json">
    {"@type": "Product", "offers": {"price": "210.00", "priceCurrency": "GBP"}}
    </script>
    <h1>Limited Print</h1>
    <p>£185</p>
    """
    [visible] = extract_price_evidence(url, html)
    [block] = extract_json_ld(url, html)
    assert visible["price"] == Decimal("185")
    assert block["data"]["offers"] == {"price": "210.00", "priceCurrency": "GBP"}


def test_a_page_without_json_ld_has_no_blocks():
    url = "https://example.com/products/arc-lamp"
    html = """
    <h1>Arc Lamp</h1>
    <script>{"@type": "Product"}</script>
    <script type="application/json">{"@type": "Product"}</script>
    """
    assert extract_json_ld(url, html) == []


def test_a_broken_json_ld_block_keeps_its_valid_neighbours():
    url = "https://example.com/products/arc-lamp"
    html = """
    <script type="application/ld+json">{"@type": "Product", "name": "Arc Lamp"}</script>
    <script type="application/ld+json">{"@type": "Offer", "price": "48.00",}</script>
    <script type="application/ld+json">[{"@type": "BreadcrumbList"}]</script>
    """
    first, broken, last = extract_json_ld(url, html)
    assert first == {"block": 1, "data": {"@type": "Product", "name": "Arc Lamp"}, "error": None}
    assert broken["block"] == 2
    assert broken["data"] is None
    assert "line 1 column" in broken["error"]
    assert last == {"block": 3, "data": [{"@type": "BreadcrumbList"}], "error": None}


def test_an_empty_json_ld_block_is_an_error_not_a_missing_one():
    url = "https://example.com/products/arc-lamp"
    [block] = extract_json_ld(url, '<script type="application/ld+json"></script>')
    assert block["data"] is None
    assert block["error"]


@pytest.mark.parametrize(
    "content",
    [
        "[" * 200_000,
        '{"price": 1e999999999999999999999}',
        '{"price": ' + "9" * 5000 + "}",
        '{"price": NaN}',  # Python reads this, but it isn't valid JSON.
    ],
    ids=["nested too deeply", "huge exponent", "huge number", "not a number"],
)
def test_hostile_json_ld_is_an_error_not_a_crash(content):
    html = f"""
    <script type="application/ld+json">{content}</script>
    <script type="application/ld+json">{{"@type": "Product"}}</script>
    """
    broken, valid = extract_json_ld("https://example.com", html)
    assert broken["data"] is None
    assert broken["error"]
    assert valid["data"] == {"@type": "Product"}


def test_json_ld_prices_keep_their_exact_value():
    url = "https://example.com/products/arc-lamp"
    [block] = extract_json_ld(url, '<script type="application/ld+json">{"price": 48.10}</script>')
    assert str(block["data"]["price"]) == "48.10"


def test_json_ld_type_can_have_capitals_and_a_charset():
    url = "https://example.com/products/arc-lamp"
    html = '<script type="Application/LD+JSON; charset=utf-8">{"@type": "Product"}</script>'
    assert extract_json_ld(url, html)[0]["data"] == {"@type": "Product"}
