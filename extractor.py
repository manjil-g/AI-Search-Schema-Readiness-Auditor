import json
import re
from decimal import Decimal
from bs4 import BeautifulSoup, NavigableString

HEADINGS = ["h1", "h2", "h3", "h4", "h5", "h6"]
JSON_LD = re.compile(r"\s*application/ld\+json\s*(;|$)", re.IGNORECASE)


def extract_prices(url, html):
    pattern = r'£\s*(\d+(?:,\d{3})*(?:\.\d+)?)'
    matches = re.findall(pattern, html)
    return [Decimal(raw.replace(',', '')) for raw in matches]


def first_headings(soup):
    """Note the first heading inside each element, so every price doesn't search the page again."""
    first = {}
    for heading in soup.find_all(HEADINGS):
        for container in heading.parents:
            first.setdefault(id(container), heading)
    return first


def nearest_heading(node, first):
    """Walk outwards from a piece of text to the first heading that could describe it.

    In each container, prefer the heading just before the text. Otherwise take the container's first one.
    This is the closest heading, which isn't proof that the text belongs to it.
    """
    for container in node.parents:
        heading = None
        if container.name in HEADINGS:
            heading = container
        elif id(container) in first:
            heading = node.find_previous_sibling(HEADINGS) or first[id(container)]
        if heading:
            return {"level": int(heading.name[1]), "text": heading.get_text(" ", strip=True)}
        node = container
    return None


def element_path(tag):
    """List the elements from the top of the page down to this one, such as "main > div.card > p"."""
    tags = [tag, *tag.parents][:-1]  # The last parent is the document itself.
    return " > ".join(".".join([t.name, *t.get("class", [])]) for t in reversed(tags))


def extract_price_evidence(url, html):
    soup = BeautifulSoup(html, "html.parser")
    headings = first_headings(soup)
    evidence = []

    for found in soup.find_all(string=re.compile("£")):
        # Comments, scripts, styles and templates each have their own string type.
        if type(found) is not NavigableString:
            continue

        parent = found.parent
        parent_text = parent.get_text(" ", strip=True)

        for price in extract_prices(url, found):
            evidence.append({
                "price": price,
                "currency": "GBP",
                "text": parent_text,
                "heading": nearest_heading(found, headings),
                "path": element_path(parent),
            })

    return evidence


def reject_constant(name):
    """Python reads NaN and Infinity, but they aren't valid JSON."""
    raise ValueError(f"{name} is not valid JSON")


def extract_json_ld(url, html):
    """Read each JSON-LD block by itself, so a broken one doesn't hide the others.

    An empty list means the page has none. A block that can't be read has an error and no data.
    """
    soup = BeautifulSoup(html, "html.parser")
    blocks = []

    for number, script in enumerate(soup.find_all("script", type=JSON_LD), start=1):
        data, error = None, None
        try:
            # Decimal keeps a price such as 48.10 exactly as written.
            data = json.loads(script.string or "", parse_float=Decimal, parse_constant=reject_constant)
        except (ValueError, ArithmeticError, RecursionError) as problem:
            # Decimal's own message is only a list of its error types.
            error = "A number is too large to read" if isinstance(problem, ArithmeticError) else str(problem)
        blocks.append({"block": number, "data": data, "error": error})

    return blocks
