import re

def extract_price(url, html):
    match = re.search(r'£(\d+)', html)
    if match:
        return int(match.group(1))
    return None