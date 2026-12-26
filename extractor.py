import re
from decimal import Decimal
from bs4 import BeautifulSoup


def extract_prices(url, html):
    pattern = r'£\s*(\d+(?:,\d{3})*(?:\.\d+)?)'
    matches = re.findall(pattern, html)
    return [Decimal(raw.replace(',', '')) for raw in matches]


def extract_price_evidence(url, html):
    soup = BeautifulSoup(html, "html.parser")
    evidence = []

    for found in soup.find_all(string=re.compile("£")):
        parent = found.parent
        parent_text = parent.get_text(" ", strip=True)

        for price in extract_prices(url, found):
            evidence.append({
                "price": price,
                "currency": "GBP",
                "text": parent_text,
            })

    return evidence
