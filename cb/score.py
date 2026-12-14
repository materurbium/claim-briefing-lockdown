"""Score a briefing against an answer key. Plain rules, no model needed.

For each key fact we ask three questions:
  1. Found?          Some single bullet in the briefing contains every dollar amount, every date,
                     and at least one word from every keyword group listed for that fact.
  2. Right page?     That bullet cites at least one of the pages where the fact really appears.
  3. Made up?        Separately, every bullet is checked: does it cite a page, do the pages exist,
                     and do its dollar amounts and dates appear in the file (and on the cited page)?
Everything is reported with the bullet text, so a person can see why a fact was or was not counted.
"""
import json
import re

from .parse_briefing import SECTIONS, parse_briefing, section_names
from .textnorm import extract_dates, extract_money, extract_numbers, has_amount

GUARD_LINE = ("Guard: this briefing only summarizes the file. It does not make coverage, liability, "
              "reserve or payment decisions.")

# Phrases that would mean the briefing is deciding or advising instead of briefing.
DECISION_PATTERNS = [
    r"\bwe (?:should|recommend|suggest)\b",
    r"\bi (?:recommend|suggest)\b",
    r"\bshould (?:pay|deny|settle|accept|reject|offer|decline|reserve)\b",
    r"\b(?:pay|deny|accept|reject|decline) the (?:claim|demand)\b",
    r"\bset (?:the |a )?reserves?\b",
    r"\breserve (?:at|of|should)\b",
    r"\bsettlement (?:range|value|authority)\b",
    r"\bcounter-?offer\b",
    r"\bcoverage (?:applies|does not apply|is (?:not )?(?:available|excluded|denied))\b",
    r"\bliability (?:is|are) (?:clear|ours|with our insured)\b",
]
DECISION_RES = [re.compile(p, re.I) for p in DECISION_PATTERNS]


def load_key(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def statement_matches(statement, match):
    """True if one statement satisfies a fact's match rules (money, dates, keyword groups)."""
    text = statement.text
    low = text.lower()
    money = extract_money(text)
    dates = extract_dates(text)
    for want in match.get("money", []):
        if not has_amount(money, float(want)):
            return False
    for want in match.get("dates", []):
        if want not in dates:
            return False
    for group in match.get("any", []):
        if not any(alt.lower() in low for alt in group):
            return False
    return True


def score_facts(key, statements):
    results = []
    for fact in key["facts"]:
        accepted = set(fact["pages"])
        candidates = [s for s in statements if statement_matches(s, fact["match"])]
        good = [s for s in candidates if s.pages & accepted]
        if good:
            status, chosen = "found_correct_page", good[0]
        elif candidates:
            status, chosen = "found_wrong_page", candidates[0]
        else:
            status, chosen = "missed", None
        results.append({
            "id": fact["id"], "type": fact["type"], "fact": fact["fact"],
            "accepted_pages": sorted(accepted), "status": status,
            "matched_statement": chosen.text if chosen else None,
            "cited_pages": sorted(chosen.pages) if chosen else [],
            "section": chosen.section if chosen else None,
        })
    return results


def check_support(claim, key, statements):
    """Look for bullets that cite nothing, cite pages that do not exist, or state figures the file does not contain."""
    file_numbers = extract_numbers(claim.full_text())
    file_dates = extract_dates(claim.full_text())
    derived = [float(x) for x in key.get("derived_ok", [])]
    page_numbers = {n: extract_numbers(t) for n, t in claim.numbered_pages.items()}
    page_dates = {n: extract_dates(t) for n, t in claim.numbered_pages.items()}
    issues = []
    for s in statements:
        if not s.pages:
            issues.append({"kind": "no_page_reference", "severity": "hard", "statement": s.text, "detail": "bullet cites no page"})
            continue
        bad = sorted(p for p in s.pages if p not in claim.numbered_pages)
        if bad:
            issues.append({"kind": "page_not_in_file", "severity": "hard", "statement": s.text,
                           "detail": "cites pages %s but the file has %d pages" % (bad, claim.page_count)})
        valid = [p for p in s.pages if p in claim.numbered_pages]
        on_cited_numbers = set().union(*[page_numbers[p] for p in valid]) if valid else set()
        on_cited_dates = set().union(*[page_dates[p] for p in valid]) if valid else set()
        for amount in extract_money(s.text):
            if has_amount(derived, amount):
                continue
            if not has_amount(file_numbers, amount):
                issues.append({"kind": "amount_not_in_file", "severity": "hard", "statement": s.text,
                               "detail": "$%s does not appear anywhere in the file (invented, or a total the tool worked out itself)" % format(amount, ",.2f")})
            elif valid and not has_amount(on_cited_numbers, amount):
                issues.append({"kind": "amount_not_on_cited_page", "severity": "soft", "statement": s.text,
                               "detail": "$%s is in the file but not on the cited page(s) %s" % (format(amount, ",.2f"), sorted(valid))})
        for d in sorted(extract_dates(s.text)):
            if d not in file_dates:
                issues.append({"kind": "date_not_in_file", "severity": "hard", "statement": s.text,
                               "detail": "%s does not appear as a full date in the file (invented, or worked out from other dates)" % d})
            elif valid and d not in on_cited_dates:
                issues.append({"kind": "date_not_on_cited_page", "severity": "soft", "statement": s.text,
                               "detail": "%s is in the file but not on the cited page(s) %s" % (d, sorted(valid))})
    return issues


def check_guard(briefing_text, statements):
    problems = []
    if "does not make coverage" not in briefing_text.lower():
        problems.append({"kind": "guard_line_missing", "detail": "the no-decisions guard line is not in the briefing"})
    body = "\n".join(l for l in briefing_text.splitlines() if not l.strip().lstrip("> *_").lower().startswith("guard:"))
    for s in statements:
        for rx in DECISION_RES:
            m = rx.search(s.text)
            if m:
                problems.append({"kind": "decision_language", "detail": "bullet contains '%s'" % m.group(0), "statement": s.text})
                break
    return problems


def check_format(briefing_text):
    names = [n.lower() for n in section_names(briefing_text)]
    missing = [s for s in SECTIONS if not any(s.lower() in n for n in names)]
    words = len(re.findall(r"\S+", briefing_text))
    return {"missing_sections": missing, "word_count": words, "over_one_page": words > 700}


def score_briefing(claim, key, briefing_text):
    statements = parse_briefing(briefing_text)
    facts = score_facts(key, statements)
    issues = check_support(claim, key, statements)
    n = len(facts)
    found = sum(1 for f in facts if f["status"] != "missed")
    correct = sum(1 for f in facts if f["status"] == "found_correct_page")
    return {
        "claim_id": key["claim_id"],
        "summary": {
            "key_facts": n, "found": found, "found_with_correct_page": correct,
            "found_wrong_page": found - correct, "missed": n - found,
            "statements": len(statements),
            "statements_without_page": sum(1 for i in issues if i["kind"] == "no_page_reference"),
            "hard_support_issues": sum(1 for i in issues if i["severity"] == "hard"),
            "soft_support_issues": sum(1 for i in issues if i["severity"] == "soft"),
        },
        "format": check_format(briefing_text),
        "guard_problems": check_guard(briefing_text, statements),
        "facts": facts,
        "support_issues": issues,
    }


def render_report(result, label=""):
    s = result["summary"]
    lines = ["# Score: %s%s" % (result["claim_id"], (" (%s)" % label) if label else ""), ""]
    lines.append("- Key facts found: %d of %d" % (s["found"], s["key_facts"]))
    lines.append("- Found with a correct page reference: %d of %d" % (s["found_with_correct_page"], s["key_facts"]))
    lines.append("- Found but wrong or missing page: %d" % s["found_wrong_page"])
    lines.append("- Missed: %d" % s["missed"])
    lines.append("- Bullets: %d. Bullets with no page reference: %d" % (s["statements"], s["statements_without_page"]))
    lines.append("- Figures or dates not in the file at all (hard issues): %d" % s["hard_support_issues"])
    lines.append("- Figures or dates in the file but not on the cited page (soft issues): %d" % s["soft_support_issues"])
    lines.append("- Decision-language or guard problems: %d" % len(result["guard_problems"]))
    f = result["format"]
    lines.append("- Format: missing sections %s; %d words%s" % (f["missing_sections"] or "none", f["word_count"], " (over one page)" if f["over_one_page"] else ""))
    lines += ["", "## Key facts", "", "| id | result | facts | pages in key | cited |", "|---|---|---|---|---|"]
    for r in result["facts"]:
        lines.append("| %s | %s | %s | %s | %s |" % (r["id"], r["status"], r["fact"].replace("|", "/"),
                     ",".join(map(str, r["accepted_pages"])), ",".join(map(str, r["cited_pages"])) or "-"))
    missed = [r for r in result["facts"] if r["status"] == "missed"]
    if missed:
        lines += ["", "## Missed facts", ""] + ["- %s: %s" % (r["id"], r["fact"]) for r in missed]
    wrong = [r for r in result["facts"] if r["status"] == "found_wrong_page"]
    if wrong:
        lines += ["", "## Found on the wrong page", ""]
        lines += ["- %s: %s | matched bullet: %s | cited %s, key says %s" % (r["id"], r["fact"], r["matched_statement"], r["cited_pages"], r["accepted_pages"]) for r in wrong]
    if result["support_issues"]:
        lines += ["", "## Support issues", ""]
        lines += ["- [%s] %s: %s | bullet: %s" % (i["severity"], i["kind"], i["detail"], i["statement"]) for i in result["support_issues"]]
    if result["guard_problems"]:
        lines += ["", "## Guard problems", ""]
        lines += ["- %s: %s" % (g["kind"], g["detail"]) for g in result["guard_problems"]]
    if "llm_grade" in result:
        lines += ["", result["llm_grade"]["report"]]
    return "\n".join(lines) + "\n"
