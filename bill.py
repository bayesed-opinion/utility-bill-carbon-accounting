"""Read the fuel and the quantity from the text of a bill."""

import re

NUMBER = r"(\d{1,3}(?:,\d{2,3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?![\d,]*\d)"
KEYWORDS = {
    "electricity": r"\b(?:electricity|kwh|energy charges|power distribution)\b",
    "diesel": r"\b(?:diesel|hsd)\b",
    "petrol": r"\b(?:petrol|gasoline|motor spirit)\b",
}
UNITS = {
    "electricity": r"(?:kwh|units?)",
    "diesel": r"(?:litres?|liters?|ltrs?|l)",
    "petrol": r"(?:litres?|liters?|ltrs?|l)",
}
LABELS = {
    "electricity": r"\b(?:units|consumption|kwh)\b",
    "diesel": r"\b(?:quantity|qty|volume|litres?|liters?|ltrs?)\b",
    "petrol": r"\b(?:quantity|qty|volume|litres?|liters?|ltrs?)\b",
}
PRICE = re.compile(r"\b(?:rate|price|tariff|per|charges?|amount)\b|/", re.IGNORECASE)


def find_fuel(text):
    """The fuel named on the bill, or None if there is no match or more than one."""
    found = [fuel for fuel, pattern in KEYWORDS.items() if re.search(pattern, text, re.IGNORECASE)]
    return found[0] if len(found) == 1 else None


def find_quantity(text, fuel):
    """The amount used, or None. A labelled number wins over a number followed by a unit."""
    lines = [line for line in text.splitlines() if not PRICE.search(line)]
    patterns = [
        rf"{LABELS[fuel]}[^\d\n]{{0,25}}{NUMBER}",
        rf"(?<![\d.,]){NUMBER}\s*{UNITS[fuel]}\b",
    ]
    for pattern in patterns:
        for line in lines:
            if match := re.search(pattern, line, re.IGNORECASE):
                return parse_number(match.group(1))
    return None


def parse_number(text):
    """A number above zero, with or without thousands separators. Otherwise None."""
    text = text.strip()
    if not re.fullmatch(NUMBER, text):
        return None
    return float(text.replace(",", "")) or None
