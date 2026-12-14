"""Run the whole pipeline on every claim: briefing -> score -> results/.

    export OPENAI_API_KEY=...        (or ANTHROPIC_API_KEY)
    export BRIEFING_MODEL=<model name>
    python run_all.py [--llm-grade] [--claims claim-01 claim-02]

If no key is set this stops with a message. It never writes a briefing itself.
"""
import argparse
import json
import os
import sys

from cb.claim_file import load_claim
from cb.llm import NoKeyError, make_completer
from cb.llm_grade import compare_with_rules, grade
from cb.make_briefing import generate_briefing
from cb.score import load_key, render_report, score_briefing

HERE = os.path.dirname(os.path.abspath(__file__))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--claims", nargs="*", help="claim folder names, default all")
    ap.add_argument("--provider", choices=["openai", "anthropic", "gemini"])
    ap.add_argument("--model")
    ap.add_argument("--llm-grade", action="store_true", help="also ask a model to grade, shown beside the rules")
    ap.add_argument("--out", default=os.path.join(HERE, "results"))
    args = ap.parse_args(argv)
    try:
        complete = make_completer(args.provider, args.model)
    except NoKeyError as err:
        print("Cannot run the real pipeline: %s" % err, file=sys.stderr)
        return 2
    names = args.claims or sorted(d for d in os.listdir(os.path.join(HERE, "claims")) if d.startswith("claim-"))
    os.makedirs(os.path.join(args.out, "briefings"), exist_ok=True)
    os.makedirs(os.path.join(args.out, "scores"), exist_ok=True)
    rows = []
    for name in names:
        claim = load_claim(os.path.join(HERE, "claims", name))
        key = load_key(os.path.join(HERE, "answer_keys", name + ".json"))
        text, meta = generate_briefing(claim, complete)
        with open(os.path.join(args.out, "briefings", name + ".md"), "w", encoding="utf-8") as fh:
            fh.write(text)
        with open(os.path.join(args.out, "briefings", name + ".meta.json"), "w", encoding="utf-8") as fh:
            json.dump(meta, fh, indent=2)
        result = score_briefing(claim, key, text)
        if args.llm_grade:
            result["llm_grade"] = grade(claim, key, text, complete)
            result["llm_vs_rules_disagreements"] = compare_with_rules(result["facts"], result["llm_grade"]["facts"])
        with open(os.path.join(args.out, "scores", name + ".json"), "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2)
        with open(os.path.join(args.out, "scores", name + ".md"), "w", encoding="utf-8") as fh:
            fh.write(render_report(result, "%s %s" % (meta["provider"], meta["model"])))
        s = result["summary"]
        rows.append((name, s))
        print("%s: found %d/%d, right page %d/%d, hard issues %d" % (name, s["found"], s["key_facts"],
              s["found_with_correct_page"], s["key_facts"], s["hard_support_issues"]))
    total = lambda k: sum(r[1][k] for r in rows)
    summary = ["# Results summary", "", "Provider/model: %s / %s" % (complete.provider, complete.model), "",
               "| claim | key facts | found | right page | missed | hard issues | soft issues |", "|---|---|---|---|---|---|---|"]
    for name, s in rows:
        summary.append("| %s | %d | %d | %d | %d | %d | %d |" % (name, s["key_facts"], s["found"], s["found_with_correct_page"],
                       s["missed"], s["hard_support_issues"], s["soft_support_issues"]))
    summary.append("| **all** | %d | %d | %d | %d | %d | %d |" % tuple(total(k) for k in
                   ("key_facts", "found", "found_with_correct_page", "missed", "hard_support_issues", "soft_support_issues")))
    with open(os.path.join(args.out, "summary.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(summary) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
