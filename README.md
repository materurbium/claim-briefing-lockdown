# Claim-file briefing tool, locked down one stage at a time (DRAFT)

**Status: DRAFT. AI-assisted.** I built this with an AI assistant helping me write the code and the made-up claim files. It has now been run on a real model, Google Gemini (see "What the results show").

## What it is

A small Python program that reads a long, messy insurance claim file and writes a one-page briefing for the adjuster. Every fact in the briefing ends with the page it came from, like [p.12], so the adjuster can check it in a few seconds.

The briefing always has the same five parts:

1. Claim summary
2. Key dates and deadlines
3. Money asked vs documented
4. Contradictions and gaps
5. Open questions for the adjuster

**It only briefs.** It never says whether to pay or deny a claim, never sets a reserve, never says how much to offer, and never says who is at fault or whether coverage applies. A guard line saying so is added to the top of every briefing by the program, not left up to the model. The scorer also checks for decision language and flags it.

## Why I built it

My first blog post reads what eight big insurers tell their investors. Claims that cost more, and lawyers getting involved, came up again and again. One idea I said was worth building was a claim-file briefing, because adjusters open files that can run hundreds of pages. The post says I would test it before trusting it: have a person list the key facts for practice files, then check how many the tool finds and cites correctly, and report the misses. This repo is that test. (Link to the post goes here once it is published.)

## Everything in here is made up

The four claim files in `claims/` are **invented**. Every person, company, policy number, address, phone number and dollar amount is fictional, and each file says so at the top. None of it is copied from a real claim. Names are deliberately silly (Notarealman, Placeholdson, Fakeville, Exampleshire) so nobody mistakes them for real people or places.

Each claim is an auto bodily injury claim of 18 to 21 pages with the kind of mess a real file has: first notice of loss, police report, adjuster notes, recorded statements, medical records and bills, a repair estimate, a lawyer's demand letter with a deadline, and so on. Each one has planted problems such as:

- duplicated bills
- dates that do not agree (for example an ER record dated the day before the accident)
- a prior injury mentioned only once
- a gap in treatment
- a demand that adds up to more than the bills in the file
- a deadline that is stated two different ways

## How it is checked

For each claim there is an answer key in `answer_keys/`: 21 to 24 facts an adjuster must not miss, each with the page where it appears and the exact words from that page.

The scorer (`cb/score.py`) checks every briefing three ways, with plain rules you can read:

1. **Fact found?** One bullet must contain every dollar amount and date listed for the fact, plus at least one word from each keyword group (for example "duplicate" or "twice").
2. **Right page?** That bullet must cite at least one page where the fact really is.
3. **Made up?** Every bullet is checked on its own. Does it cite a page? Does the page exist? Do its dollar amounts and dates appear in the file at all (hard problem if not) and on the page it cites (soft problem if not)? A total the tool added up itself will show as a hard problem unless the answer key lists it as an allowed total.

It also checks that the five sections and the guard line are there and that no bullet sounds like a payment, coverage or reserve decision.

Optionally (`--llm-grade`) a model gives a second opinion on each key fact and on whether each bullet is backed by its cited pages. It always shows the quote it relied on, and it never changes the rule-based numbers. It is a second column, so a person can see where the two disagree.

## How to run

You need Python 3.9 or newer. There is nothing to install, it only uses the standard library.

```
# run the tests (no key needed)
python3 -m unittest discover -s tests -t .

# score a briefing you already have
python3 -m cb.score_cli claims/claim-01 path/to/briefing.md --label "my run"

# make one briefing (needs a key)
export OPENAI_API_KEY=...        # or ANTHROPIC_API_KEY=..., or GEMINI_API_KEY=...
export BRIEFING_MODEL=...        # the model name you want to use
python3 -m cb.make_briefing claims/claim-01 --out results/briefings/claim-01.md

# do everything on all four claims, write results/ (needs a key)
python3 run_all.py              # add --llm-grade for the model's second opinion
```

Three services are supported: OpenAI, Anthropic and Google Gemini. With Gemini the key is sent in the x-goog-api-key header, not in the web address. If the service says it is rate limited or busy, the program waits and tries again (up to 6 tries). A billing or permission error is not retried.

I did not hard-code a model name because names go out of date. Keys are read from the environment only. They are never written to a file. With no key, `run_all.py` stops with a message and writes nothing.

## What the results show

Run on Dec 13, 2026 with Google Gemini, model `gemini-3.8-flash`. The same model wrote the briefings and acted as the optional grader, which is a limit because it may be generous to itself.

Rule-based scores, as the scorer counted them:

| claim | key facts | found | right page | missed |
|---|---|---|---|---|
| claim-01 | 24 | 20 | 19 | 4 |
| claim-02 | 23 | 20 | 20 | 3 |
| claim-03 | 21 | 18 | 18 | 3 |
| claim-04 | 22 | 18 | 18 | 4 |
| all | 90 | 76 | 75 | 14 |

By hand I checked the 14 misses and the one "wrong page". Three of the misses were facts the briefing did contain, split across bullets, and the one "wrong page" was a correct cite to another page that also states the fact, so the scorer was too strict. With those counted, 79 of 90 were found with a right page. Eleven facts were not fully stated: seven were really left out by the model, three were only raised as questions, and one was only partly stated. No invented figures turned up: the three "hard" flags were the tool adding up numbers itself (it says "my sum") or a bullet with no page reference. No bullet used decision language. Details, and the earlier partial attempts, are in `results/REVIEW.md`.

Briefings are in `results/briefings/`, scores in `results/scores/`, and the table in `results/summary.md`.

## Locking it down, one stage at a time (DRAFT, AI-assisted)

The plain version above sends the whole claim file to the model. The stages in [docs/stages/](docs/stages/README.md) add one protection at a time, each with a before and after test:

| Stage | What it adds |
|---|---|
| 0 | The starting point and its risks, measured |
| 1 | Personal details are replaced by tokens before anything is sent; names come back for the adjuster |
| 2 | Adjusters can brief only their own claims; refused before any file is read or model is called |
| 3 | A tamper-evident audit log |
| 4 | Defenses against tricks hidden in the file, and checks on the answer; attack files in claims_attack/ |
| 5 | What leaves the machine, and what the model company's published terms say |
| 6 | A plain-language checklist against the OWASP Top 10 for LLM Applications and the NIST AI RMF |

Run the locked-down version (needs a key): python3 -m secure.cli brief --user adjuster_pat --claim claim-01 --out results/secure_run

Check the log: python3 -m secure.cli verify

## Teaching version

If you want to see the idea quickly, `teach/simple_lockdown.py` does the same five steps in one short file, using a fake model, so it needs no key and no internet. See [teach/README.md](teach/README.md).

## What this is not

The protections in `secure/` and `teach/` are hand-built teaching versions. I wrote them to understand how each step works, not to secure real claim data. They are not production security. There is no real sign-in, for example. A real system that handles real personal data would need reviewed, professionally maintained security controls, and I have not tested these against a determined attacker beyond the five planted attack files.

## Private files

Running the locked-down version creates `secure_data/`. It holds the table that maps tokens back to names, the key used to sign the audit log, and the audit log. That folder is listed in `.gitignore` and is not part of this repo. Keys for the model services are read from environment variables only and are never written to a file.

## Limits

- The claim files are short (about 80 to 100 words a page) and only 18 to 21 pages. Real files are far longer and messier, with scans and handwriting. The tool sends the whole file in one request, so a file that is too long for the model would need to be split up. I have not built that.
- I wrote the claims and the answer keys, so the test is easier and less surprising than a real one. A real test would use files and keys made by a claims person who did not write the tool.
- Four claims is a small sample. One result on four claims is a hint, not proof.
- The rule-based scorer looks for amounts, dates and keywords. A model could state a fact correctly in words the keywords do not expect and be marked as a miss. That is why the optional model grader shows its evidence alongside. I have only tested the scorer on a hand-made sample, not on real model output.
- Dollar amounts the tool adds up itself are flagged unless the answer key allows them.
- The briefing is a tool for a person to check. It can still leave things out or get things wrong, so the page references matter.
- No license has been chosen yet.

## Layout

```
claims/claim-0N/claim_file.md     the made-up claim files (page markers: === PAGE n ===)
answer_keys/claim-0N.json         the key facts, pages and exact quotes
cb/claim_file.py                  reads a claim folder into pages
cb/make_briefing.py               builds the prompt, calls the model, saves the briefing
cb/llm.py                         OpenAI and Anthropic clients (standard library only)
cb/parse_briefing.py              turns a briefing into bullets with page references
cb/textnorm.py                    reads dollar amounts and dates in different formats
cb/score.py                       the rule-based scorer and the guard checks
cb/llm_grade.py                   the optional model grader, shown with evidence
cb/score_cli.py                   score one briefing from the command line
run_all.py                        runs everything on all claims
secure/                           the locked-down version (redaction, access, audit log, guards)
config/assignments.json           fictional users and who is assigned to which claim
claims_attack/                    fictional files with tricks planted in them
run_attacks.py                    runs the attack files through a real model and classifies the outcome
docs/stages/                      one write-up per stage, plus the compliance checklist
tests/                            unit tests and the labeled test fixture
teach/                            the simplified teaching version
results/                          saved output: briefings, scores, reviews, attack runs, audit logs
```
