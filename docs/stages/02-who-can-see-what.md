# Stage 2: Who can see what

**DRAFT. AI-assisted.** Fictional users and claims only.

## The risk

R2 from stage 0: anyone who can run the tool can brief any claim. A person who is not working a claim could read a summary of it, and that summary would also be sent to the model company.

## What changed

New code in `secure/access.py`, a small list of fictional users and assignments in `config/assignments.json`, and `secure_brief()` in `secure/pipeline.py`.

- Two roles. An **adjuster** can brief only claims assigned to them. A **supervisor** can brief every claim.
- **The default is no.** An unknown user, an unknown claim, a misspelled name, an odd role, a claim number written in a sneaky way (like `../claims/claim-01`) or an empty setting all get refused.
- The check is the **first** thing that happens. A refused request does not open the claim file, does not redact anything and does not call the model.
- Every refusal shows the same message ("you are not assigned to this claim"), so a curious person cannot use it to learn which claims exist.

## Before and after

| Request | Stage 0 (open) | Stage 2 |
|---|---|---|
| Pat (assigned to claim-01) asks for claim-02 | Briefed. 1 model call. | **Refused. 0 model calls.** |
| Unknown user asks for claim-01 | Briefed | **Refused. 0 model calls.** |
| Pat asks for claim-01 | Briefed | Briefed |
| Supervisor asks for any claim | Briefed | Briefed |

Tests: `tests/test_stage2_access.py` (10 tests). They check the full user-by-claim grid, a list of bad inputs, that a refusal calls the model zero times, that the claim file is never opened on a refusal, and that the refusal message is identical whether or not the claim exists.

## Limits

- **There is no sign-in.** The tool trusts the user name it is given. Anyone who can type another person's user name gets that person's access. A real deployment must get the name from company sign-in (SSO) and the assignments from the claim system. This stage shows the rule; it does not prove who the person is.
- The assignments file is plain text on disk. A real system would not let the user of the tool edit it.
- Changes to who is assigned are not logged yet. Stage 3 logs every request, including refusals.
