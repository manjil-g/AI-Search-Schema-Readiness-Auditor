# library imports
import re
from decimal import Decimal


def extract_price(url, html):
    pattern = r'£\s*(\d+(?:,\d{3})*(?:\.\d+)?)'

    match = re.search(pattern, html)
    if match:
        # Grab whichever group matched (group 1 has £, group 2 has no £)
        raw_price = match.group(1)
        clean_price = raw_price.replace(',', '')
        return Decimal(clean_price)

    return None