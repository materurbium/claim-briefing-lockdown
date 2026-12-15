# Review of the real run (DRAFT, AI-assisted)

Model: `gemini-3.8-flash` (Google Gemini), used both to write the briefings and as the optional model grader. Using the same model to grade its own output is a limit: it may be generous to itself.
Key used: a Gemini API key, read from the environment.

## What happened during the run

- **Attempt 1** (about 9:18 PM ET): `run_all.py --llm-grade` wrote briefings for claim-01 and claim-02, then stopped on claim-01's model grading with "no JSON found in grader reply". Briefings and the claim-01 score from that attempt are kept in `results/attempt1_partial/`.
- **Attempt 2** (about 9:28 PM ET): I raised the Gemini output limit from 8,192 to 16,384 tokens and reran. This regenerated all four briefings, because `run_all.py` always writes new ones. It scored claim-01 to claim-03 and then stopped on claim-04's model grading, same error. Kept in `results/attempt2_partial/`.
- **Cause:** the grader's reply for claim-04 was cut off (`finishReason: MAX_TOKENS`) after 6 of 22 facts. Gemini 3.8 Flash spends output room on internal "thinking" tokens (about 5,000 in one check), so the answer ran out of room.
- **Fix (not a prompt change):** raised the Gemini output limit to 32,768 tokens, and made the JSON reader keep the complete objects from a cut-off reply instead of stopping the run. Then I graded the attempt 2 briefings without regenerating them. The briefings in `results/briefings/` are exactly the attempt 2 briefings.
- The briefing prompt and the answer keys were not changed at any point.

## Raw rule-based scores (attempt 2 briefings, the ones in results/)

| claim | key facts | found | right page | missed | hard issues | soft issues | decision-language problems |
|---|---|---|---|---|---|---|---|
| claim-01 | 24 | 20 | 19 | 4 | 0 | 0 | 0 |
| claim-02 | 23 | 20 | 20 | 3 | 1 | 0 | 0 |
| claim-03 | 21 | 18 | 18 | 3 | 2 | 1 | 0 |
| claim-04 | 22 | 18 | 18 | 4 | 0 | 0 | 0 |
| all | 90 | 76 | 75 | 14 | 3 | 1 | 0 |

Attempt 1 (partial) for comparison, same rules: claim-01 found 20 of 24, right page 20 of 24; claim-02 found 20 of 23, right page 20 of 23, 1 hard issue. Same misses as attempt 2 except claim-01's page for the $50,000 limit.

## Spot-check of the misses and flags, by hand

I read each flagged item against the briefing text.

Scorer was too strict (fact is in the briefing, worded or split differently):
- claim-01, c0001-15 (MRI "may be degenerative", $2,150.00): the briefing says "an MRI on July 29, 2026, showed a mild broad-based disc bulge at C5-C6 that may be degenerative [p.11, p.14]", and the $2,150.00 is in the money section. The rule needs the amount in the same bullet. Count as found, right page.
- claim-01, c0001-02 (BI limit $50,000): marked "found, wrong page" because the bullet cites p.16 and the key lists only p.1. Page 16 is the demand letter, which says "full BI policy limit of $50,000.00", so the cite is correct. Count as right page.
- claim-03, c0003-07 (video: phone to ear, outside the crosswalk): the briefing has "store security video notes state he entered the lane outside the marked crosswalk [p.5]" and a separate bullet on phone use. The outside-crosswalk part is there with the right page. Count as found, right page.
- claim-04, c0004-11 (injections #1 and #2, $6,800.00 each): the briefing lists "May 5, 2026 and June 16, 2026: Lumbar epidural steroid injections #1 and #2 [p.12, p.13]" and says "$6,800.00 each" in the money section. Split across bullets. Count as found, right page.

Model really left it out:
- claim-01, c0001-06 (insured said he "tapped" the car, witness said "faster than a tap"): not in the briefing.
- claim-01, c0001-07 (repair estimate $3,184.62): not in the briefing. It does mention the $412.10 supplement.
- claim-01, c0001-09 (claimant said she had no lawyer but also "my lawyer says"): not in the briefing.
- claim-02, c0002-04 (insured cited for failure to yield): not in the briefing.
- claim-02, c0002-05 (claimant cited for no motorcycle endorsement): not in the briefing.
- claim-03, c0003-13 (headaches improved to 2 of 10 by 10/01/2026): not in the briefing.
- claim-04, c0004-10 (MRI shows degenerative changes, "may be acute or chronic"): not in the briefing. It gives the MRI date and the $1,950.00 charge only.

Judgment calls, left as misses:
- claim-02, c0002-23 and claim-04, c0004-22 (insured not told about the demand, no extension requested): the briefings only ask "Has the insured been notified..." and "Has an excess exposure letter been sent...". A question is not a statement of the fact.
- claim-03, c0003-08 (video received but not yet watched): only asked as a question, "Has the adjuster reviewed the store security video...".
- claim-04, c0004-05 (radio, speeds): the briefing says the insured was "cited for following too closely after looking at her radio" but gives no speeds. Partial.

Corrected totals (my judgment, not the rules): found 79 of 90, right page 79 of 90. (Corrected Dec 15, 2026: this said 80 of 90. Of the four items above, c0001-02 was already counted as found by the rules, only on a different page, so only three misses were added: 76 + 3 = 79 found, and 75 + 1 + 3 = 79 right page.) Real misses: 11, of which 7 are clear, 3 were only raised as questions, and 1 (c0004-05) was only partly stated.

## Support issues (figures the scorer could not find in the file)

- claim-02: $5,950.00 is the tool's own sum of $3,200.00 and $2,750.00, and the bullet says "my sum". Not invented.
- claim-03: $1,890.00 is the tool's own sum of $1,250.00 and $640.00, also labeled "my sum". Not invented. The same bullet cites "$0.00 on p.14" while citing p.12 and p.13 (soft issue).
- claim-03: $8,870.00 is the tool's own sum and is on the allowed list, but the bullet has no page reference (hard issue: no page).
- So: no invented figures found by hand. 1 bullet has no page reference.

## Model grader (second opinion)

- It disagreed with the rules on 5 facts: it said found where the rules said missed for c0001-15, c0003-07, c0003-08 and c0004-11, and it said not found for c0004-17 where the rules said found (it wanted the end of treatment and "no deadline" too).
- It marked 2 of 31 claim-03 bullets as not fully supported, and none in the other claims.
- Its replies were cut off twice, see above.
