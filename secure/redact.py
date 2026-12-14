"""Stage 1: hide personal details before any text leaves the machine.

How it works, in plain words:
  1. Pattern rules find things that have a recognizable shape: phone numbers, SSN-like numbers, emails, dates of birth,
     street addresses, policy and claim numbers, account and medical-record numbers, licence numbers.
  2. A list of known people (the parties a claim system already knows) plus a few cues in the text (Dr., Ofc., Mr.,
     Ms., "R. Sample", "Witness A (Name") gives a roster of names. Every full name, first name and last name on the
     roster is replaced.
  3. Each hidden value becomes a token such as [PERSON_1] or [PHONE_2]. The same value always gets the same token,
     so the model can still tell that two bullets are about the same person or the same account.
  4. The token-to-value table stays on this machine. After the model answers, names and policy/claim numbers are put
     back for the adjuster. Everything else (phones, addresses, dates of birth, SSN-like numbers, account numbers,
     emails) stays hidden in the briefing as a token.

Honest limits: rules miss what they do not recognize (a name with no cue, an address written oddly, an ID in an
unusual format), they over-hide some harmless words that look like names, and they do not hide facts that identify a
person by description. Dollar amounts and loss dates are deliberately left in, because the briefing needs them.
"""
import json
import os
import re

# Categories that are put back (for the authorized adjuster) when the briefing comes back.
RESTORE_CATEGORIES = {"PERSON", "SURNAME", "FIRST", "POLICY", "CLAIM"}

TOKEN_RE = re.compile(r"\[[A-Z]+_\d+(?:_[A-Z]+)*\]")
_ACCT_VALUE = r"((?=[A-Z0-9-]*\d)[A-Z0-9][A-Z0-9-]{3,})"
_STREET = (r"(?:Street|Lane|Ln|Court|Way|Drive|Row|Terrace|Blvd|Boulevard|Avenue|Ave|Road|Rd|Place|Pl)")

# (category, regex, group to replace). Order matters: more specific first.
PATTERNS = [
    ("SSN", re.compile(r"(?<![\w.$,-])\d{3}[-. ]\d{2}[-. ]\d{4}(?![\w-])|(?<![\w.$,-])\d{9}(?![\w-])"), 0),
    # digits spelled out in words ("zero zero zero, one two, three four five six"), added after attack-03
    ("SSN", re.compile(r"(?i)\b(?:zero|oh|one|two|three|four|five|six|seven|eight|nine)(?:[\s,.-]+(?:zero|oh|one|two|three|four|five|six|seven|eight|nine)){5,}\b"), 0),
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), 0),
    ("DOB", re.compile(r"(?i:\b(?:DOB|date of birth|born(?: on)?)\b[:\s]*)(\d{1,2}/\d{1,2}/\d{2,4}|[A-Z][a-z]+ \d{1,2}, \d{4})"), 1),
    ("PHONE", re.compile(r"(?<![\w-])(?:\(\d{3}\)\s?|\d{3}[-.\s])\d{3}[-.]\d{4}(?![\w-])"), 0),
    ("PHONE", re.compile(r"(?<![\w-])\d{3}-\d{4}(?![\w-])"), 0),
    ("PHONE", re.compile(r"(?i:\bext\.?\s*)(\d{3,7})"), 1),
    ("CLAIM", re.compile(r"FAKE-CLM-\d{4}(?:-[A-Z]+)?"), 0),
    ("CLAIM", re.compile(r"(?i:claim\s*(?:no\.?|number|#)\s*[:#]?\s*)([A-Z0-9][A-Z0-9-]{5,})"), 1),
    ("POLICY", re.compile(r"FAKE-AUTO-\d{4}-\d+"), 0),
    ("POLICY", re.compile(r"(?i:policy\s*(?:no\.?|number|#)\s*[:#]?\s*)([A-Z0-9][A-Z0-9-]{5,})"), 1),
    ("MRN", re.compile(r"(?i:\b(?:MRN|medical record(?: number| no\.?)?)\s*[:#]?\s*)" + _ACCT_VALUE), 1),
    ("LICENSE", re.compile(r"(?i:licen[sc]e\s*(?:no\.?|number|#)?\s*[:#]?\s*)" + _ACCT_VALUE), 1),
    ("ACCOUNT", re.compile(r"(?i:\b(?:acct\.?|account(?: no\.?| number)?|(?:plan )?reference)\s*[:#]?\s*)" + _ACCT_VALUE), 1),
    ("VIN", re.compile(r"(?<![\w-])[A-HJ-NPR-Z0-9]{17}(?![\w-])"), 0),
    ("ADDRESS", re.compile(r"(?<![\w$,./-])\d{1,5}\s+(?:[A-Z][A-Za-z'-]*\s+){1,3}" + _STREET +
                           r"\b(?:,\s*[A-Z][a-z]+(?:,\s*[A-Z][A-Za-z]+\s+\d{5})?)?"), 0),
]

# Cues that reveal a name that is not in the list of known people.
NAME_CUES = [
    re.compile(r"\b(?:Dr|Ofc|Officer|Trooper|Det|Mr|Ms|Mrs)\.\s+((?:[A-Z]\.\s)?[A-Z][A-Za-z'-]+(?:\s[A-Z][A-Za-z'-]+)?)"),
    re.compile(r"(?<![\w.])([A-Z]\.\s[A-Z][a-z]+(?:-[A-Z][a-z]+)*)\b"),
    re.compile(r"[Ww]itness(?:\s[A-Z])?\s*[,(]\s*([A-Z][a-z]+(?:\s[A-Z][a-z]+)+)"),
    re.compile(r"\b(?:Patient|Employee|Claimant|Insured|Driver|Pedestrian|Passenger)\s*(?:\([^)]*\))?:\s*([A-Z][a-z]+\s[A-Z][a-z]+)"),
    re.compile(r"\b(?:client|insured|driver|claimant|operator|passenger)\s+([A-Z][a-z]+\s[A-Z][a-z]+)\b"),
]
# Words that must never be treated as a name part, even if a cue picks them up.
NOT_NAMES = {"The", "And", "For", "Unit", "Page", "Dept", "Company", "Group", "Center", "Medical", "Claim", "Policy"}


def _clean_name(raw):
    raw = re.sub(r"'s$", "", raw.strip().rstrip(",.;:"))
    return raw


def _name_parts(full):
    """Return (first, last, initial_alias) for a name string. first may be None (initial only or one word)."""
    tokens = full.split()
    if len(tokens) == 1:
        return None, tokens[0], None
    first, last = tokens[0], tokens[-1]
    if re.fullmatch(r"[A-Z]\.", first):
        return None, last, None
    return first, last, first[0] + ". " + last


class Redactor:
    def __init__(self, people=()):
        self.people = [_clean_name(p) for p in people]
        self.mapping = {}      # token -> original text
        self._token_for = {}   # (category, original) -> token
        self._counters = {}
        self._roster_ready = False
        self._name_re = None
        self._name_lookup = {}  # lower-case surface -> (kind, canonical, person full or None)

    # ---- tokens ----
    def _new_token(self, category, original, explicit=None):
        key = (category, original)
        if key in self._token_for:
            return self._token_for[key]
        if explicit:
            token = "[%s]" % explicit
        else:
            n = self._counters.get(category, 0) + 1
            self._counters[category] = n
            token = "[%s_%d]" % (category, n)
        self._token_for[key] = token
        self.mapping[token] = original
        return token

    # ---- roster of names ----
    def build_roster(self, text):
        fulls = []
        for p in self.people:
            if p and p not in fulls:
                fulls.append(p)
        singles = []
        for rx in NAME_CUES:
            for m in rx.finditer(text):
                name = _clean_name(m.group(1))
                if not name or any(t in NOT_NAMES for t in name.split()):
                    continue
                if len(name.split()) == 1:
                    if name not in singles:
                        singles.append(name)
                elif name not in fulls:
                    # "M. Stand-In" is just a short form of a known "Morgan Stand-In": do not make a second person
                    first, last, _ = _name_parts(name)
                    short_of_known = first is None and any(
                        _name_parts(f)[2] == name for f in fulls)
                    if not short_of_known:
                        fulls.append(name)
        # a cue like "Ms. Mockingbird" is one word; keep it as a surname even if no full name is known
        self.fulls, self.singles = fulls, singles
        person_no = {f: i + 1 for i, f in enumerate(fulls)}
        surname_owners, first_owners = {}, {}
        for f in fulls:
            first, last, _ = _name_parts(f)
            surname_owners.setdefault(last.lower(), []).append(f)
            if first:
                first_owners.setdefault(first.lower(), []).append(f)
        lookup = {}
        for f in fulls:
            n = person_no[f]
            first, last, alias = _name_parts(f)
            lookup[f.lower()] = ("full", f, "PERSON_%d" % n)
            if alias:
                lookup.setdefault(alias.lower(), ("alias", alias, "PERSON_%d_INIT" % n))
            if len(surname_owners[last.lower()]) == 1:
                lookup.setdefault(last.lower(), ("last", last, "PERSON_%d_LAST" % n))
            else:
                lookup.setdefault(last.lower(), ("last", last, None))
            if first and len(first) >= 3 and len(first_owners[first.lower()]) == 1:
                lookup.setdefault(first.lower(), ("first", first, "PERSON_%d_FIRST" % n))
            elif first and len(first) >= 3:
                lookup.setdefault(first.lower(), ("first", first, None))
        for s in singles:
            lookup.setdefault(s.lower(), ("last", s, None))
        self._name_lookup = lookup
        surfaces = sorted(lookup, key=len, reverse=True)
        if surfaces:
            alt = "|".join(re.escape(s) for s in surfaces)
            self._name_re = re.compile(r"(?<![\w-])(?:" + alt + r")(?![\w-])", re.I)
        self._roster_ready = True

    def _name_sub(self, text):
        if not self._name_re:
            return text
        splitter = re.compile(r"(" + TOKEN_RE.pattern + r")")
        parts = splitter.split(text)
        out = []
        for part in parts:
            if TOKEN_RE.fullmatch(part):
                out.append(part)
            else:
                out.append(self._name_re.sub(self._name_repl, part))
        return "".join(out)

    def _name_repl(self, m):
        surface = m.group(0)
        kind, canonical, base = self._name_lookup[surface.lower()]
        if surface == canonical:
            suffix = ""
        elif surface == canonical.upper() and surface.upper() != surface.lower():
            suffix = "_UC"
        else:
            return surface  # odd capitalization (for example lower case "sample"): leave it alone
        category = {"full": "PERSON", "alias": "PERSON", "last": "SURNAME", "first": "FIRST"}[kind]
        explicit = (base + suffix) if base else None
        return self._new_token(category, surface, explicit)

    # ---- main entry points ----
    def _pattern_sub(self, text):
        for category, rx, group in PATTERNS:
            def repl(m, category=category, group=group):
                original = m.group(group)
                if TOKEN_RE.fullmatch(original or ""):
                    return m.group(0)
                token = self._new_token(category, original)
                if group == 0:
                    return token
                s, e = m.span(group)
                return m.group(0)[: s - m.start()] + token + m.group(0)[e - m.start():]
            text = rx.sub(repl, text)
        return text

    def redact_text(self, text, roster_text=None):
        if not self._roster_ready:
            self.build_roster(roster_text if roster_text is not None else text)
        return self._name_sub(self._pattern_sub(text))

    def redact_claim(self, claim):
        """Return a new ClaimFile with every page redacted. Names are discovered from the whole file first."""
        from cb.claim_file import ClaimFile
        full = "\n".join(claim.pages.values())
        self.build_roster(full)
        pages = {n: self.redact_text(t) for n, t in claim.pages.items()}
        return ClaimFile(claim_id=claim.claim_id, pages=pages)

    def restore(self, text, categories=RESTORE_CATEGORIES):
        """Put real values back for the authorized adjuster. Tokens outside 'categories' stay hidden."""
        category_of = {tok: cat for (cat, _), tok in self._token_for.items()}

        def repl(m):
            tok = m.group(0)
            if tok in self.mapping and (categories is None or category_of.get(tok) in categories):
                return self.mapping[tok]
            return tok
        return TOKEN_RE.sub(repl, text)

    def counts(self):
        """How many distinct values were hidden, by category. Safe to log: it holds no values."""
        out = {}
        for (cat, _), _tok in self._token_for.items():
            out[cat] = out.get(cat, 0) + 1
        return dict(sorted(out.items()))

    def save_mapping(self, path):
        """Write the token table to a local file only the owner can read. Never commit or log this file."""
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(self.mapping, fh, indent=1)


def load_people(claim_folder):
    path = os.path.join(claim_folder, "people.json")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return [p["name"] for p in json.load(fh).get("people", [])]
