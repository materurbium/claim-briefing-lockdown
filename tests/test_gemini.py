import os
import unittest

from cb import llm


class FakePost:
    """Stands in for the network. Records what would have been sent."""

    def __init__(self, reply=None, errors=()):
        self.reply, self.errors, self.calls = reply, list(errors), []

    def __call__(self, url, headers, body, timeout=0):
        self.calls.append((url, headers, body))
        if self.errors:
            raise self.errors.pop(0)
        return self.reply


def ok_reply(text="hello"):
    return {"candidates": [{"content": {"parts": [{"text": text}]}}]}


class GeminiTest(unittest.TestCase):
    def test_gemini_is_picked_when_only_its_key_is_set(self):
        self.assertEqual(llm.available_provider({"GEMINI_API_KEY": "k"}), "gemini")
        self.assertEqual(llm.available_provider({"GEMINI_API_KEY": "k", "OPENAI_API_KEY": "o"}), "openai")
        self.assertEqual(llm.available_provider({"GEMINI_API_KEY": "k", "OPENAI_API_KEY": "o", "BRIEFING_PROVIDER": "gemini"}), "gemini")

    def test_request_shape_and_key_in_header_not_url(self):
        post = FakePost(ok_reply())
        c = llm.make_completer(env={"GEMINI_API_KEY": "gk-secret"}, model="gemini-test", post=post)
        self.assertEqual(c("sys", "usr"), "hello")
        url, headers, body = post.calls[0]
        self.assertEqual(url, "https://generativelanguage.googleapis.com/v1beta/models/gemini-test:generateContent")
        self.assertNotIn("gk-secret", url)
        self.assertEqual(headers["x-goog-api-key"], "gk-secret")
        self.assertEqual(body["systemInstruction"]["parts"][0]["text"], "sys")
        self.assertEqual(body["contents"][0]["parts"][0]["text"], "usr")
        self.assertEqual((c.provider, c.model), ("gemini", "gemini-test"))

    def test_thought_parts_are_skipped(self):
        post = FakePost({"candidates": [{"content": {"parts": [{"text": "thinking", "thought": True}, {"text": "real"}]}}]})
        c = llm.make_completer(env={"GEMINI_API_KEY": "k"}, model="m", post=post)
        self.assertEqual(c("s", "u"), "real")

    def test_empty_answer_raises(self):
        post = FakePost({"promptFeedback": {"blockReason": "SAFETY"}})
        c = llm.make_completer(env={"GEMINI_API_KEY": "k"}, model="m", post=post)
        with self.assertRaises(RuntimeError):
            c("s", "u")


class RetryTest(unittest.TestCase):
    def test_rate_limit_is_retried_then_succeeds(self):
        waits = []
        post = FakePost(ok_reply("fine"), errors=[llm.ApiError(429, "rate"), llm.ApiError(503, "busy")])
        out = llm.post_with_retries(post, "u", {}, {}, sleep=waits.append)
        self.assertEqual(out, ok_reply("fine"))
        self.assertEqual(waits, [10, 20])
        self.assertEqual(len(post.calls), 3)

    def test_billing_or_bad_request_is_not_retried(self):
        for status in (400, 402, 403):
            post = FakePost(ok_reply(), errors=[llm.ApiError(status, "no")])
            with self.assertRaises(llm.ApiError):
                llm.post_with_retries(post, "u", {}, {}, sleep=lambda s: None)
            self.assertEqual(len(post.calls), 1)

    def test_gives_up_after_tries(self):
        post = FakePost(ok_reply(), errors=[llm.ApiError(429, "rate")] * 3)
        with self.assertRaises(llm.ApiError):
            llm.post_with_retries(post, "u", {}, {}, tries=3, sleep=lambda s: None)
        self.assertEqual(len(post.calls), 3)


if __name__ == "__main__":
    unittest.main()


class SalvageTest(unittest.TestCase):
    def test_cut_off_array_keeps_complete_objects(self):
        from cb.llm_grade import extract_json
        cut = '```json\n[\n {"id": "a", "found": true},\n {"id": "b", "found": false},\n {"id": "c", "quo'
        self.assertEqual([o["id"] for o in extract_json(cut)], ["a", "b"])

    def test_complete_array_is_unchanged(self):
        from cb.llm_grade import extract_json
        self.assertEqual(extract_json('[{"id": "a"}]'), [{"id": "a"}])
