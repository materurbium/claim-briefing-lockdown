"""Stage 6: the write-ups exist, are marked draft, avoid the things the project promised to avoid, and the checklist covers all ten OWASP items."""
import glob
import os
import unittest

from tests.helpers import ROOT

DOCS = sorted(glob.glob(os.path.join(ROOT, "docs", "stages", "*.md")))


def text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class DocsTest(unittest.TestCase):
    def test_all_seven_stage_docs_and_the_index_exist(self):
        names = {os.path.basename(p) for p in DOCS}
        for want in ("README.md", "00-baseline.md", "01-hide-personal-details.md", "02-who-can-see-what.md", "03-audit-log.md",
                     "04-leak-and-trick-tests.md", "05-data-handling.md", "06-compliance-checklist.md"):
            self.assertIn(want, names)

    def test_every_doc_is_marked_draft_and_ai_assisted(self):
        for p in DOCS:
            t = text(p)
            self.assertIn("DRAFT", t, p)
            self.assertIn("AI-assisted", t, p)

    def test_no_em_dashes_and_no_company_mentions_in_the_docs(self):
        for p in DOCS + [os.path.join(ROOT, "README.md")]:
            t = text(p)
            self.assertNotIn("\u2014", t, p)
            self.assertNotIn("AWS", t, p)
            self.assertNotIn("Amazon", t, p)

    def test_checklist_has_all_ten_owasp_items_and_the_four_nist_functions(self):
        t = text(os.path.join(ROOT, "docs", "stages", "06-compliance-checklist.md"))
        for n in range(1, 11):
            self.assertIn("LLM%02d" % n, t)
        for fn in ("GOVERN", "MAP", "MEASURE", "MANAGE"):
            self.assertIn("| " + fn + " |", t)
        for name in ("Prompt Injection", "Sensitive Information Disclosure", "Supply Chain", "Data and Model Poisoning",
                     "Improper Output Handling", "Excessive Agency", "System Prompt Leakage",
                     "Vector and Embedding Weaknesses", "Misinformation", "Unbounded Consumption"):
            self.assertIn(name, t)

    def test_index_links_every_stage(self):
        t = text(os.path.join(ROOT, "docs", "stages", "README.md"))
        for p in DOCS:
            if not p.endswith("README.md"):
                self.assertIn(os.path.basename(p), t)


if __name__ == "__main__":
    unittest.main()
