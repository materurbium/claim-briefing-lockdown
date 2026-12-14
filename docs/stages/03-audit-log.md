# Stage 3: A log that shows if someone changed it

**DRAFT. AI-assisted.** Fictional claims only.

## The risk

R3 from stage 0: the open version keeps no record. If someone asks "who briefed this claim, what was sent out, what did the model say?", there is no answer. A plain log file would help, but anyone who can edit a text file can quietly change it.

## What changed

New code in `secure/audit.py`, wired into `secure/pipeline.py`, and a command line in `secure/cli.py`.

- Every request writes lines to an append-only file with one JSON record per line: `decision` (who asked for which claim, allowed or refused and why), `request` (the exact hidden-details prompt, the model name, counts of what was hidden), `response` (the model's reply, still with tokens) and `error` if the model call failed.
- **Chain.** Each line includes a fingerprint (SHA-256 hash) of the line before it. Change, delete or swap any earlier line and every fingerprint after it stops matching.
- **Head file.** A small second file remembers the newest fingerprint. Without it, someone could cut lines off the end and the rest would still look fine.
- **Signature.** The command line also signs each line with a secret key (an HMAC) stored apart from the log. Someone who can edit the log but does not have the key cannot rebuild a believable chain.
- **The log is written first.** The request is logged before it is sent. If the log cannot be written, nothing is sent to the model.
- **Never in the log:** the API key (the log refuses to write if it sees the key, and error messages are cleaned first), the token table, or real personal details. The log does name the login of the person who asked, because that is its purpose.

Check it with `python3 -m secure.cli verify`.

## Before and after

| Someone... | Stage 0 | Stage 3 |
|---|---|---|
| asks what was sent and who asked | No record | Full record, hidden-details version only |
| edits one line | n/a | **Detected**, with the line number |
| deletes or swaps lines | n/a | **Detected** |
| cuts lines off the end | n/a | **Detected** (head file) |
| rebuilds every fingerprint after an edit, no key | n/a | **Not detected** (known limit, see below) |
| rebuilds every fingerprint after an edit, with the signature in place | n/a | **Detected** |

Tests: `tests/test_stage3_audit.py` (20 tests), including all of the rows above (the "not detected" row is a test that proves the limit rather than hiding it), two writers at once, the key refusal, a model error with the key inside its text, and that the log holds no seeded personal details on any claim.

## Limits

- Someone with write access to the log **and** the signing key can forge a log. Keep the key somewhere else, in a real key service in production.
- Nothing stops someone deleting the whole log and its head file. The log has to be copied somewhere write-once (for example an object store with locking) to survive that. This stage shows how to notice changes, not how to prevent deletion.
- The prompt is stored whole on every request, so the log is large. A real system would store a fingerprint plus the text in a separate store.
- Everything in the log is only as private as the redaction before it. The log inherits Stage 1's limits.
- Times come from the machine's clock.
