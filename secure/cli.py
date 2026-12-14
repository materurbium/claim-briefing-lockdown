"""Command line for the locked-down version.

  python3 -m secure.cli brief --user adjuster_pat --claim claim-01 --out results/secure_run
  python3 -m secure.cli verify

The API key is read from the GEMINI_API_KEY (or other provider) environment variable. It is never printed or logged.
Private files (the token table, the log signing key, the audit log) go in secure_data/, which git ignores.
"""
import argparse
import os
import secrets
import sys

from cb.llm import make_completer
from secure.access import AccessDenied, load_config
from secure.audit import AuditLog, verify
from secure.pipeline import secure_brief

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "secure_data")


def hmac_key():
    path = os.path.join(DATA, "audit_hmac_key")
    if not os.path.exists(path):
        os.makedirs(DATA, exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as fh:
            fh.write(secrets.token_hex(32))
    with open(path) as fh:
        return fh.read().strip()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("brief")
    b.add_argument("--user", required=True)
    b.add_argument("--claim", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--provider", choices=["openai", "anthropic", "gemini"])
    b.add_argument("--model")
    b.add_argument("--claims-root", default=os.path.join(ROOT, "claims"))
    b.add_argument("--config", default=os.path.join(ROOT, "config", "assignments.json"))
    b.add_argument("--log", default=os.path.join(DATA, "audit.jsonl"))
    v = sub.add_parser("verify")
    v.add_argument("--log", default=os.path.join(DATA, "audit.jsonl"))
    a = ap.parse_args(argv)

    if a.cmd == "verify":
        ok, problems = verify(a.log, hmac_key())
        print("audit log OK" if ok else "audit log FAILED")
        for p in problems:
            print(" -", p)
        return 0 if ok else 1

    complete = make_completer(a.provider, a.model)
    key_values = [os.environ.get(k, "").strip() for k in ("GEMINI_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY")]
    audit = AuditLog(a.log, hmac_key=hmac_key(), forbidden=key_values)
    try:
        res = secure_brief(a.user, a.claim, complete, a.claims_root, load_config(a.config), audit)
    except AccessDenied as exc:
        print(str(exc), file=sys.stderr)
        return 2
    os.makedirs(a.out, exist_ok=True)
    final = os.path.join(a.out, "%s-briefing.md" % res.claim_id)
    with open(final, "w") as fh:
        fh.write(res.briefing)
    with open(os.path.join(a.out, "%s-briefing.as-the-model-wrote-it.md" % res.claim_id), "w") as fh:
        fh.write(res.redacted_briefing)
    res.redactor.save_mapping(os.path.join(DATA, "mapping_%s.json" % res.claim_id))
    print("wrote", final)
    print("hidden items:", res.redaction_counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
