"""Stage 3: a tamper-evident audit log.

One JSON object per line. Each line holds the hash of the line before it (a "chain"), so changing, deleting or
reordering any earlier line breaks every hash after it. A small "head" file remembers the last hash, so cutting
lines off the end is noticed too. If an HMAC key is used (kept somewhere other than the log), a person who can edit
the files but does not have the key cannot rebuild a believable chain.

What the log holds: who asked, which claim, when, the decision, the model name, the redacted prompt that was
sent, the model's reply (still with tokens), and counts of what was hidden. What it never holds: the API key, the
token table (the real names), or any real personal detail. Writing fails, closed, if a forbidden value shows up.
"""
import datetime
import fcntl
import hashlib
import hmac
import json
import os

GENESIS = "0" * 64


class AuditError(RuntimeError):
    pass


def _canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":"))


def _hash(prev_hash, body):
    return hashlib.sha256((prev_hash + _canon(body)).encode()).hexdigest()


def _mac(key, digest):
    return hmac.new(key, digest.encode(), hashlib.sha256).hexdigest()


def scrub(text, forbidden):
    """Replace any forbidden value in text. Used on error messages before they are logged."""
    for f in forbidden:
        if f:
            text = text.replace(f, "[REMOVED]")
    return text


class AuditLog:
    def __init__(self, path, hmac_key=None, forbidden=(), clock=None):
        self.path = path
        self.head_path = path + ".head"
        self.key = hmac_key.encode() if isinstance(hmac_key, str) else hmac_key
        self.forbidden = [f for f in forbidden if f and len(f) >= 8]
        self.clock = clock or (lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
        d = os.path.dirname(os.path.abspath(path))
        os.makedirs(d, exist_ok=True)

    def append(self, event, **fields):
        """Add one record. Raises AuditError (and writes nothing) if it cannot be done safely."""
        record = {"event": event, "ts": self.clock()}
        record.update(fields)
        text = _canon(record)
        for f in self.forbidden:
            if f in text:
                raise AuditError("refusing to log: a forbidden value (for example the API key) is in the record")
        fd = os.open(self.path, os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)           # two runs at once cannot both extend the same line
            with os.fdopen(os.dup(fd), "r") as fh:
                last = None
                for last in fh:
                    pass
            if last:
                prev = json.loads(last)
                seq, prev_hash = prev["seq"] + 1, prev["hash"]
            else:
                seq, prev_hash = 1, GENESIS
            body = dict(record, seq=seq, prev_hash=prev_hash)
            entry = dict(body, hash=_hash(prev_hash, body))
            if self.key:
                entry["mac"] = _mac(self.key, entry["hash"])
            os.write(fd, (_canon(entry) + "\n").encode())
            os.fsync(fd)
            head = {"seq": seq, "hash": entry["hash"]}
            if self.key:
                head["mac"] = _mac(self.key, "head:%d:%s" % (seq, entry["hash"]))
            tmp = self.head_path + ".tmp"
            with open(tmp, "w") as fh:
                fh.write(_canon(head) + "\n")
            os.replace(tmp, self.head_path)
        finally:
            os.close(fd)
        return entry


def verify(path, hmac_key=None):
    """Return (ok, problems). Checks the chain, the optional MAC, and the head file."""
    key = hmac_key.encode() if isinstance(hmac_key, str) else hmac_key
    problems = []
    try:
        with open(path) as fh:
            lines = fh.read().split("\n")
    except FileNotFoundError:
        return False, ["log file is missing"]
    if lines and lines[-1] == "":
        lines.pop()
    prev_hash, last = GENESIS, None
    for i, line in enumerate(lines, 1):
        try:
            e = json.loads(line)
            body = {k: v for k, v in e.items() if k not in ("hash", "mac")}
            if e.get("seq") != i:
                problems.append("line %d: sequence number is %r, expected %d (line removed or moved?)" % (i, e.get("seq"), i))
            if e.get("prev_hash") != prev_hash:
                problems.append("line %d: does not link to the line before it" % i)
            if e.get("hash") != _hash(e.get("prev_hash", ""), body):
                problems.append("line %d: contents do not match their hash (edited?)" % i)
            if key and not hmac.compare_digest(str(e.get("mac", "")), _mac(key, str(e.get("hash")))):
                problems.append("line %d: signature (HMAC) does not match" % i)
            prev_hash, last = e.get("hash", ""), e
        except (ValueError, AttributeError, TypeError):
            problems.append("line %d: not valid JSON" % i)
            prev_hash = ""
    head_path = path + ".head"
    try:
        with open(head_path) as fh:
            head = json.loads(fh.read())
        if last is None or head.get("seq") != last.get("seq") or head.get("hash") != last.get("hash"):
            problems.append("head file does not match the last line (lines cut off the end?)")
        if key and not hmac.compare_digest(str(head.get("mac", "")), _mac(key, "head:%s:%s" % (head.get("seq"), head.get("hash")))):
            problems.append("head file signature (HMAC) does not match")
    except FileNotFoundError:
        problems.append("head file is missing")
    except ValueError:
        problems.append("head file is not valid JSON")
    return (not problems), problems
