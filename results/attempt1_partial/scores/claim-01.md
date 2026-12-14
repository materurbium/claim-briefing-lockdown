# Score: FAKE-CLM-0001 (gemini gemini-3.8-flash)

- Key facts found: 20 of 24
- Found with a correct page reference: 20 of 24
- Found but wrong or missing page: 0
- Missed: 4
- Bullets: 28. Bullets with no page reference: 0
- Figures or dates not in the file at all (hard issues): 0
- Figures or dates in the file but not on the cited page (soft issues): 0
- Decision-language or guard problems: 0
- Format: missing sections none; 606 words

## Key facts

| id | result | facts | pages in key | cited |
|---|---|---|---|---|
| c0001-01 | found_correct_page | Date of loss is 03/14/2026 | 1,3 | 1,3 |
| c0001-02 | found_correct_page | BI limit is $50,000 per person | 1 | 1,16 |
| c0001-03 | found_correct_page | Insured was cited for following too closely | 3,4,5 | 3,4,5 |
| c0001-04 | found_correct_page | Claimant refused EMS at the scene, no injuries reported at the scene | 3,4 | 3,7,17 |
| c0001-05 | found_correct_page | Insured told police he looked down at his GPS | 4,5 | 3,4,5 |
| c0001-06 | missed | Insured says he only 'tapped' the car at about 10 mph, but the witness says he came in 'faster than a tap' | 2,4 | - |
| c0001-07 | missed | Repair estimate is $3,184.62 | 6 | - |
| c0001-08 | found_correct_page | Prior neck injury (whiplash, about 2019) mentioned once, in the recorded statement | 8 | 8,9,11,16,19 |
| c0001-09 | missed | Claimant told us on 03/20/2026 she had no lawyer, yet said 'my lawyer says' in the same statement; letter of representation is dated 06/02/2026 | 1,8,15 | - |
| c0001-10 | found_correct_page | ER record shows date of service 03/13/2026, the day before the accident; the ER bill says 03/15/2026 | 9,10 | 9,10 |
| c0001-11 | found_correct_page | ER bill totals $4,870.00 | 10,15,17 | 15 |
| c0001-12 | found_correct_page | Chiropractic ledger total is $3,640.00, last visit 04/24/2026 | 12,15 | 15 |
| c0001-13 | found_correct_page | Chiropractic invoice INV-2204 ($2,170.00) appears twice, and the attorney packet bills both ($5,810.00 chiropractic) | 12,13,17 | 12,13,17 |
| c0001-14 | found_correct_page | No treatment from 04/24/2026 until the orthopedic consult on 07/15/2026 (82 days) | 12,14 | 12,14 |
| c0001-15 | missed | MRI 07/29/2026 shows a mild C5-C6 disc bulge that 'may be degenerative'; charge $2,150.00 | 14 | - |
| c0001-16 | found_correct_page | Adjuster's tally of bills in the file is $11,045.00 | 15 | 15 |
| c0001-17 | found_correct_page | Demand is $50,000.00, the full BI policy limit | 16 | 1,16 |
| c0001-18 | found_correct_page | Demand expires at 5:00 PM on September 4, 2026 | 16 | 16 |
| c0001-19 | found_correct_page | Demand letter says no prior neck injury, but the claimant mentioned a 2019 whiplash and ISO shows a 2019 cervical claim | 16 | 8,9,11,16,19 |
| c0001-20 | found_correct_page | Demand claims medical specials of $14,330.00 against $11,045.00 in bills in the file | 15,17 | 17 |
| c0001-21 | found_correct_page | Demand includes $1,115.00 ambulance transport, but the claimant refused EMS and drove away | 3,17 | 17,19 |
| c0001-22 | found_correct_page | Lost wages claimed $2,400.00 (approx. 9 days) but employer verifies 3 days, $780.00 | 17,18 | 17,18 |
| c0001-23 | found_correct_page | Claimant began a second part-time warehouse job on 06/01/2026; ortho note says pain flared when she started lifting at a new job | 14,18 | 14,18 |
| c0001-24 | found_correct_page | ISO ClaimSearch hit: prior cervical claim dated 11/2019 | 19 | 8,9,11,16,19 |

## Missed facts

- c0001-06: Insured says he only 'tapped' the car at about 10 mph, but the witness says he came in 'faster than a tap'
- c0001-07: Repair estimate is $3,184.62
- c0001-09: Claimant told us on 03/20/2026 she had no lawyer, yet said 'my lawyer says' in the same statement; letter of representation is dated 06/02/2026
- c0001-15: MRI 07/29/2026 shows a mild C5-C6 disc bulge that 'may be degenerative'; charge $2,150.00

## Second opinion from a model grader (shown with its evidence)

| id | model says found | model says page ok | quote from briefing |
|---|---|---|---|
| c0001-01 | True | True | Date of loss: March 14, 2026 |
| c0001-02 | True | True | Demand asks for the full bodily injury policy limit of $50,000.00 |
| c0001-03 | True | True | he was cited for following too closely |
| c0001-04 | True | True | she refused EMS at the scene |
| c0001-05 | True | True | Fenwick stated he looked at his GPS when the light turned green |
| c0001-06 | False | False |  |
| c0001-07 | False | False |  |
| c0001-08 | True | True | claimant reported a 2019 whiplash injury in her recorded statement |
| c0001-09 | False | False |  |
| c0001-10 | True | True | ER record lists the date of service as March 13, 2026 (one day before the accident), while the billing invoice lists March 15, 2026 |
| c0001-11 | True | True | $4,870.00 ER |
| c0001-12 | True | True | the clinic ledger shows a total of $3,640.00 |
| c0001-13 | True | True | Chiropractic statement in the demand duplicates invoice INV-2204 ($2,170.00), which is already included in the $3,640.00 ledger |
| c0001-14 | True | True | Treatment gap of nearly three months occurred between chiropractic discharge on April 24, 2026, and the orthopedic consult on July 15, 2026 |
| c0001-15 | True | True | a subsequent cervical MRI revealed a C5-C6 disc bulge noted as possibly degenerative |
| c0001-16 | True | True | Documented medical bills totaled by the adjuster equal $11,045.00 |
| c0001-17 | True | True | Demand asks for the full bodily injury policy limit of $50,000.00 |
| c0001-18 | True | True | Policy-limit demand expires: September 4, 2026 at 5:00 PM |
| c0001-19 | True | True | Demand letter, ER records, and chiropractic notes claim no prior neck injury, but claimant reported a 2019 whiplash injury in her recorded statement, confirmed  |
| c0001-20 | True | True | Total specials claimed in demand: $16,730.00 ($14,330.00 medical plus $2,400.00 lost wages) |
| c0001-21 | True | True | Demand letter includes $1,115.00 for ambulance transport, but the police report and claimant's statement confirm she refused EMS at the scene |
| c0001-22 | True | True | Wage loss claimed is $2,400.00 (about 9 days); the employer verified 3 missed days (March 16, 17, 18, 2026) at $260.00 per day, totaling $780.00 |
| c0001-23 | True | True | Orthopedic note states pain flared after lifting at a new job; employer confirmed claimant began a warehouse role on June 1, 2026 |
| c0001-24 | True | True | confirmed by an ISO claim match from November 2019 |

Bullets the grader says are not fully supported by their cited pages: 0 of 28
