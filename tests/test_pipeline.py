import json
import os
import unittest
from unittest import mock

import run_all
from cb import llm
from cb.claim_file import load_claim
from cb.llm_grade import compare_with_rules, extract_json, grade
from cb.make_briefing import build_prompts, generate_briefing
from cb.score import GUARD_LINE, load_key, score_briefing

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FakePost:
    """Stands in for the network. Records what would have been sent."""

    def __init__(self, reply):
        self.reply, self.calls = reply, []

    def __call__(self, url, headers, body, timeout=0):
        self.calls.append((url, headers, body))
        return self.reply


class LlmClientTest(unittest.TestCase):
    def test_no_key_means_no_provider(self):
        self.assertIsNone(llm.available_provider({}))
        with self.assertRaises(llm.NoKeyError):
            llm.make_completer(env={}, model="m")

    def test_model_is_required(self):
        with self.assertRaises(llm.NoKeyError):
            llm.make_completer(env={"OPENAI_API_KEY": "k"})

    def test_provider_choice(self):
        self.assertEqual(llm.available_provider({"OPENAI_API_KEY": "k"}), "openai")
        self.assertEqual(llm.available_provider({"ANTHROPIC_API_KEY": "k"}), "anthropic")
        both = {"OPENAI_API_KEY": "k", "ANTHROPIC_API_KEY": "k"}
        self.assertEqual(llm.available_provider(both), "openai")
        self.assertEqual(llm.available_provider(dict(both, BRIEFING_PROVIDER="anthropic")), "anthropic")

    def test_openai_request_and_reply(self):
        post = FakePost({"choices": [{"message": {"content": "hello"}}]})
        c = llm.make_completer(env={"OPENAI_API_KEY": "sk-test"}, model="some-model", post=post)
        self.assertEqual(c("sys", "usr"), "hello")
        url, headers, body = post.calls[0]
        self.assertEqual(url, llm.OPENAI_URL)
        self.assertEqual(headers["authorization"], "Bearer sk-test")
        self.assertEqual(body["messages"][0], {"role": "system", "content": "sys"})
        self.assertEqual((c.provider, c.model), ("openai", "some-model"))

    def test_anthropic_request_and_reply(self):
        post = FakePost({"content": [{"type": "text", "text": "hi "}, {"type": "text", "text": "there"}]})
        c = llm.make_completer(env={"ANTHROPIC_API_KEY": "ak-test"}, model="some-model", post=post)
        self.assertEqual(c("sys", "usr"), "hi there")
        url, headers, body = post.calls[0]
        self.assertEqual(url, llm.ANTHROPIC_URL)
        self.assertEqual(headers["x-api-key"], "ak-test")
        self.assertEqual(body["system"], "sys")
        self.assertIn("max_tokens", body)


class BriefingTest(unittest.TestCase):
    """These use a fake model that returns canned text. They test the plumbing, not model quality."""

    def setUp(self):
        self.claim = load_claim(os.path.join(ROOT, "claims", "claim-01"))

    def test_prompt_contains_every_page_and_the_rules(self):
        system, user = build_prompts(self.claim)
        for n in range(1, 20):
            self.assertIn("=== PAGE %d ===" % n, user)
        self.assertIn("never say whether to pay", system.lower())
        self.assertIn("## Open questions for the adjuster", user)

    def test_prompt_never_contains_the_answer_key(self):
        system, user = build_prompts(self.claim)
        key = load_key(os.path.join(ROOT, "answer_keys", "claim-01.json"))
        self.assertNotIn(key["facts"][0]["id"], system + user)
        self.assertNotIn("answer key", (system + user).lower())

    def test_guard_line_is_added_by_the_program_and_fences_are_removed(self):
        def fake(system, user):
            return "```markdown\n## Claim summary\n- A fact. [p.1]\n```"
        fake.provider, fake.model = "test", "fake"
        text, meta = generate_briefing(self.claim, fake)
        self.assertIn(GUARD_LINE, text)
        self.assertNotIn("```", text)
        self.assertEqual(meta["model"], "fake")
        self.assertEqual(meta["pages_in_file"], 19)

    def test_scoring_a_generated_briefing_end_to_end_with_a_fake_model(self):
        key = load_key(os.path.join(ROOT, "answer_keys", "claim-01.json"))

        def fake(system, user):
            return "## Claim summary\n- Date of loss was March 14, 2026. [p.1]\n"
        text, _ = generate_briefing(self.claim, fake)
        result = score_briefing(self.claim, key, text)
        self.assertEqual(result["summary"]["found"], 1)
        self.assertEqual(result["guard_problems"], [])


class GraderTest(unittest.TestCase):
    def test_extract_json_from_chatty_reply(self):
        self.assertEqual(extract_json('Sure! [{"id": "a", "found": true}] done'), [{"id": "a", "found": True}])
        with self.assertRaises(ValueError):
            extract_json("no json")

    def test_grade_and_disagreement_listing(self):
        claim = load_claim(os.path.join(ROOT, "claims", "claim-01"))
        key = load_key(os.path.join(ROOT, "answer_keys", "claim-01.json"))
        briefing = "> " + GUARD_LINE + "\n## Claim summary\n- Date of loss was March 14, 2026. [p.1]\n"
        calls = []

        def fake(system, user):
            calls.append(user)
            if "KEY FACTS" in user:
                return json.dumps([{"id": f["id"], "found": f["id"] in ("c0001-01", "c0001-02"), "page_ok": True,
                                    "quote": "Date of loss", "reason": "r"} for f in key["facts"]])
            return json.dumps([{"n": 0, "supported": "yes", "evidence": "Date of loss: 03/14/2026"}])
        g = grade(claim, key, briefing, fake)
        self.assertEqual(len(calls), 2)
        self.assertIn("Second opinion", g["report"])
        rules = score_briefing(claim, key, briefing)
        diffs = compare_with_rules(rules["facts"], g["facts"])
        self.assertEqual([d["id"] for d in diffs], ["c0001-02"])  # model said found, rules did not


class RunAllTest(unittest.TestCase):
    def test_full_loop_with_a_fake_model_writes_files_and_a_summary(self):
        import tempfile

        def fake(system, user):
            return "## Claim summary\n- Something. [p.1]\n"
        fake.provider, fake.model = "test", "fake"
        with tempfile.TemporaryDirectory() as out, mock.patch("run_all.make_completer", return_value=fake):
            self.assertEqual(run_all.main(["--claims", "claim-02", "--out", out]), 0)
            for rel in ("briefings/claim-02.md", "scores/claim-02.json", "scores/claim-02.md", "summary.md"):
                self.assertTrue(os.path.exists(os.path.join(out, rel)), rel)
            with open(os.path.join(out, "summary.md")) as fh:
                self.assertIn("test / fake", fh.read())

    def test_without_a_key_it_refuses_and_writes_nothing(self):
        env = {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY")}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(run_all.main(["--model", "x", "--out", "/tmp/should-not-exist-claim-briefing"]), 2)
        self.assertFalse(os.path.exists("/tmp/should-not-exist-claim-briefing"))


if __name__ == "__main__":
    unittest.main()
