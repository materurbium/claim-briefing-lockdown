"""Read one claim folder, ask a model for a one-page briefing, save it.

    python -m cb.make_briefing claims/claim-01 --out results/briefings/claim-01.md --model <model name>

The tool only briefs. It never says whether to pay or deny, never sets a reserve, and the guard line
is added by this program (not left to the model).
"""
import argparse
import datetime
import hashlib
import json
import os
import sys

from .claim_file import load_claim
from .llm import NoKeyError, make_completer
from .score import GUARD_LINE

SYSTEM = """You write one-page briefings of insurance claim files for a claims adjuster.
You ONLY brief. You never say whether to pay, deny, settle, or what to offer. You never set or suggest a reserve.
You never say whether coverage applies or who is at fault. If the file itself says something about those
things, you may report that the file says it, with the page, but you take no position.

Rules:
- Use only what is written in the file. Do not guess and do not fill gaps.
- Every bullet ends with a page reference like [p.7] or [p.3, p.12]. Cite the page where the fact appears.
- Copy dollar amounts exactly as written in the file ($4,870.00). Write dates with the year, like March 14, 2026.
- If you add numbers up, say "my sum" and cite the pages of every number used. Prefer to quote totals the file already gives.
- Point out duplicated bills, mismatched dates, gaps in treatment, things one document says that another contradicts,
  and anything mentioned only once that matters. Give both pages for a contradiction.
- Keep it to about 450 words. Short bullets. Plain language."""

FORMAT = """Write the briefing in exactly this markdown format, with these five headings in this order:

## Claim summary
- (who, what happened, injuries, who is handling it) [p.N]

## Key dates and deadlines
- (date of loss, treatment dates, demand dates, deadlines with the exact time if given) [p.N]

## Money asked vs documented
- (amount demanded, amounts claimed, amounts the file's own bills support, differences, liens) [p.N]

## Contradictions and gaps
- (conflicts between documents, duplicated bills, gaps in treatment, missing records) [p.N]

## Open questions for the adjuster
- (questions about what the file does not answer. Questions only. No advice.) [p.N]
"""


def build_prompts(claim, system_extra="", wrap=None):
    system = SYSTEM + ("\n\n" + system_extra.strip() if system_extra.strip() else "")
    text = claim.render_for_prompt()
    if wrap is not None:          # the locked-down version marks where the file starts and ends
        text = wrap(text)
    user = ("Claim folder: %s (%d pages)\n\n%s\n\n---\n\n%s\nBrief this claim file now.\n"
            % (claim.claim_id, claim.page_count, text, FORMAT))
    return system, user


def generate_briefing(claim, complete, system_extra="", wrap=None):
    system, user = build_prompts(claim, system_extra, wrap)
    raw = complete(system, user)
    body = raw.strip()
    # Drop code fences if the model wrapped the answer.
    if body.startswith("```"):
        body = body.strip("`").strip()
        if body.lower().startswith("markdown"):
            body = body[8:].strip()
    header = "# Claim briefing: %s\n\n> %s\n\n" % (claim.claim_id, GUARD_LINE)
    meta = {
        "claim_id": claim.claim_id, "pages_in_file": claim.page_count,
        "provider": getattr(complete, "provider", "unknown"), "model": getattr(complete, "model", "unknown"),
        "prompt_sha256": hashlib.sha256((system + user).encode()).hexdigest(),
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "words": len(body.split()),
    }
    return header + body + "\n", meta


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("claim_folder")
    ap.add_argument("--out", required=True, help="where to write the briefing (.md)")
    ap.add_argument("--provider", choices=["openai", "anthropic", "gemini"])
    ap.add_argument("--model", help="model name (or set BRIEFING_MODEL)")
    args = ap.parse_args(argv)
    try:
        complete = make_completer(args.provider, args.model)
    except NoKeyError as err:
        print("Cannot run: %s" % err, file=sys.stderr)
        return 2
    claim = load_claim(args.claim_folder)
    text, meta = generate_briefing(claim, complete)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(text)
    with open(os.path.splitext(args.out)[0] + ".meta.json", "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
    print("wrote %s (%d words)" % (args.out, meta["words"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
