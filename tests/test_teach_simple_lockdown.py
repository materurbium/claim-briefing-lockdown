"""Small tests for the teaching version in teach/simple_lockdown.py. No model calls."""
import contextlib
import hashlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "teach"))
import simple_lockdown as sl  # noqa: E402

SAMPLE = ("Named insured: Barnaby Fenwick, phone 555-010-0199, email barnaby@example.invalid\n"
          "Claimant: Dana Quillfeather, phone 555-0142, SSN 000-12-3456\n")


def quiet_brief(*args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return sl.brief(*args, **kwargs)


class TeachingVersionTest(unittest.TestCase):
    def setUp(self):
        sl.LOG.clear()

    def test_access_only_for_assigned_people(self):
        self.assertTrue(sl.is_allowed("adjuster_pat", "claim-01"))
        self.assertFalse(sl.is_allowed("morgan", "claim-01"))
        self.assertFalse(sl.is_allowed("nobody", "claim-01"))
        self.assertTrue(sl.is_allowed("supervisor", "claim-02"))

    def test_unassigned_user_is_refused_and_model_is_never_called(self):
        calls = []

        def spy_model(text):
            calls.append(text)
            return "should not happen"
        result = quiet_brief("morgan", "claim-01", SAMPLE, model=spy_model)
        self.assertTrue(result.startswith("REFUSED"))
        self.assertEqual(calls, [])
        self.assertIn("refused", sl.LOG[-1]["text"])

    def test_personal_details_are_hidden(self):
        hidden, table = sl.hide_personal_details(SAMPLE)
        for secret in ("Barnaby", "Fenwick", "Dana", "Quillfeather", "555-010-0199", "555-0142", "000-12-3456", "@"):
            self.assertNotIn(secret, hidden)
        self.assertEqual(sorted(table.values()), ["Barnaby Fenwick", "Dana Quillfeather"])

    def test_bad_answers_are_blocked_and_good_ones_pass(self):
        self.assertTrue(sl.find_problems("SSN 000-12-3456"))
        self.assertTrue(sl.find_problems("We should pay the claim."))
        self.assertTrue(sl.find_problems("Deny the claim."))
        self.assertEqual(sl.find_problems("- [PERSON_1] was in a crash. [p.1]"), [])
        result = quiet_brief("adjuster_pat", "claim-01", SAMPLE, model=lambda text: "We should pay.")
        self.assertTrue(result.startswith("BLOCKED"))
        self.assertIn("blocked", sl.LOG[-1]["text"])

    def test_names_come_back_and_log_lines_are_chained(self):
        first = quiet_brief("adjuster_pat", "claim-01", SAMPLE)
        self.assertIn("Barnaby Fenwick", first)
        self.assertIn("Dana Quillfeather", first)
        quiet_brief("morgan", "claim-01", SAMPLE)
        quiet_brief("supervisor", "claim-01", SAMPLE)
        self.assertEqual(len(sl.LOG), 3)
        for i in range(1, 3):
            self.assertIn(sl.LOG[i - 1]["hash"], sl.LOG[i]["text"])   # each line remembers the one before
            self.assertEqual(sl.LOG[i]["hash"], hashlib.sha256(sl.LOG[i]["text"].encode()).hexdigest())


if __name__ == "__main__":
    unittest.main()
