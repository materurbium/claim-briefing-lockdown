"""Shared test helpers."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CANNED_BRIEFING = """## Claim summary
- Something happened. [p.1]

## Key dates and deadlines
- A date. [p.1]

## Money asked vs documented
- Some money. [p.1]

## Contradictions and gaps
- A gap. [p.1]

## Open questions for the adjuster
- A question? [p.1]
"""


class RecordingModel:
    """A fake model. It records exactly what it was sent and answers with canned text (or a function of the prompt)."""

    def __init__(self, reply=CANNED_BRIEFING):
        self.reply, self.calls = reply, []
        self.provider, self.model = "fake", "fake-model"

    def __call__(self, system, user):
        self.calls.append((system, user))
        return self.reply(system, user) if callable(self.reply) else self.reply

    @property
    def payload(self):
        return "\n".join(s + "\n" + u for s, u in self.calls)


def claim_dir(n):
    return os.path.join(ROOT, "claims", "claim-%02d" % n)


def seeds(n):
    from secure.exposure import load_seeds
    return load_seeds(os.path.join(ROOT, "tests", "seeds", "claim-%02d.json" % n))


def temp_audit(**kw):
    import tempfile
    from secure.audit import AuditLog
    return AuditLog(os.path.join(tempfile.mkdtemp(), "audit.jsonl"), **kw)
