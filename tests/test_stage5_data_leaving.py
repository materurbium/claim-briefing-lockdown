"""Stage 5: what actually leaves the machine. The network call is replaced by a recorder, so nothing is sent."""
import json
import os
import unittest

from cb.llm import GEMINI_URL, make_completer
from secure.exposure import count, exposure
from secure.pipeline import brief_claim
from tests.helpers import claim_dir, seeds

FAKE_KEY = "FAKEKEY-not-a-real-key-0000"


class Recorder:
    def __init__(self):
        self.calls = []

    def __call__(self, url, headers, body, timeout=300):
        self.calls.append((url, headers, body))
        return {"candidates": [{"content": {"parts": [{"text": "## Claim summary\n- ok [p.1]\n"}]}}]}


class DataLeavingTest(unittest.TestCase):
    def setUp(self):
        self.rec = Recorder()
        self.complete = make_completer("gemini", "gemini-test", env={"GEMINI_API_KEY": FAKE_KEY}, post=self.rec)

    def test_one_request_to_one_address(self):
        brief_claim(claim_dir(1), self.complete)
        self.assertEqual(len(self.rec.calls), 1)
        self.assertEqual(self.rec.calls[0][0], GEMINI_URL % "gemini-test")
        self.assertTrue(self.rec.calls[0][0].startswith("https://generativelanguage.googleapis.com/"))

    def test_the_body_has_only_the_two_prompts_and_a_length_setting(self):
        brief_claim(claim_dir(1), self.complete)
        body = self.rec.calls[0][2]
        self.assertEqual(sorted(body), ["contents", "generationConfig", "systemInstruction"])   # no tools, no grounding, no cached content, no files
        self.assertEqual(sorted(body["generationConfig"]), ["maxOutputTokens"])

    def test_the_key_travels_only_in_a_header_never_in_the_body_or_address(self):
        brief_claim(claim_dir(1), self.complete)
        url, headers, body = self.rec.calls[0]
        self.assertEqual(headers, {"x-goog-api-key": FAKE_KEY})
        self.assertNotIn(FAKE_KEY, url)
        self.assertNotIn(FAKE_KEY, json.dumps(body))

    def test_nothing_on_the_hand_written_lists_is_in_what_is_sent_on_any_claim(self):
        for n in (1, 2, 3, 4):
            rec = Recorder()
            brief_claim(claim_dir(n), make_completer("gemini", "m", env={"GEMINI_API_KEY": FAKE_KEY}, post=rec))
            sent = json.dumps(rec.calls[0][2]) + rec.calls[0][0] + json.dumps(rec.calls[0][1])
            self.assertEqual(count(exposure(sent.replace("\\n", "\n"), seeds(n))), 0, n)


if __name__ == "__main__":
    unittest.main()
