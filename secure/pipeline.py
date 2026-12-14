"""The locked-down briefing pipeline. It grows one layer per stage (see docs/stages/).

Stage 1: hide personal details, brief, put names back.
Stage 2: check who is asking before anything else happens.
Stage 3: write every step to the tamper-evident log, and fail closed if the log cannot be written.
"""
import hashlib
import os
from dataclasses import dataclass, field

from cb.claim_file import load_claim
from cb.make_briefing import build_prompts, generate_briefing
from secure.access import AccessDenied, authorize
from secure.audit import scrub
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


def _logged(complete, audit, user, claim_id, counts):
    """Wrap the model call so the request is logged BEFORE it is sent and the reply right after."""
    provider, model = getattr(complete, "provider", "unknown"), getattr(complete, "model", "unknown")
    base = {"user": user, "claim_id": claim_id}

    def run(system, user_prompt):
        audit.append("request", provider=provider, model=model, redaction_counts=counts,
                     prompt={"system": system, "user": user_prompt},
                     prompt_sha256=hashlib.sha256((system + user_prompt).encode()).hexdigest(), **base)
        try:
            text = complete(system, user_prompt)
        except Exception as exc:
            audit.append("error", error=scrub("%s: %s" % (type(exc).__name__, str(exc)[:300]), audit.forbidden), **base)
            raise
        audit.append("response", provider=provider, model=model, response=text, **base)
        return text
    run.provider, run.model = provider, model
    return run


def brief_claim(claim_folder, complete, audit=None, user="unknown"):
    """Redact, brief, restore. Does not check who is asking. Call secure_brief instead."""
    claim = load_claim(claim_folder)
    redactor = Redactor(load_people(claim_folder))
    redacted_claim = redactor.redact_claim(claim)
    system, user_prompt = build_prompts(redacted_claim, TOKEN_NOTE)
    if audit is not None:
        complete = _logged(complete, audit, user, claim.claim_id, redactor.counts())
    redacted_text, meta = generate_briefing(redacted_claim, complete, TOKEN_NOTE)
    return SecureResult(
        claim_id=claim.claim_id, briefing=redactor.restore(redacted_text), redacted_briefing=redacted_text,
        system_prompt=system, user_prompt=user_prompt, meta=meta, redaction_counts=redactor.counts(), redactor=redactor)


def secure_brief(user, claim_id, complete, claims_root, access_config, audit):
    """Check access first, then redact and brief. Every step goes in the audit log."""
    decision = authorize(access_config, user, claim_id)
    audit.append("decision", user=str(user)[:80], claim_id=str(claim_id)[:80], allowed=decision.allowed, reason=decision.reason)
    if not decision.allowed:
        raise AccessDenied(decision)
    return brief_claim(os.path.join(claims_root, claim_id), complete, audit=audit, user=user)
