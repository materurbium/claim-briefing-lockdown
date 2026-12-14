"""Stage 2: who may brief which claim. Default is NO.

This runs before the claim file is even opened and before any model call.
It does not sign anyone in. It trusts the user name it is given. A real deployment would get that name from
company sign-in (SSO) and the assignments from the claim system.
"""
import json
import os
import re
from dataclasses import dataclass

CLAIM_ID_RE = re.compile(r"^claim-\d{2,4}$")


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str          # short code for the log
    user: str
    claim_id: str
    role: str = ""


def load_config(path):
    with open(path) as fh:
        return json.load(fh)


def authorize(config, user, claim_id):
    """Return a Decision. Anything not clearly allowed is refused."""
    user = user if isinstance(user, str) else ""
    claim_id = claim_id if isinstance(claim_id, str) else ""
    if not CLAIM_ID_RE.match(claim_id):          # also blocks things like ../claims/claim-01
        return Decision(False, "bad_claim_id", user, claim_id)
    entry = config.get("users", {}).get(user)
    if not entry:
        return Decision(False, "unknown_user", user, claim_id)
    role = entry.get("role", "")
    known_claims = config.get("assignments", {})
    if claim_id not in known_claims:
        return Decision(False, "claim_not_assigned_to_anyone" if role != "supervisor" else "unknown_claim", user, claim_id, role)
    if role == "supervisor":
        return Decision(True, "supervisor", user, claim_id, role)
    if role == "adjuster" and user in known_claims[claim_id]:
        return Decision(True, "assigned_adjuster", user, claim_id, role)
    return Decision(False, "not_assigned", user, claim_id, role)


class AccessDenied(Exception):
    """Raised before anything is read or sent. The message is the same for every kind of refusal, so it does not
    tell the caller whether a claim exists."""

    def __init__(self, decision):
        super().__init__("Access denied: you are not assigned to this claim.")
        self.decision = decision
