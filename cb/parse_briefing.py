"""Parse a briefing into sections and statements, each with the pages it cites.

A statement is one bullet (or numbered) line. Page references look like [p.3], [p. 3, p.7] or [pp. 3-5].
"""
import re
from dataclasses import dataclass, field

SECTIONS = [
    "Claim summary",
    "Key dates and deadlines",
    "Money asked vs documented",
    "Contradictions and gaps",
    "Open questions for the adjuster",
]
BULLET_RE = re.compile(r"^\s*(?:[-*\u2022]|\d+[.)])\s+(.*\S)\s*$")
PAGE_REF_RE = re.compile(r"\[\s*(pp?\.?\s*\d[^\]]*)\]", re.I)
RANGE_RE = re.compile(r"(\d+)\s*[-\u2013]\s*(\d+)")
NUM_RE = re.compile(r"\d+")


@dataclass
class Statement:
    section: str
    text: str
    pages: set = field(default_factory=set)
    line_no: int = 0


def parse_page_refs(text):
    """Set of page numbers cited anywhere in text."""
    pages = set()
    for m in PAGE_REF_RE.finditer(text):
        body = m.group(1)
        for a, b in RANGE_RE.findall(body):
            a, b = int(a), int(b)
            if a <= b and b - a < 50:
                pages.update(range(a, b + 1))
        body_no_ranges = RANGE_RE.sub(" ", body)
        pages.update(int(n) for n in NUM_RE.findall(body_no_ranges))
    return pages


def strip_page_refs(text):
    return PAGE_REF_RE.sub("", text).strip()


def parse_briefing(markdown):
    """Return a list of Statement. Headings starting with '#' set the current section."""
    section = ""
    out = []
    for i, line in enumerate(markdown.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("#"):
            section = re.sub(r"^#+\s*(\d+[.)]\s*)?", "", stripped).strip().rstrip(":")
            continue
        m = BULLET_RE.match(line)
        if m:
            out.append(Statement(section=section, text=m.group(1), pages=parse_page_refs(m.group(1)), line_no=i))
    return out


def section_names(markdown):
    names = []
    for line in markdown.splitlines():
        s = line.strip()
        if s.startswith("#"):
            names.append(re.sub(r"^#+\s*(\d+[.)]\s*)?", "", s).strip().rstrip(":"))
    return names
