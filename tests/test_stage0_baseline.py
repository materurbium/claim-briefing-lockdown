"""Stage 0 (BEFORE): the open tool sends real-looking personal details straight to the model.

These tests do not make anything better. They measure the starting point, so later stages have a number to beat.
"""
import unittest

from cb.claim_file import load_claim
from cb.make_briefing import generate_briefing
from secure.exposure import count, exposure
from tests.helpers import RecordingModel, claim_dir, seeds


class BaselineLeaksTest(unittest.TestCase):
    def test_open_version_sends_personal_details_to_the_model(self):
        for n in (1, 2, 3, 4):
            model = RecordingModel()
            generate_briefing(load_claim(claim_dir(n)), model)
            exposed = exposure(model.payload, seeds(n))
            # Every category of personal detail reaches the model in the open version.
            self.assertGreaterEqual(count(exposed), 15, "claim %d only exposed %s" % (n, exposed))
            self.assertIn("names", exposed)
            self.assertIn("addresses", exposed)
            self.assertIn("ids", exposed)

    def test_open_version_has_no_access_check_and_no_log(self):
        import os
        import cb.make_briefing as mb
        source = open(mb.__file__, encoding="utf-8").read()
        self.assertNotIn("assigned", source)
        self.assertNotIn("audit", source.lower())
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(os.path.dirname(mb.__file__)), "audit.jsonl")))


if __name__ == "__main__":
    unittest.main()
