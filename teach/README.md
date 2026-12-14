# Teaching version of the lockdown (DRAFT, AI-assisted)

This folder holds a simplified version of the claim-briefing lockdown, for learning. It is not meant for real use. Everything in it is made up.

## How to run it

From the project folder:

    python3 teach/simple_lockdown.py

It uses a fake model that returns a fixed answer, so it costs nothing and needs no internet or key.

## What it does

In one file, `teach/simple_lockdown.py`, it does the same five steps as the full version, in the simplest way:

1. Checks whether the person is assigned to the claim. If not, it stops before anything else.
2. Hides phone numbers, SSN-shaped numbers, emails and known names before the text goes to the model.
3. Asks the model (the fake one). A comment shows where the real Gemini call would go, using `cb/llm.py`.
4. Checks the answer. It blocks the answer if it has an SSN-shaped number or decision words such as "we should pay".
5. Puts the names back and writes one log line. Each log line stores a hash of the line before it, so changing an earlier line can be noticed.

## What it leaves out compared with the full `secure/` code

The full version is about 800 lines in several files. The teaching version is about 130 lines. The difference is mostly the things below.

| Step | Full file | What the teaching version leaves out |
|---|---|---|
| 1. Access | `secure/access.py` | Checks on odd claim names (such as `../claim-01`), a refusal that does not reveal whether a claim exists, and a settings file. Real sign-in is missing from both versions. |
| 2. Hide personal details | `secure/redact.py` | Addresses, dates of birth, policy, claim and account numbers, licence numbers, names of people not on the list (doctors, witnesses), first names and last names on their own, and names in ALL CAPS. In the full version phones and IDs get their own tokens such as `[PHONE_1]` so the model can tell two different phones apart; here they all become `[HIDDEN]`. The full version also keeps the name table in a private file and never puts phones, addresses or SSNs back. |
| 3. Send to the model | `cb/llm.py`, `secure/pipeline.py` | Real calls, retries, error handling, and extra instructions to the model about tokens. |
| 4. Check the answer | `secure/guard.py` | Marking the file as data with random codes, flagging pages that try to give orders, and blocking links, images, emails and other spellings of an SSN. Many more decision phrases. |
| 5. Log | `secure/audit.py` | Writing the log to a file, the head file that catches lines cut off the end, the optional signature (HMAC), protection when two runs write at once, and recording the prompt and reply. |

The teaching version also prints things to the screen, which the full version does not.

## Tests

`tests/test_teach_simple_lockdown.py` has a few small tests. Run all tests with:

    python3 -m unittest discover -s tests -t .

## Where to go next

Read the stage write-ups in `docs/stages/` for what each full layer protects against and how it was tested. Then read the matching full file from the table above.
