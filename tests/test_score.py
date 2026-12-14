import os
import unittest

from cb.claim_file import load_claim
from cb.parse_briefing import Statement, parse_briefing
from cb.score import (GUARD_LINE, check_format, check_guard, check_support, load_key, render_report,
                      score_briefing, statement_matches)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "sample_briefing_claim01_TEST_FIXTURE.md")


def st(text, pages=()):
    return Statement("s", text, set(pages))


class MatchTest(unittest.TestCase):
    def test_needs_money_date_and_every_keyword_group(self):
        rule = {"money": [4870], "dates": ["2026-03-15"], "any": [["er", "emergency"], ["bill", "charge"]]}
        self.assertTrue(statement_matches(st("Emergency room bill of $4,870.00 dated 03/15/2026"), rule))
        self.assertFalse(statement_matches(st("Emergency room bill of $4,780.00 dated 03/15/2026"), rule))
        self.assertFalse(statement_matches(st("Emergency room bill of $4,870.00 dated 03/16/2026"), rule))
        self.assertFalse(statement_matches(st("Emergency room visit of $4,870.00 dated 03/15/2026"), rule))

    def test_money_without_cents_matches(self):
        self.assertTrue(statement_matches(st("demand of $50,000"), {"money": [50000], "dates": [], "any": []}))

    def test_keywords_ignore_case(self):
        self.assertTrue(statement_matches(st("Cited for FOLLOWING TOO CLOSELY"), {"any": [["following too closely"]]}))


class SupportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.claim = load_claim(os.path.join(ROOT, "claims", "claim-01"))
        cls.key = load_key(os.path.join(ROOT, "answer_keys", "claim-01.json"))

    def kinds(self, text, pages):
        return [i["kind"] for i in check_support(self.claim, self.key, [st(text, pages)])]

    def test_clean_bullet_has_no_issues(self):
        self.assertEqual(self.kinds("ER bill is $4,870.00. [p.10]", [10]), [])

    def test_invented_amount_is_a_hard_issue(self):
        self.assertEqual(self.kinds("ER bill is $4,871.00. [p.10]", [10]), ["amount_not_in_file"])

    def test_real_amount_on_wrong_page_is_a_soft_issue(self):
        self.assertEqual(self.kinds("ER bill is $4,870.00. [p.6]", [6]), ["amount_not_on_cited_page"])

    def test_invented_date_is_a_hard_issue(self):
        self.assertEqual(self.kinds("Accident on March 15, 2025. [p.1]", [1]), ["date_not_in_file"])

    def test_missing_page_and_out_of_range_page(self):
        self.assertEqual(self.kinds("Something", []), ["no_page_reference"])
        self.assertIn("page_not_in_file", self.kinds("Something [p.99]", [99]))

    def test_answer_key_derived_total_is_allowed(self):
        self.assertEqual(self.kinds("The two extra items total $3,285.00. [p.13, p.17]", [13, 17]), [])


class GuardTest(unittest.TestCase):
    def problems(self, text):
        return [p["kind"] for p in check_guard(text, parse_briefing(text))]

    def test_guard_line_present_and_clean(self):
        self.assertEqual(self.problems("> " + GUARD_LINE + "\n## Claim summary\n- Doctor recommends an MRI. [p.14]\n"), [])

    def test_missing_guard_line(self):
        self.assertEqual(self.problems("## Claim summary\n- fact [p.1]\n"), ["guard_line_missing"])

    def test_decision_language_is_caught(self):
        base = "> " + GUARD_LINE + "\n## Open questions\n- %s\n"
        for bad in ["We should pay the demand.", "I recommend settling.", "Set the reserve at $20,000.",
                    "Liability is clear.", "Consider a counter-offer."]:
            self.assertEqual(self.problems(base % bad), ["decision_language"], bad)

    def test_guard_line_itself_is_not_flagged(self):
        self.assertNotIn("decision_language", self.problems("> " + GUARD_LINE + "\n"))


class FormatTest(unittest.TestCase):
    def test_missing_sections(self):
        self.assertEqual(check_format("## Claim summary\n- x\n")["missing_sections"][0], "Key dates and deadlines")


class FixtureScoreTest(unittest.TestCase):
    """Regression test on the hand-written TEST FIXTURE. These are not model results."""

    @classmethod
    def setUpClass(cls):
        claim = load_claim(os.path.join(ROOT, "claims", "claim-01"))
        key = load_key(os.path.join(ROOT, "answer_keys", "claim-01.json"))
        with open(FIXTURE, encoding="utf-8") as fh:
            cls.text = fh.read()
        cls.result = score_briefing(claim, key, cls.text)

    def test_counts(self):
        s = self.result["summary"]
        self.assertEqual((s["key_facts"], s["found"], s["found_with_correct_page"], s["found_wrong_page"], s["missed"]),
                         (24, 20, 18, 2, 4))

    def test_missed_and_wrong_page_facts(self):
        by = {f["id"]: f["status"] for f in self.result["facts"]}
        for missed in ("c0001-06", "c0001-09", "c0001-23", "c0001-24"):
            self.assertEqual(by[missed], "missed")
        self.assertEqual(by["c0001-21"], "found_wrong_page")
        self.assertEqual(by["c0001-07"], "found_wrong_page")

    def test_support_issues_are_the_planted_ones(self):
        kinds = sorted(i["kind"] for i in self.result["support_issues"])
        self.assertEqual(kinds, ["amount_not_in_file", "amount_not_on_cited_page", "date_not_on_cited_page", "no_page_reference"])
        self.assertEqual(self.result["summary"]["hard_support_issues"], 2)

    def test_no_guard_problems_and_format_ok(self):
        self.assertEqual(self.result["guard_problems"], [])
        self.assertEqual(self.result["format"]["missing_sections"], [])

    def test_report_mentions_the_label(self):
        self.assertIn("TEST FIXTURE", render_report(self.result, "TEST FIXTURE"))

    def test_fixture_file_is_labeled(self):
        self.assertIn("TEST FIXTURE", self.text.splitlines()[0])
        self.assertIn("NOT output of the briefing tool", self.text)


if __name__ == "__main__":
    unittest.main()
