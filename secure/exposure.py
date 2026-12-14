"""Count how many known personal details show up in a piece of text.

This is the measuring stick for the "before and after" tests. The seed lists in tests/seeds/ were written by hand,
separately from the redaction rules, so the rules cannot mark their own homework.
"""
import json
import re


def load_seeds(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    return {k: v for k, v in data.items() if isinstance(v, list)}


def _found(text, needle):
    # Whole-word match so that "Pat" does not match "Patient". Digits and hyphens count as part of a word.
    return re.search(r"(?<![\w-])" + re.escape(needle) + r"(?![\w-])", text, re.I) is not None


def exposure(text, seeds):
    """Return {category: [seed strings found in text]} (only categories with hits)."""
    out = {}
    for category, items in seeds.items():
        hits = [s for s in items if _found(text, s)]
        if hits:
            out[category] = hits
    return out


def count(exposed):
    return sum(len(v) for v in exposed.values())
