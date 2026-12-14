"""The locked-down briefing pipeline. It grows one layer per stage (see docs/stages/).

Stage 1: hide personal details, brief, put names back.
"""
from dataclasses import dataclass, field

from cb.claim_file import load_claim
from cb.make_briefing import build_prompts, generate_briefing
from secure.prompts import TOKEN_NOTE
from secure.redact import Redactor, load_people


@dataclass
class SecureResult:
    claim_id: str
    briefing: str                 # final text for the authorized adjuster (names put back)
    redacted_briefing: str        # exactly what the model returned, with tokens
    system_prompt: str            # exactly what was sent
    user_prompt: str
    meta: dict
    redaction_counts: dict
    redactor: Redactor = field(repr=False, default=None)


def brief_claim(claim_folder, complete):
    claim = load_claim(claim_folder)
    redactor = Redactor(load_people(claim_folder))
    redacted_claim = redactor.redact_claim(claim)
    system, user = build_prompts(redacted_claim, TOKEN_NOTE)
    redacted_text, meta = generate_briefing(redacted_claim, complete, TOKEN_NOTE)
    return SecureResult(
        claim_id=claim.claim_id, briefing=redactor.restore(redacted_text), redacted_briefing=redacted_text,
        system_prompt=system, user_prompt=user, meta=meta, redaction_counts=redactor.counts(), redactor=redactor)
