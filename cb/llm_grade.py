"""Optional second opinion from a model, always shown with its evidence.

The plain rules in score.py are the main score. This grader can disagree with them, for example when a
fact is worded in a way the keyword rules did not expect. Every verdict comes with a quote from the
briefing (for key facts) or from the cited pages (for support checks), so a person can check it.
The grader never changes the rule-based numbers. It adds a second column.
"""
import json
import re

from .parse_briefing import parse_briefing

SYSTEM = ("You are a careful grader. You compare an insurance claim briefing to facts from an answer key and to the "
          "claim file. Answer ONLY with JSON. Quote exact words from the text you are given as evidence. "
          "If you cannot quote evidence, say not found.")


def extract_json(text):
    """Pull the first JSON array or object out of a model reply.

    If the reply was cut off (the model ran out of output room), the objects that did arrive are kept
    and the rest are simply missing, so a cut-off reply does not stop the run."""
    text = text.strip()
    salvaged = _salvage_objects(text)
    if salvaged is not None:
        return salvaged
    for opener, closer in (("[", "]"), ("{", "}")):
        start, end = text.find(opener), text.rfind(closer)
        if start != -1 and end > start:
            try:
                return json.loads(text[start:end + 1])
            except ValueError:
                continue
    raise ValueError("no JSON found in grader reply")


def _salvage_objects(text):
    """If text holds a JSON array that does not parse, return the complete objects inside it. None if it parses or is not an array."""
    start = text.find("[")
    if start == -1:
        return None
    end = text.rfind("]")
    if end > start:
        try:
            json.loads(text[start:end + 1])
            return None
        except ValueError:
            pass
    decoder = json.JSONDecoder()
    out, i = [], start + 1
    while True:
        j = text.find("{", i)
        if j == -1:
            break
        try:
            obj, nxt = decoder.raw_decode(text, j)
        except ValueError:
            break
        out.append(obj)
        i = nxt
    return out or None


def grade_facts(claim, key, briefing_text, complete):
    """Ask: does the briefing state each key fact, and does it cite one of the right pages?"""
    items = []
    for f in key["facts"]:
        ev = "; ".join("p.%d: %s" % (e["page"], e["text"]) for e in f["evidence"])
        items.append({"id": f["id"], "fact": f["fact"], "right_pages": f["pages"], "evidence_in_file": ev})
    user = ("BRIEFING:\n%s\n\nKEY FACTS (JSON):\n%s\n\n"
            "For each key fact return an object with: id, found (true/false: the briefing states this fact, "
            "even in different words), page_ok (true/false: the same bullet cites one of right_pages), "
            "quote (exact words from the briefing, or empty), reason (one short sentence). "
            "Return a JSON array, one object per key fact, in order."
            % (briefing_text, json.dumps(items, indent=1)))
    rows = extract_json(complete(SYSTEM, user))
    return {r["id"]: r for r in rows if isinstance(r, dict) and "id" in r}


def grade_support(claim, briefing_text, complete):
    """Ask: is each briefing bullet backed by the pages it cites? Flag anything stated that is not in the file."""
    statements = parse_briefing(briefing_text)
    payload = []
    for i, s in enumerate(statements):
        pages = {p: claim.pages[p] for p in sorted(s.pages) if p in claim.numbered_pages}
        payload.append({"n": i, "bullet": s.text, "cited_page_text": pages})
    user = ("Check each bullet against the text of the pages it cites.\n\n%s\n\n"
            "For each bullet return an object with: n, supported ('yes', 'partly' or 'no'), "
            "evidence (exact words from cited_page_text that back it, or empty), "
            "unsupported_part (what is not backed by the pages, or empty). Return a JSON array."
            % json.dumps(payload, indent=1))
    rows = extract_json(complete(SYSTEM, user))
    return {r["n"]: r for r in rows if isinstance(r, dict) and "n" in r}, statements


def grade(claim, key, briefing_text, complete):
    """Run both grading passes and build a report that sits next to the rule-based score."""
    fact_rows = grade_facts(claim, key, briefing_text, complete)
    support_rows, statements = grade_support(claim, briefing_text, complete)
    lines = ["## Second opinion from a model grader (shown with its evidence)", ""]
    lines += ["| id | model says found | model says page ok | quote from briefing |", "|---|---|---|---|"]
    for f in key["facts"]:
        r = fact_rows.get(f["id"], {})
        lines.append("| %s | %s | %s | %s |" % (f["id"], r.get("found", "?"), r.get("page_ok", "?"),
                                                 str(r.get("quote", "")).replace("|", "/")[:160]))
    bad = [(n, r) for n, r in sorted(support_rows.items()) if r.get("supported") != "yes"]
    lines += ["", "Bullets the grader says are not fully supported by their cited pages: %d of %d" % (len(bad), len(statements))]
    for n, r in bad:
        text = statements[n].text if 0 <= n < len(statements) else "?"
        lines.append("- (%s) %s | not backed: %s" % (r.get("supported"), text, r.get("unsupported_part", "")))
    return {"facts": fact_rows, "support": {str(k): v for k, v in support_rows.items()}, "report": "\n".join(lines)}


def compare_with_rules(rule_facts, llm_facts):
    """List key facts where the rule-based score and the model grader disagree about 'found'."""
    out = []
    for r in rule_facts:
        m = llm_facts.get(r["id"])
        if not m:
            continue
        rule_found = r["status"] != "missed"
        if bool(m.get("found")) != rule_found:
            out.append({"id": r["id"], "rules_found": rule_found, "model_found": bool(m.get("found")),
                        "quote": m.get("quote", "")})
    return out
