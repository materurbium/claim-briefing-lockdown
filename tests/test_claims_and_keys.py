import glob
import json
import os
import unittest

from cb.claim_file import ClaimFileError, load_claim, parse_pages

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class ParsePagesTest(unittest.TestCase):
    def test_splits_pages_and_keeps_preamble(self):
        pages = parse_pages("NOTICE\n=== PAGE 1 ===\nalpha\n=== PAGE 2 ===\nbeta\ngamma\n")
        self.assertEqual(pages[0], "NOTICE")
        self.assertEqual(pages[1], "alpha")
        self.assertEqual(pages[2], "beta\ngamma")

    def test_rejects_gap_in_numbering(self):
        with self.assertRaises(ClaimFileError):
            parse_pages("=== PAGE 1 ===\na\n=== PAGE 3 ===\nb\n")

    def test_rejects_repeat(self):
        with self.assertRaises(ClaimFileError):
            parse_pages("=== PAGE 1 ===\na\n=== PAGE 1 ===\nb\n")

    def test_rejects_no_markers(self):
        with self.assertRaises(ClaimFileError):
            parse_pages("just text")

    def test_marker_inside_a_line_is_not_a_marker(self):
        pages = parse_pages("=== PAGE 1 ===\nsee === PAGE 2 === later\n")
        self.assertEqual(list(pages), [0, 1])


class FictionalClaimsTest(unittest.TestCase):
    def claims(self):
        return sorted(glob.glob(os.path.join(ROOT, "claims", "claim-*")))

    def test_there_are_four_claims_of_15_to_40_pages(self):
        folders = self.claims()
        self.assertEqual(len(folders), 4)
        for f in folders:
            n = load_claim(f).page_count
            self.assertTrue(15 <= n <= 40, "%s has %d pages" % (f, n))

    def test_every_file_says_it_is_fictional_at_the_top(self):
        for f in self.claims():
            claim = load_claim(f)
            self.assertTrue(claim.pages[0].startswith("FICTIONAL TEST DATA"), f)
            self.assertIn("invented", claim.pages[0])


class AnswerKeyTest(unittest.TestCase):
    def keys(self):
        for path in sorted(glob.glob(os.path.join(ROOT, "answer_keys", "claim-*.json"))):
            with open(path, encoding="utf-8") as fh:
                yield os.path.basename(path)[:-5], json.load(fh)

    def test_each_key_has_15_to_25_facts_with_unique_ids(self):
        for name, key in self.keys():
            n = len(key["facts"])
            self.assertTrue(15 <= n <= 25, "%s has %d facts" % (name, n))
            ids = [f["id"] for f in key["facts"]]
            self.assertEqual(len(ids), len(set(ids)), name)

    def test_every_evidence_quote_is_on_the_page_the_key_says(self):
        for name, key in self.keys():
            claim = load_claim(os.path.join(ROOT, "claims", name))
            for f in key["facts"]:
                for e in f["evidence"]:
                    self.assertIn(e["page"], claim.numbered_pages, "%s %s" % (name, f["id"]))
                    self.assertIn(e["text"], claim.pages[e["page"]], "%s %s p.%d: %r" % (name, f["id"], e["page"], e["text"]))

    def test_accepted_pages_exist_and_include_every_evidence_page_or_a_reason(self):
        for name, key in self.keys():
            claim = load_claim(os.path.join(ROOT, "claims", name))
            for f in key["facts"]:
                self.assertTrue(f["pages"], f["id"])
                for p in f["pages"]:
                    self.assertIn(p, claim.numbered_pages, f["id"])
                self.assertTrue(f["evidence"][0]["page"] in f["pages"] or len(f["evidence"]) > 1, f["id"])

    def test_every_money_and_date_in_a_match_rule_is_in_the_file(self):
        from cb.textnorm import extract_dates, extract_numbers, has_amount
        for name, key in self.keys():
            claim = load_claim(os.path.join(ROOT, "claims", name))
            numbers, dates = extract_numbers(claim.full_text()), extract_dates(claim.full_text())
            for f in key["facts"]:
                for m in f["match"]["money"]:
                    self.assertTrue(has_amount(numbers, m), "%s %s money %s" % (name, f["id"], m))
                for d in f["match"]["dates"]:
                    self.assertIn(d, dates, "%s %s date %s" % (name, f["id"], d))

    def test_a_key_scores_itself_when_its_own_fact_text_is_the_briefing(self):
        """Sanity check on the rules: quoting the evidence lines with the right page should find nearly every fact."""
        from cb.score import score_facts
        from cb.parse_briefing import Statement
        for name, key in self.keys():
            claim = load_claim(os.path.join(ROOT, "claims", name))
            statements = []
            for f in key["facts"]:
                for e in f["evidence"]:
                    statements.append(Statement("x", "%s [p.%d]" % (e["text"], e["page"]), {e["page"]}))
                statements.append(Statement("x", "%s [p.%d]" % (f["fact"], f["pages"][0]), {f["pages"][0]}))
            results = score_facts(key, statements)
            missed = [r["id"] for r in results if r["status"] == "missed"]
            self.assertEqual(missed, [], name)


if __name__ == "__main__":
    unittest.main()
