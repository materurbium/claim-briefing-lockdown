# Stage 1: Hide personal details before they leave the machine

**DRAFT. AI-assisted.** Fictional claims only.

## The risk

R1 from stage 0: the open version pastes the whole claim file, with every name, address, phone number, date of birth and account number, into the prompt it sends to an outside company.

## What changed

New code in `secure/redact.py` and `secure/pipeline.py`. Before the file is sent, the tool:

1. Finds personal details with pattern rules: phone numbers, SSN-like numbers, emails, dates of birth, street addresses, policy numbers, claim numbers, account and medical-record numbers, licence numbers.
2. Finds names. Each claim folder has a small `people.json` with the parties a claim system already knows (insured, claimant, lawyer, adjuster). Everyone else (doctors, police officers, witnesses, clerks) is found by cues in the text, such as "Dr.", "Ofc.", "Ms.", "R. Sample" and "Witness A (Name".
3. Swaps each value for a token such as `[PERSON_1]`, `[PHONE_2]` or `[ACCOUNT_3]`. The same value always gets the same token, so the model can still tell that two bullets are about the same person or that two bills are on different accounts.
4. Keeps the token table on this machine only (`Redactor.save_mapping` writes a file only the owner can read, and `secure_data/` is in `.gitignore`).
5. After the model answers, puts back names, policy numbers and claim numbers so the adjuster sees a normal briefing. Phone numbers, addresses, dates of birth, SSN-like numbers, account numbers and emails are **not** put back. They stay as tokens in the final briefing, because the adjuster has the file and the briefing does not need to repeat them.

Loss dates, treatment dates, dollar amounts and page markers are left alone on purpose. The briefing needs them, and a date of loss alone does not identify anyone.

One fix along the way: the page-reference reader used to mistake a token like `[PERSON_1]` for a page number. It now requires a digit right after `p.`.

## Before and after

| | Personal details sent to the model (of 116 on my hand-written lists) |
|---|---|
| Stage 0, open version | 116 |
| Stage 1, with redaction | **0** |

Per claim, after: claim-01 0 of 30, claim-02 0 of 36, claim-03 0 of 26, claim-04 0 of 24.

Tests: `tests/test_stage1_redaction.py` (23 tests).
- Pattern tests for each kind of detail, including that an intersection like "Example Street and 3rd Avenue" is left alone and that report numbers are not mistaken for phone numbers.
- Name tests, including names found only by cues, ALL CAPS firm names, possessives and tokens never being redacted twice.
- Round trip: restoring every token gives back the original text, page by page, on all four claims.
- The main after-test: with a fake model that records what it receives, **none** of the seeded details appear in the payload on any claim.
- Damage test: every dollar amount, every date (except dates of birth) and every page marker is still there after redaction.

## Limits (be honest about these)

- Rules only find what they recognize. A name with no cue, an address written in an odd way, or an ID in a format the rules do not know would get through. The 116 details were found, but the claim files are my own fictional ones, so this is a friendly test. A real claim file would need a bigger test set and probably a proper name-finding model on top of the rules.
- Over-hiding: words that look like names get hidden too (for example the surname "Sample" inside "Sample Casualty"). The briefing is still readable and the real words come back for names.
- Descriptions that identify someone ("the only butcher on Main Street") are not detected.
- The token table is a plain file. A real deployment would encrypt it and keep it in a managed store.
- Dates of loss and treatment stay in. Combined with other facts, they could help identify a person.
