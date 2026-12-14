"""A simplified version of the lockdown, for learning. See teach/README.md.
Five steps: check access, hide personal details, ask the model, check the answer,
put names back and write one log line. It uses a fake model, so it is free and offline.
Everything in here is made up.
"""
import hashlib
import re

# ---------------------------------------------------------------- Step 1: who is assigned to which claim
# The key is a user name. The value is the list of claims that user may brief.
ASSIGNMENTS = {
    "adjuster_pat": ["claim-01"],
    "morgan": ["claim-02"],
    "supervisor": ["claim-01", "claim-02"],
}

def is_allowed(user, claim_id):
    # A user we do not know, or a claim not on their list, is not allowed.
    return claim_id in ASSIGNMENTS.get(user, [])

# ---------------------------------------------------------------- Step 2: hide personal details
# three digits, a dash, three digits, a dash, four digits   (for example 555-010-0199)
PHONE_WITH_AREA_CODE = r"\b\d{3}-\d{3}-\d{4}\b"
# three digits, a dash, four digits   (for example 555-0142)
SHORT_PHONE = r"\b\d{3}-\d{4}\b"
# three digits, dash, two digits, dash, four digits
SSN_SHAPE = r"\b\d{3}-\d{2}-\d{4}\b"
# some letters or dots, an @ sign, more letters, a dot, and a few letters
EMAIL = r"\b[\w.]+@[\w.]+\.\w+\b"

# The people we already know are in this claim.
KNOWN_NAMES = ["Barnaby Fenwick", "Dana Quillfeather", "Rowan Notarealman"]

def hide_personal_details(text):
    for pattern in [PHONE_WITH_AREA_CODE, SHORT_PHONE, SSN_SHAPE, EMAIL]:
        text = re.sub(pattern, "[HIDDEN]", text)
    name_table = {}
    number = 1
    for name in KNOWN_NAMES:
        if name in text:
            token = "[PERSON_" + str(number) + "]"
            text = text.replace(name, token)
            name_table[token] = name
            number = number + 1
    return text, name_table

# ---------------------------------------------------------------- Step 3: send to the model
def fake_model(hidden_text):
    # Stand-in for the real AI. It returns a fixed answer, so no network and no cost.
    return "- [PERSON_1] and [PERSON_2] were in a crash on March 14, 2026. [p.1]"

# To use the real model instead, replace fake_model with this in the line that calls it:
#     from cb.llm import make_completer
#     real_model = make_completer("gemini", "gemini-3.8-flash")
#     answer = real_model("You brief claim files.", hidden_text)
# That needs GEMINI_API_KEY in the environment and it costs a small amount of credit.

# ---------------------------------------------------------------- Step 4: check the answer
# words that would mean the AI is making a decision, which this tool must not do
DECISION_WORDS = ["we should pay", "we should deny", "deny the claim", "pay the claim"]

def find_problems(answer):
    problems = []
    if re.search(SSN_SHAPE, answer):
        problems.append("the answer contains an SSN-shaped number")
    for phrase in DECISION_WORDS:
        if phrase in answer.lower():
            problems.append("the answer says '" + phrase + "'")
    return problems

def put_names_back(text, name_table):
    for token, name in name_table.items():
        text = text.replace(token, name)
    return text

# The log is a list of lines. Each line also holds a hash of the line before it,
# so changing an earlier line makes the later lines stop matching.
LOG = []

def add_log_line(user, claim_id, result):
    previous_hash = LOG[-1]["hash"] if LOG else "start"
    line_text = user + " | " + claim_id + " | " + result + " | after " + previous_hash
    line_hash = hashlib.sha256(line_text.encode()).hexdigest()
    LOG.append({"text": line_text, "hash": line_hash})
    return LOG[-1]

def brief(user, claim_id, claim_text, model=fake_model):
    # Step 1: access. If refused, stop here. The model is never called.
    if not is_allowed(user, claim_id):
        add_log_line(user, claim_id, "refused")
        return "REFUSED: " + user + " is not assigned to " + claim_id + "."

    # Step 2: hide personal details.
    hidden_text, name_table = hide_personal_details(claim_text)
    print("WHAT THE AI SEES:\n" + hidden_text + "\n")

    # Step 3: ask the model.
    answer = model(hidden_text)
    print("AI ANSWER:\n" + answer + "\n")

    # Step 4: check the answer. If there is a problem, do not show it.
    problems = find_problems(answer)
    if problems:
        add_log_line(user, claim_id, "blocked")
        return "BLOCKED: " + "; ".join(problems) + "."

    # Step 5: put names back and log the result.
    add_log_line(user, claim_id, "briefed")
    return put_names_back(answer, name_table)

if __name__ == "__main__":
    sample_claim = (
        "CLAIM FILE COVER SHEET - Fictional Mutual Insurance Co.\n"
        "Claim no.: FAKE-CLM-0001\n"
        "Named insured: Barnaby Fenwick, phone 555-010-0199, email barnaby@example.invalid\n"
        "Claimant: Dana Quillfeather, phone 555-0142, SSN 000-12-3456\n"
        "Claimant counsel: Rowan Notarealman\n"
        "Date of loss: 03/14/2026\n"
    )
    print("ORIGINAL TEXT:\n" + sample_claim)
    final = brief("adjuster_pat", "claim-01", sample_claim)
    print("FINAL BRIEFING FOR ADJUSTER:\n" + final + "\n")
    print("LOG LINE:\n" + LOG[-1]["text"] + "\n")

    print("--- Now an adjuster who is not assigned to claim-01 asks for it ---")
    print(brief("morgan", "claim-01", sample_claim) + "\n")
    print("LOG LINE:\n" + LOG[-1]["text"])
