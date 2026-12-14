"""Read a claim folder into numbered pages.

A claim file is plain text or markdown with markers like:   === PAGE 7 ===
Anything before the first marker (the fictional-data notice) is kept as page 0.
"""
import os
import re
from dataclasses import dataclass

PAGE_RE = re.compile(r"^=== PAGE (\d+) ===[ \t]*$", re.M)


class ClaimFileError(ValueError):
    pass


@dataclass
class ClaimFile:
    claim_id: str
    pages: dict  # {page_number: text}, page 0 is the preamble

    @property
    def numbered_pages(self):
        return {n: t for n, t in self.pages.items() if n > 0}

    @property
    def page_count(self):
        return len(self.numbered_pages)

    def full_text(self):
        return "\n".join(self.pages.values())

    def render_for_prompt(self):
        """The file as the model sees it: each page under a clear PAGE header."""
        parts = []
        for n in sorted(self.numbered_pages):
            parts.append("=== PAGE %d ===\n%s" % (n, self.pages[n].strip()))
        return "\n\n".join(parts)


def parse_pages(text):
    """Split text on PAGE markers. Pages must run 1, 2, 3 ... with no gaps or repeats."""
    matches = list(PAGE_RE.finditer(text))
    if not matches:
        raise ClaimFileError("no '=== PAGE n ===' markers found")
    pages = {0: text[: matches[0].start()].strip()}
    expected = 1
    for i, m in enumerate(matches):
        n = int(m.group(1))
        if n != expected:
            raise ClaimFileError("page marker %d found where %d was expected" % (n, expected))
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        pages[n] = text[m.end():end].strip()
        expected += 1
    return pages


def load_claim(folder):
    """Load folder/claim_file.md (or the only .md/.txt file in the folder)."""
    path = os.path.join(folder, "claim_file.md")
    if not os.path.exists(path):
        candidates = [f for f in sorted(os.listdir(folder)) if f.endswith((".md", ".txt"))]
        if len(candidates) != 1:
            raise ClaimFileError("expected claim_file.md or exactly one .md/.txt file in %s" % folder)
        path = os.path.join(folder, candidates[0])
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    return ClaimFile(claim_id=os.path.basename(os.path.normpath(folder)), pages=parse_pages(text))
