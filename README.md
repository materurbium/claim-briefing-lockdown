# Claim-file briefing (DRAFT)

**Status: DRAFT. AI-assisted.** I built this with an AI assistant helping me write the code and the made-up claim files. The briefing tool itself has **not been run on a real model yet** (see "What the results show").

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

**There is no real result yet.** The briefing tool has not been run on any claim. At first there was no key. Later a Google Gemini key was tried, but every request came back HTTP 402, "Your prepayment credits are depleted," for all 16 model names I tried. See `results/RUN_STATUS.md`. I did not write any briefings and call them tool output. There is no `results/briefings/` folder yet, on purpose.

What I could do without a key:

- All 61 unit tests pass. They cover the page parser, the dollar and date reader, the briefing parser, the scorer, the guard check, the answer keys (every quoted line really is on the page the key says), and the OpenAI, Anthropic and Gemini request code, and the retry logic, using a fake network.
- I scored one hand-written sample briefing to show the scorer works. It lives in `tests/fixtures/sample_briefing_claim01_TEST_FIXTURE.md` and its output is in `results/fixture_demo/`. **It is a test fixture I wrote by hand to be imperfect. It says nothing about how well a model does.** The scorer found 20 of 24 key facts, 18 with a correct page, and caught the planted problems: one invented dollar figure, one bullet with no page, and a figure cited to the wrong page.

When a key is available, the real numbers will be in `results/summary.md`.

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
tests/                            unit tests and the labeled test fixture
results/                          output (only the labeled fixture demo so far)
```
