"""Turn dollar amounts and dates in free text into plain values so they can be compared."""
import re
from datetime import date

MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}

_MONTH_NAME = r"(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
SLASH_DATE = re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4}|\d{2})(?![\d/])")
ISO_DATE = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)")
NAME_DATE = re.compile(_MONTH_NAME + r"\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})", re.I)
DAY_NAME_DATE = re.compile(r"(?<!\d)(\d{1,2})\s+" + _MONTH_NAME + r"\.?,?\s+(\d{4})", re.I)
MONEY = re.compile(r"\$\s?(\d{1,3}(?:,\d{3})+|\d+)(\.\d{1,2})?(\s?(?:[kK]\b|[mM]illion\b))?")
PLAIN_NUMBER = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?![\w])")


def _make(y, m, d):
    try:
        return date(y, m, d).isoformat()
    except ValueError:
        return None


def extract_dates(text):
    """All full dates (with a year) in text, as ISO strings 'YYYY-MM-DD'. Dates with no year are ignored."""
    found = set()
    for m in SLASH_DATE.finditer(text):
        y = int(m.group(3))
        y = y + 2000 if y < 100 else y
        found.add(_make(y, int(m.group(1)), int(m.group(2))))
    for m in ISO_DATE.finditer(text):
        found.add(_make(int(m.group(1)), int(m.group(2)), int(m.group(3))))
    for m in NAME_DATE.finditer(text):
        found.add(_make(int(m.group(3)), MONTHS[m.group(1)[:3].lower()], int(m.group(2))))
    for m in DAY_NAME_DATE.finditer(text):
        found.add(_make(int(m.group(3)), MONTHS[m.group(2)[:3].lower()], int(m.group(1))))
    found.discard(None)
    return found


def extract_money(text):
    """Dollar amounts written with a '$' sign, as floats. '$50k' is 50000, '$1.2 million' is 1200000."""
    out = []
    for m in MONEY.finditer(text):
        value = float(m.group(1).replace(",", "") + (m.group(2) or ""))
        suffix = (m.group(3) or "").strip().lower()
        if suffix == "k":
            value *= 1000
        elif suffix == "million":
            value *= 1000000
        out.append(round(value, 2))
    return out


def strip_dates(text):
    for rx in (SLASH_DATE, ISO_DATE, NAME_DATE, DAY_NAME_DATE):
        text = rx.sub(" ", text)
    return text


def extract_numbers(text):
    """Every number in text (with or without a '$'), dates removed. Used to check that a figure exists in the file."""
    out = set()
    for m in PLAIN_NUMBER.finditer(strip_dates(text)):
        out.add(round(float(m.group(1).replace(",", "")), 2))
    return out


def has_amount(values, wanted, tol=0.005):
    return any(abs(v - wanted) <= tol for v in values)
