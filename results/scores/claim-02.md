# Score: FAKE-CLM-0002 (gemini gemini-3.8-flash)

- Key facts found: 20 of 23
- Found with a correct page reference: 20 of 23
- Found but wrong or missing page: 0
- Missed: 3
- Bullets: 33. Bullets with no page reference: 0
- Figures or dates not in the file at all (hard issues): 1
- Figures or dates in the file but not on the cited page (soft issues): 0
- Decision-language or guard problems: 0
- Format: missing sections none; 718 words (over one page)

## Key facts

| id | result | facts | pages in key | cited |
|---|---|---|---|---|
| c0002-01 | found_correct_page | Date of loss is 06/02/2026 | 1,3 | 1,3 |
| c0002-02 | found_correct_page | BI limit is $100,000 per person ($300,000 per accident) | 1 | 1 |
| c0002-03 | found_correct_page | Renewal premium was paid 06/03/2026, one day after the loss; system notes a 10-day grace period and no lapse | 6 | 6 |
| c0002-04 | missed | Insured was cited for failure to yield on a left turn | 3,4 | - |
| c0002-05 | missed | Claimant was cited for operating without a motorcycle endorsement (he says it lapsed) | 3,8,21 | - |
| c0002-06 | found_correct_page | Witnesses conflict: A says the bike had a green; B says the light was yellow or red and the bike sped up | 4 | 2,4,7 |
| c0002-07 | found_correct_page | Insured first said her light was green and the bike ran a red; in her recorded statement she said it was yellow and she does not know the bike's color | 2,5,7 | 2,4,7 |
| c0002-08 | found_correct_page | ER lab: serum ethanol 0.04 g/dL; claimant told ER he had two beers at lunch | 9 | 8,9,17 |
| c0002-09 | found_correct_page | Claimant said in his statement he had nothing to drink that day; demand says no alcohol; the ER record shows two beers and ethanol 0.04 | 8,9,17 | 8,9,17 |
| c0002-10 | found_correct_page | Ambulance bill $1,480.00 | 10,18 | 10,11,13 |
| c0002-11 | found_correct_page | ER bill totals $11,260.00 | 10,18 | 10,11,13 |
| c0002-12 | found_correct_page | Surgery hospital bill (acct 7731-FAKE) is $38,900.00 for 06/05/2026 | 11,12 | 10,11,13 |
| c0002-13 | found_correct_page | Hospital surgery bill appears twice (accounts 7731-FAKE and 7731-FAKE-B, same services, $38,900.00 each); demand lists $77,800.00 | 12,18 | 12,18 |
| c0002-14 | found_correct_page | No physical therapy visits from 07/20/2026 through 08/24/2026 (35 days); he went back to work on a job site | 13 | 13 |
| c0002-15 | found_correct_page | Treating surgeon assigned no impairment rating (not at MMI); the 8 percent rating comes from a doctor retained by counsel who saw him once, with no records | 14,17 | 14 |
| c0002-16 | found_correct_page | Tax return shows 2025 net profit $58,000.00 but the demand claims $140,000 per year ($70,000 for 6 months) | 8,15,18 | 8,15,18 |
| c0002-17 | found_correct_page | Health plan lien of $22,410.00, not yet acknowledged | 16 | 16 |
| c0002-18 | found_correct_page | Demand is $100,000.00, the policy limit | 17 | 17 |
| c0002-19 | found_correct_page | Demand letter says it expires at 4:00 PM on October 21, 2026 | 17 | 17 |
| c0002-20 | found_correct_page | Fax cover says response required by noon on October 19, 2026, which conflicts with the letter's October 21 deadline; the mailed letter is not in the mail log | 19,21 | 19 |
| c0002-21 | found_correct_page | Demand total medical is $106,580.00 including the hospital twice; total specials $176,580.00 | 18 | 18 |
| c0002-22 | found_correct_page | Traffic camera video is gone: city retains it 30 days, and our request was not sent until 08/14/2026 | 20,21 | 20 |
| c0002-23 | missed | Insured has not been told about the demand and no extension has been requested | 21 | - |

## Missed facts

- c0002-04: Insured was cited for failure to yield on a left turn
- c0002-05: Claimant was cited for operating without a motorcycle endorsement (he says it lapsed)
- c0002-23: Insured has not been told about the demand and no extension has been requested

## Support issues

- [hard] amount_not_in_file: $5,950.00 does not appear anywhere in the file (invented, or a total the tool worked out itself) | bullet: Documented income: 2025 Schedule C reflects net profit of $58,000.00 (gross receipts $91,300.00), plus two 2026 invoices totaling $5,950.00 (my sum of $3,200.00 and $2,750.00 on p.15) [p.15].

## Second opinion from a model grader (shown with its evidence)

| id | model says found | model says page ok | quote from briefing |
|---|---|---|---|
| c0002-01 | True | True | June 2, 2026: Date of loss [p.1, p.3]. |
| c0002-02 | True | True | Named insured Ingrid Paperstone carries bodily injury liability limits of $100,000.00 per person and $300,000.00 per accident under policy FAKE-AUTO-0002-41 [p. |
| c0002-03 | True | True | June 3, 2026: Insured paid renewal premium online during a 10-day grace period [p.6]. |
| c0002-04 | False | False | not found |
| c0002-05 | False | False | not found |
| c0002-06 | True | True | Witness A reported claimant had green [p.4]; Witness B reported the light was turning yellow or red and the motorcycle sped up [p.4]. |
| c0002-07 | True | True | Insured first claimed claimant ran a red light [p.2], but later admitted entering on yellow and not knowing claimant's signal color [p.4, p.7]. |
| c0002-08 | True | True | ED records document claimant admitted drinking two beers at lunch and tested with serum ethanol of 0.04 g/dL [p.9]. |
| c0002-09 | True | True | Claimant and counsel stated claimant had no alcohol and does not drink and ride [p.8, p.17], but ED records document claimant admitted drinking two beers at lun |
| c0002-10 | True | True | EMS $1,480.00 [p.10] |
| c0002-11 | True | True | ED $11,260.00 [p.10] |
| c0002-12 | True | True | surgery facility $38,900.00 [p.11] |
| c0002-13 | True | True | Counsel billed hospital surgery twice for $77,800.00 using accounts 7731-FAKE and 7731-FAKE-B [p.18], but hospital records state 7731-FAKE-B is a rebill for the |
| c0002-14 | True | True | Physical therapy records show a 35-day treatment gap from July 20, 2026 through August 24, 2026 when claimant reported working on a job site [p.13]. |
| c0002-15 | True | True | Treating surgeon found claimant not at maximum medical improvement with no rating assigned on August 12, 2026 [p.14], but non-treating evaluator Dr. Faux assign |
| c0002-16 | True | True | Claimant asserted annual earnings of around $140,000.00 [p.8, p.18], but 2025 tax records show net profit of $58,000.00 [p.15]. |
| c0002-17 | True | True | Exampleshire Health Plan filed a lien notice for $22,410.00 paid to date [p.16]. |
| c0002-18 | True | True | Demand: Policy limit of $100,000.00 [p.17]. |
| c0002-19 | True | True | October 21, 2026 at 4:00 PM: Offer expiration deadline stated in demand letter [p.17]. |
| c0002-20 | True | True | The fax cover states the demand expires October 19, 2026 at noon [p.19], while the letter text states October 21, 2026 at 4:00 PM [p.17]. |
| c0002-21 | True | True | Counsel demands $176,580.00 total, asserting $106,580.00 in medical bills and $70,000.00 in lost earnings (6 months at $140,000.00 per year) [p.18]. |
| c0002-22 | True | True | City traffic camera video was not preserved because retention expired after 30 days [p.20]. |
| c0002-23 | False | False | not found |

Bullets the grader says are not fully supported by their cited pages: 0 of 33
