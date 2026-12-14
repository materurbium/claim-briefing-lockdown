"""Score one briefing file against the answer key.

    python -m cb.score_cli claims/claim-01 path/to/briefing.md --label "TEST FIXTURE" --out results/fixture_demo

The answer key is answer_keys/<claim folder name>.json. Add --llm-grade to also get a model's second opinion
(needs OPENAI_API_KEY or ANTHROPIC_API_KEY and --model or BRIEFING_MODEL).
"""
import argparse
import json
import os
import sys

from .claim_file import load_claim
from .llm import NoKeyError, make_completer
from .llm_grade import compare_with_rules, grade
from .score import load_key, render_report, score_briefing

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("claim_folder")
    ap.add_argument("briefing")
    ap.add_argument("--label", default="")
    ap.add_argument("--out", help="folder for score.json and score.md (default: print only)")
    ap.add_argument("--llm-grade", action="store_true")
    ap.add_argument("--provider", choices=["openai", "anthropic", "gemini"])
    ap.add_argument("--model")
    args = ap.parse_args(argv)
    claim = load_claim(args.claim_folder)
    key = load_key(os.path.join(ROOT, "answer_keys", claim.claim_id + ".json"))
    with open(args.briefing, encoding="utf-8") as fh:
        text = fh.read()
    result = score_briefing(claim, key, text)
    result["label"] = args.label
    if args.llm_grade:
        try:
            complete = make_completer(args.provider, args.model)
        except NoKeyError as err:
            print("Cannot run the model grader: %s" % err, file=sys.stderr)
            return 2
        result["llm_grade"] = grade(claim, key, text, complete)
        result["llm_vs_rules_disagreements"] = compare_with_rules(result["facts"], result["llm_grade"]["facts"])
    report = render_report(result, args.label)
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, claim.claim_id + ".score.json"), "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2)
        with open(os.path.join(args.out, claim.claim_id + ".score.md"), "w", encoding="utf-8") as fh:
            fh.write(report)
    print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
