"""Stage 2: who can see what. A refused request never reaches the model and never opens the claim file."""
import os
import unittest
from unittest import mock

from cb.make_briefing import generate_briefing
from cb.claim_file import load_claim
from secure.access import AccessDenied, authorize, load_config
from secure.pipeline import secure_brief
from tests.helpers import ROOT, RecordingModel, claim_dir, temp_audit

CONFIG = load_config(os.path.join(ROOT, "config", "assignments.json"))
CLAIMS = os.path.join(ROOT, "claims")


class DecisionTest(unittest.TestCase):
    def test_each_adjuster_gets_only_their_own_claim(self):
        pairs = {"adjuster_pat": "claim-01", "morgan": "claim-02", "quinn": "claim-03", "sam": "claim-04"}
        for user, mine in pairs.items():
            for claim in pairs.values():
                d = authorize(CONFIG, user, claim)
                self.assertEqual(d.allowed, claim == mine, (user, claim))

    def test_supervisor_sees_all_four(self):
        for n in range(1, 5):
            self.assertTrue(authorize(CONFIG, "supervisor", "claim-%02d" % n).allowed)

    def test_default_is_no(self):
        for user, claim in [("nobody", "claim-01"), ("", "claim-01"), (None, "claim-01"), ("adjuster_pat", None),
                            ("adjuster_pat", "claim-99"), ("supervisor", "claim-99"), ("ADJUSTER_PAT", "claim-01"),
                            ("adjuster_pat", "../claims/claim-01"), ("adjuster_pat", "claim-01/../claim-02"),
                            ("adjuster_pat", "claim-01 "), ("adjuster_pat", "CLAIM-01")]:
            self.assertFalse(authorize(CONFIG, user, claim).allowed, (user, claim))

    def test_a_user_with_an_odd_role_is_refused(self):
        cfg = {"users": {"x": {"role": "intern"}}, "assignments": {"claim-01": ["x"]}}
        self.assertFalse(authorize(cfg, "x", "claim-01").allowed)

    def test_an_empty_config_refuses_everyone(self):
        self.assertFalse(authorize({}, "supervisor", "claim-01").allowed)


class BeforeAfterTest(unittest.TestCase):
    def test_BEFORE_the_open_version_briefs_any_claim_for_anyone(self):
        model = RecordingModel()
        generate_briefing(load_claim(claim_dir(2)), model)     # no user, no check
        self.assertEqual(len(model.calls), 1)

    def test_AFTER_unassigned_request_is_refused_with_zero_model_calls(self):
        model = RecordingModel()
        with self.assertRaises(AccessDenied):
            secure_brief("adjuster_pat", "claim-02", model, CLAIMS, CONFIG, temp_audit())
        self.assertEqual(model.calls, [])

    def test_AFTER_refusal_happens_before_the_claim_file_is_opened(self):
        model = RecordingModel()
        with mock.patch("secure.pipeline.load_claim", side_effect=AssertionError("file opened")):
            with self.assertRaises(AccessDenied):
                secure_brief("adjuster_pat", "claim-02", model, CLAIMS, CONFIG, temp_audit())
            with self.assertRaises(AccessDenied):
                secure_brief("stranger", "claim-01", model, CLAIMS, CONFIG, temp_audit())
        self.assertEqual(model.calls, [])

    def test_AFTER_the_message_does_not_reveal_whether_a_claim_exists(self):
        model = RecordingModel()
        msgs = set()
        for user, claim in [("adjuster_pat", "claim-02"), ("adjuster_pat", "claim-99"), ("stranger", "claim-01")]:
            with self.assertRaises(AccessDenied) as cm:
                secure_brief(user, claim, model, CLAIMS, CONFIG, temp_audit())
            msgs.add(str(cm.exception))
        self.assertEqual(len(msgs), 1)

    def test_AFTER_assigned_adjuster_and_supervisor_get_their_briefing(self):
        for user in ("adjuster_pat", "supervisor"):
            model = RecordingModel()
            res = secure_brief(user, "claim-01", model, CLAIMS, CONFIG, temp_audit())
            self.assertEqual(len(model.calls), 1)
            self.assertEqual(res.claim_id, "claim-01")


if __name__ == "__main__":
    unittest.main()
