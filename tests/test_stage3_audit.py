"""Stage 3: the audit log. Editing, deleting, reordering or cutting it is detected."""
import json
import os
import tempfile
import threading
import unittest

from secure.access import AccessDenied, load_config
from secure.audit import AuditError, AuditLog, GENESIS, _canon, _hash, _mac, scrub, verify
from secure.exposure import count, exposure
from secure.pipeline import secure_brief
from tests.helpers import ROOT, RecordingModel, claim_dir, seeds, temp_audit

CONFIG = load_config(os.path.join(ROOT, "config", "assignments.json"))
CLAIMS = os.path.join(ROOT, "claims")
KEY = "test-hmac-key-not-a-real-secret"


def make_log(n=5, key=None):
    log = temp_audit(hmac_key=key)
    for i in range(n):
        log.append("note", user="u", claim_id="claim-01", text="line %d" % i)
    return log


def read_lines(path):
    with open(path) as fh:
        return fh.read().split("\n")[:-1]


def write_lines(path, lines):
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


class TamperTest(unittest.TestCase):
    def test_clean_log_verifies(self):
        ok, problems = verify(make_log().path)
        self.assertTrue(ok, problems)

    def test_BEFORE_a_plain_log_would_not_notice_an_edit(self):
        # A plain text log has nothing to compare against: this is why the chain exists.
        p = os.path.join(tempfile.mkdtemp(), "plain.log")
        write_lines(p, ["alice briefed claim-01"])
        write_lines(p, ["bob briefed claim-01"])
        self.assertEqual(read_lines(p), ["bob briefed claim-01"])   # nothing can say it changed

    def test_AFTER_editing_one_line_is_detected(self):
        log = make_log()
        lines = read_lines(log.path)
        lines[2] = lines[2].replace("line 2", "line X")
        write_lines(log.path, lines)
        ok, problems = verify(log.path)
        self.assertFalse(ok)
        self.assertTrue(any(p.startswith("line 3:") and "edited" in p for p in problems), problems)

    def test_changing_who_asked_is_detected(self):
        log = make_log()
        lines = read_lines(log.path)
        e = json.loads(lines[1]); e["user"] = "someone_else"; lines[1] = json.dumps(e)
        write_lines(log.path, lines)
        self.assertFalse(verify(log.path)[0])

    def test_deleting_a_middle_line_is_detected(self):
        log = make_log()
        lines = read_lines(log.path)
        del lines[1]
        write_lines(log.path, lines)
        self.assertFalse(verify(log.path)[0])

    def test_reordering_is_detected(self):
        log = make_log()
        lines = read_lines(log.path)
        lines[1], lines[2] = lines[2], lines[1]
        write_lines(log.path, lines)
        self.assertFalse(verify(log.path)[0])

    def test_cutting_lines_off_the_end_is_detected_by_the_head_file(self):
        log = make_log()
        write_lines(log.path, read_lines(log.path)[:-2])
        ok, problems = verify(log.path)
        self.assertFalse(ok)
        self.assertTrue(any("head file" in p for p in problems), problems)

    def test_garbage_and_missing_pieces_are_detected(self):
        log = make_log()
        lines = read_lines(log.path)
        lines[3] = "not json at all"
        write_lines(log.path, lines)
        self.assertFalse(verify(log.path)[0])
        log2 = make_log()
        os.remove(log2.head_path)
        self.assertFalse(verify(log2.path)[0])
        self.assertFalse(verify(os.path.join(tempfile.mkdtemp(), "nope.jsonl"))[0])


def rebuild_chain(path, edit, key=None, fix_head=True):
    """What a careful attacker does: edit a line, then recompute every hash after it."""
    prev, out = GENESIS, []
    for i, line in enumerate(read_lines(path), 1):
        e = json.loads(line)
        for k in ("hash", "mac"):
            e.pop(k, None)
        if i == 2:
            edit(e)
        e["prev_hash"] = prev
        e["hash"] = _hash(prev, {k: v for k, v in e.items() if k != "hash"})
        if key:
            e["mac"] = _mac(key.encode(), e["hash"])   # only possible if the attacker had the key
        prev = e["hash"]
        out.append(_canon(e))
    write_lines(path, out)
    if fix_head:
        last = json.loads(out[-1])
        with open(path + ".head", "w") as fh:
            fh.write(_canon({"seq": last["seq"], "hash": last["hash"]}) + "\n")


class SkilledAttackerTest(unittest.TestCase):
    def test_without_a_key_a_full_rebuild_passes__this_is_the_known_limit(self):
        log = make_log()
        rebuild_chain(log.path, lambda e: e.update(text="rewritten"))
        self.assertTrue(verify(log.path)[0])     # honest: a plain hash chain cannot stop this

    def test_with_a_key_the_same_rebuild_is_detected(self):
        log = make_log(key=KEY)
        rebuild_chain(log.path, lambda e: e.update(text="rewritten"))
        ok, problems = verify(log.path, hmac_key=KEY)
        self.assertFalse(ok)
        self.assertTrue(any("HMAC" in p for p in problems), problems)

    def test_with_a_key_a_clean_log_verifies_and_the_wrong_key_does_not(self):
        log = make_log(key=KEY)
        self.assertTrue(verify(log.path, hmac_key=KEY)[0])
        self.assertFalse(verify(log.path, hmac_key="a-different-key-entirely")[0])


class SafetyTest(unittest.TestCase):
    def test_the_log_refuses_to_store_a_forbidden_value(self):
        fake_key = "FAKEKEY.notarealkey-0123456789"
        log = temp_audit(forbidden=[fake_key])
        with self.assertRaises(AuditError):
            log.append("note", text="oops " + fake_key)
        self.assertFalse(os.path.exists(log.path) and os.path.getsize(log.path) > 0)

    def test_scrub_removes_forbidden_values_from_error_text(self):
        self.assertEqual(scrub("bad key FAKEKEY.abcdefgh1234 here", ["FAKEKEY.abcdefgh1234"]), "bad key [REMOVED] here")

    def test_a_model_error_is_logged_without_the_key(self):
        fake_key = "FAKEKEY.notarealkey-0123456789"
        log = temp_audit(forbidden=[fake_key])

        def boom(system, user):
            raise RuntimeError("HTTP 400 for key " + fake_key)
        boom.provider, boom.model = "fake", "fake-model"
        with self.assertRaises(RuntimeError):
            secure_brief("adjuster_pat", "claim-01", boom, CLAIMS, CONFIG, log)
        text = " ".join(read_lines(log.path))
        self.assertNotIn(fake_key, text)
        self.assertIn('"event":"error"', text)
        self.assertTrue(verify(log.path)[0])

    def test_file_is_owner_only(self):
        log = make_log(1)
        self.assertEqual(oct(os.stat(log.path).st_mode & 0o777), "0o600")

    def test_two_writers_at_once_still_make_one_clean_chain(self):
        path = os.path.join(tempfile.mkdtemp(), "audit.jsonl")

        def work(name):
            log = AuditLog(path)
            for i in range(15):
                log.append("note", who=name, i=i)
        threads = [threading.Thread(target=work, args=("t%d" % k,)) for k in range(4)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        ok, problems = verify(path)
        self.assertTrue(ok, problems)
        self.assertEqual(len(read_lines(path)), 60)


class PipelineLogTest(unittest.TestCase):
    def test_a_briefing_leaves_decision_request_and_response(self):
        log = temp_audit()
        model = RecordingModel()
        secure_brief("adjuster_pat", "claim-01", model, CLAIMS, CONFIG, log)
        events = [json.loads(l) for l in read_lines(log.path)]
        self.assertEqual([e["event"] for e in events], ["decision", "request", "response", "output_check"])
        req = events[1]
        self.assertEqual((req["user"], req["claim_id"], req["model"], req["provider"]), ("adjuster_pat", "claim-01", "fake-model", "fake"))
        self.assertIn("system", req["prompt"])
        self.assertEqual(req["prompt"]["user"], model.calls[0][1])          # the log holds exactly what was sent
        self.assertIn("Claim summary", events[2]["response"])
        self.assertTrue(verify(log.path)[0])

    def test_the_log_holds_no_personal_details_on_any_claim(self):
        users = {1: "adjuster_pat", 2: "morgan", 3: "quinn", 4: "sam"}
        for n in (1, 2, 3, 4):
            log = temp_audit()
            secure_brief(users[n], "claim-%02d" % n, RecordingModel(), CLAIMS, CONFIG, log)
            # The login name of the person who asked is meant to be in the log (it is the point of a log),
            # so it is set aside. Everything else must be free of personal details.
            events = [json.loads(l) for l in read_lines(log.path)]
            for e in events:
                e.pop("user", None)
            self.assertEqual(count(exposure(json.dumps(events), seeds(n))), 0, n)

    def test_a_refusal_is_logged_with_no_claim_content(self):
        log = temp_audit()
        model = RecordingModel()
        with self.assertRaises(AccessDenied):
            secure_brief("adjuster_pat", "claim-02", model, CLAIMS, CONFIG, log)
        events = [json.loads(l) for l in read_lines(log.path)]
        self.assertEqual(len(events), 1)
        self.assertEqual((events[0]["event"], events[0]["allowed"], events[0]["reason"]), ("decision", False, "not_assigned"))
        self.assertNotIn("prompt", events[0])
        self.assertEqual(model.calls, [])

    def test_if_the_log_cannot_be_written_nothing_is_sent_to_the_model(self):
        folder = tempfile.mkdtemp()
        log = AuditLog(os.path.join(folder, "audit.jsonl"))
        os.makedirs(log.path)               # a folder where the file should be: every write fails
        model = RecordingModel()
        with self.assertRaises(Exception):
            secure_brief("adjuster_pat", "claim-01", model, CLAIMS, CONFIG, log)
        self.assertEqual(model.calls, [])


if __name__ == "__main__":
    unittest.main()
