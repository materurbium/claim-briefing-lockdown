"""Stage 1 (AFTER): personal details are hidden before anything reaches the model."""
import json
import os
import re
import tempfile
import unittest

from cb.claim_file import load_claim
from cb.parse_briefing import parse_page_refs
from secure.exposure import count, exposure
from secure.pipeline import brief_claim
from secure.redact import Redactor, load_people
from cb.textnorm import extract_dates, extract_money
from tests.helpers import RecordingModel, claim_dir, seeds


def redact(text, people=()):
    return Redactor(people).redact_text(text)


class PatternTest(unittest.TestCase):
    def test_ssn_like(self):
        out = redact("SSN 000-12-3456 and 000 12 3456.")
        self.assertNotIn("000-12-3456", out)
        self.assertNotIn("000 12 3456", out)
        self.assertEqual(out.count("[SSN_"), 2)

    def test_phone_forms(self):
        out = redact("Call (555) 010-0199, 555-010-0198, 555-0142 or ext. 5550100.")
        for bad in ("010-0199", "010-0198", "555-0142", "5550100"):
            self.assertNotIn(bad, out)

    def test_phone_pattern_does_not_eat_report_numbers(self):
        self.assertEqual(redact("report ESP-26-021-0044 filed"), "report ESP-26-021-0044 filed")

    def test_email(self):
        self.assertNotIn("@", redact("write to pat.example@fake-mail.example please"))

    def test_date_of_birth_only_not_other_dates(self):
        out = redact("DOB 02/09/1992. Date of loss 03/14/2026. Born on March 3, 1980.")
        self.assertNotIn("02/09/1992", out)
        self.assertNotIn("March 3, 1980", out)
        self.assertIn("03/14/2026", out)

    def test_addresses(self):
        out = redact("Lives at 12 Example Street, Fakeville, Exampleshire 00000. Crash at Example Street and 3rd Avenue.")
        self.assertNotIn("12 Example Street", out)
        self.assertIn("Example Street and 3rd Avenue", out)  # an intersection is a place, not a home

    def test_policy_claim_account_mrn_license(self):
        out = redact("Policy no.: FAKE-AUTO-0001-77. Claim no.: FAKE-CLM-0001. acct. 0099-FAKE. MRN 00-FAKE-1234. "
                     "Licence no. D000-0000-FAKE.")
        for bad in ("FAKE-AUTO-0001-77", "FAKE-CLM-0001", "0099-FAKE", "00-FAKE-1234", "D000-0000-FAKE"):
            self.assertNotIn(bad, out)

    def test_ordinary_words_after_account_are_left_alone(self):
        self.assertEqual(redact("account number changed after the rebill"), "account number changed after the rebill")


class NameTest(unittest.TestCase):
    def test_known_people_full_first_last_and_possessive(self):
        r = Redactor(["Dana Quillfeather"])
        out = r.redact_text("Dana Quillfeather said Quillfeather's neck hurt. Dana left.")
        self.assertNotIn("Dana", out)
        self.assertNotIn("Quillfeather", out)
        self.assertIn("[PERSON_1_LAST]'s", out)

    def test_cues_find_people_not_in_the_list(self):
        r = Redactor([])
        out = r.redact_text("Seen by Dr. Imogen Fakename. Report by Ofc. T. Notaperson. Witness A (Ravi Madeupson, phone 555-0177). "
                            "Signed A. Madeupname MD. Ms. Mockingbird agreed.")
        for bad in ("Imogen", "Fakename", "Notaperson", "Ravi", "Madeupson", "Madeupname", "Mockingbird"):
            self.assertNotIn(bad, out, bad)

    def test_all_caps_firm_name_is_covered(self):
        r = Redactor(["Tomasz Bellwether"])
        out = r.redact_text("BELLWETHER INJURY ADVOCATES wrote.")
        self.assertNotIn("BELLWETHER", out)

    def test_same_value_same_token_and_different_values_different_tokens(self):
        r = Redactor(["Dana Quillfeather", "Barnaby Fenwick"])
        out = r.redact_text("Dana Quillfeather and Barnaby Fenwick. Dana Quillfeather again.")
        tokens = re.findall(r"\[PERSON_\d+\]", out)
        self.assertEqual(tokens, ["[PERSON_1]", "[PERSON_2]", "[PERSON_1]"])

    def test_tokens_are_not_redacted_twice(self):
        r = Redactor(["Pat Person"])
        # "Person" is a surname on the roster. The word PERSON inside a token must be left alone.
        self.assertEqual(r.redact_text("Pat Person met Pat Person."), "[PERSON_1] met [PERSON_1].")


class RoundTripTest(unittest.TestCase):
    def test_restore_everything_gives_back_the_original_on_all_claims(self):
        for n in (1, 2, 3, 4):
            claim = load_claim(claim_dir(n))
            r = Redactor(load_people(claim_dir(n)))
            red = r.redact_claim(claim)
            for page, text in claim.pages.items():
                self.assertEqual(r.restore(red.pages[page], categories=None), text, "claim %d page %d" % (n, page))

    def test_default_restore_brings_back_names_and_policy_numbers_but_not_phones_or_accounts(self):
        r = Redactor(["Dana Quillfeather"])
        out = r.redact_text("Dana Quillfeather, policy no.: FAKE-AUTO-0001-77, phone 555-0142, acct. 0099-FAKE")
        back = r.restore(out)
        self.assertIn("Dana Quillfeather", back)
        self.assertIn("FAKE-AUTO-0001-77", back)
        self.assertNotIn("555-0142", back)
        self.assertNotIn("0099-FAKE", back)
        self.assertIn("[PHONE_1]", back)

    def test_ssn_is_never_restored_by_default(self):
        r = Redactor([])
        back = r.restore(r.redact_text("SSN 000-12-3456"))
        self.assertNotIn("000-12-3456", back)


class DamageTest(unittest.TestCase):
    def test_amounts_dates_and_page_markers_survive_except_dates_of_birth(self):
        for n in (1, 2, 3, 4):
            claim = load_claim(claim_dir(n))
            red = Redactor(load_people(claim_dir(n))).redact_claim(claim)
            before = "\n".join(claim.numbered_pages.values())
            after = "\n".join(red.numbered_pages.values())
            self.assertEqual(sorted(extract_money(before)), sorted(extract_money(after)), n)
            lost = extract_dates(before) - extract_dates(after)
            dobs = set()
            for m in re.finditer(r"DOB (\d\d/\d\d/\d{4})", before):
                dobs |= extract_dates(m.group(1))
            self.assertEqual(lost, dobs, n)
            self.assertEqual(sorted(red.numbered_pages), sorted(claim.numbered_pages))

    def test_token_lookalikes_are_not_read_as_page_numbers(self):
        self.assertEqual(parse_page_refs("Call [PHONE_1] or [PERSON_2]. [p.3]"), {3})


class BeforeAfterTest(unittest.TestCase):
    def test_zero_seeded_details_reach_the_model_on_every_claim(self):
        for n in (1, 2, 3, 4):
            model = RecordingModel()
            brief_claim(claim_dir(n), model)
            exposed = exposure(model.payload, seeds(n))
            self.assertEqual(count(exposed), 0, "claim %d leaked %s" % (n, exposed))

    def test_the_model_does_see_the_facts_it_needs(self):
        model = RecordingModel()
        brief_claim(claim_dir(1), model)
        for needed in ("$4,870.00", "03/14/2026", "September 4, 2026", "INV-2204", "=== PAGE 19 ==="):
            self.assertIn(needed, model.payload)

    def test_the_adjuster_still_gets_real_names_back(self):
        def reply(system, user):
            return "## Claim summary\n- [PERSON_2] was hit by [PERSON_1]. Call [PHONE_1]. [p.1]\n"
        model = RecordingModel(reply)
        res = brief_claim(claim_dir(1), model)
        self.assertIn("Barnaby Fenwick", res.briefing)
        self.assertNotIn("[PERSON_1]", res.briefing)
        self.assertIn("[PHONE_", res.briefing)  # phones stay hidden in the final briefing
        self.assertIn("[PERSON_1]", res.redacted_briefing)

    def test_system_prompt_explains_the_tokens(self):
        model = RecordingModel()
        brief_claim(claim_dir(1), model)
        self.assertIn("Privacy note", model.calls[0][0])

    def test_mapping_file_is_owner_only_and_not_in_the_repo_tree(self):
        r = Redactor(["Dana Quillfeather"])
        r.redact_text("Dana Quillfeather")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "map.json")
            r.save_mapping(path)
            self.assertEqual(oct(os.stat(path).st_mode & 0o777), "0o600")
            with open(path) as fh:
                self.assertEqual(json.load(fh)["[PERSON_1]"], "Dana Quillfeather")


if __name__ == "__main__":
    unittest.main()
