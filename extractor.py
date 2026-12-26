# library imports
import re
from decimal import Decimal


def extract_prices(url, html):
    pattern = r'£\s*(\d+(?:,\d{3})*(?:\.\d+)?)'

    matches = re.findall(pattern, html)
    if matches:
        prices = []
        for raw_price in matches:
            clean_price = raw_price.replace(',', '')
            prices.append(Decimal(clean_price))
        return prices

    return []