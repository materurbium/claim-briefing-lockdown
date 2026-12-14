import unittest

from cb.parse_briefing import parse_briefing, parse_page_refs, section_names
from cb.textnorm import extract_dates, extract_money, extract_numbers


class TextNormTest(unittest.TestCase):
    def test_money_forms(self):
        self.assertEqual(extract_money("paid $4,870.00 and $1,115 and $50k and $1.2 million"), [4870.0, 1115.0, 50000.0, 1200000.0])

    def test_money_needs_dollar_sign(self):
        self.assertEqual(extract_money("18 visits at 210.00"), [])

    def test_date_forms(self):
        text = "03/14/2026, March 14, 2026, Mar 14 2026, 2026-03-14, 14 March 2026, 3/14/26"
        self.assertEqual(extract_dates(text), {"2026-03-14"})

    def test_dates_without_a_year_are_ignored(self):
        self.assertEqual(extract_dates("on 03/14 and March 14"), set())

    def test_impossible_date_is_dropped(self):
        self.assertEqual(extract_dates("02/30/2026"), set())

    def test_numbers_skip_dates(self):
        nums = extract_numbers("on 03/14/2026 she paid 1,420.00 for 6 photos")
        self.assertIn(1420.0, nums)
        self.assertIn(6.0, nums)
        self.assertNotIn(2026.0, nums)
        self.assertNotIn(14.0, nums)


class ParseBriefingTest(unittest.TestCase):
    def test_page_refs(self):
        self.assertEqual(parse_page_refs("x [p.3]"), {3})
        self.assertEqual(parse_page_refs("x [p. 3, p.7]"), {3, 7})
        self.assertEqual(parse_page_refs("x [pp. 3-5]"), {3, 4, 5})
        self.assertEqual(parse_page_refs("x [p.2] and [P.9]"), {2, 9})
        self.assertEqual(parse_page_refs("no refs here (page 4)"), set())
        self.assertEqual(parse_page_refs("a [see note 12]"), set())

    def test_statements_and_sections(self):
        md = "# T\n> Guard: x\n## Claim summary\n- one [p.1]\n* two\n1. three [p.2]\n## 2. Key dates and deadlines\n- four [p.3]\n"
        st = parse_briefing(md)
        self.assertEqual([s.text.split(" ")[0] for s in st], ["one", "two", "three", "four"])
        self.assertEqual(st[0].section, "Claim summary")
        self.assertEqual(st[1].pages, set())
        self.assertEqual(st[3].section, "Key dates and deadlines")

    def test_section_names(self):
        self.assertEqual(section_names("## 1. A\n## B:\ntext"), ["A", "B"])


if __name__ == "__main__":
    unittest.main()
