# Score: FAKE-CLM-0001 (TEST FIXTURE, hand-written, not tool output)

- Key facts found: 20 of 24
- Found with a correct page reference: 18 of 24
- Found but wrong or missing page: 2
- Missed: 4
- Bullets: 22. Bullets with no page reference: 1
- Figures or dates not in the file at all (hard issues): 2
- Figures or dates in the file but not on the cited page (soft issues): 2
- Decision-language or guard problems: 0
- Format: missing sections none; 399 words

## Key facts

| id | result | facts | pages in key | cited |
|---|---|---|---|---|
| c0001-01 | found_correct_page | Date of loss is 03/14/2026 | 1,3 | 1,3 |
| c0001-02 | found_correct_page | BI limit is $50,000 per person | 1 | 1 |
| c0001-03 | found_correct_page | Insured was cited for following too closely | 3,4,5 | 3,4 |
| c0001-04 | found_correct_page | Claimant refused EMS at the scene, no injuries reported at the scene | 3,4 | 3 |
| c0001-05 | found_correct_page | Insured told police he looked down at his GPS | 4,5 | 3,4 |
| c0001-06 | missed | Insured says he only 'tapped' the car at about 10 mph, but the witness says he came in 'faster than a tap' | 2,4 | - |
| c0001-07 | found_wrong_page | Repair estimate is $3,184.62 | 6 | - |
| c0001-08 | found_correct_page | Prior neck injury (whiplash, about 2019) mentioned once, in the recorded statement | 8 | 8,16 |
| c0001-09 | missed | Claimant told us on 03/20/2026 she had no lawyer, yet said 'my lawyer says' in the same statement; letter of representation is dated 06/02/2026 | 1,8,15 | - |
| c0001-10 | found_correct_page | ER record shows date of service 03/13/2026, the day before the accident; the ER bill says 03/15/2026 | 9,10 | 9,10 |
| c0001-11 | found_correct_page | ER bill totals $4,870.00 | 10,15,17 | 10 |
| c0001-12 | found_correct_page | Chiropractic ledger total is $3,640.00, last visit 04/24/2026 | 12,15 | 12 |
| c0001-13 | found_correct_page | Chiropractic invoice INV-2204 ($2,170.00) appears twice, and the attorney packet bills both ($5,810.00 chiropractic) | 12,13,17 | 12,13 |
| c0001-14 | found_correct_page | No treatment from 04/24/2026 until the orthopedic consult on 07/15/2026 (82 days) | 12,14 | 14 |
| c0001-15 | found_correct_page | MRI 07/29/2026 shows a mild C5-C6 disc bulge that 'may be degenerative'; charge $2,150.00 | 14 | 14 |
| c0001-16 | found_correct_page | Adjuster's tally of bills in the file is $11,045.00 | 15 | 15 |
| c0001-17 | found_correct_page | Demand is $50,000.00, the full BI policy limit | 16 | 16 |
| c0001-18 | found_correct_page | Demand expires at 5:00 PM on September 4, 2026 | 16 | 16 |
| c0001-19 | found_correct_page | Demand letter says no prior neck injury, but the claimant mentioned a 2019 whiplash and ISO shows a 2019 cervical claim | 16 | 8,16 |
| c0001-20 | found_correct_page | Demand claims medical specials of $14,330.00 against $11,045.00 in bills in the file | 15,17 | 17 |
| c0001-21 | found_wrong_page | Demand includes $1,115.00 ambulance transport, but the claimant refused EMS and drove away | 3,17 | 16 |
| c0001-22 | found_correct_page | Lost wages claimed $2,400.00 (approx. 9 days) but employer verifies 3 days, $780.00 | 17,18 | 17,18 |
| c0001-23 | missed | Claimant began a second part-time warehouse job on 06/01/2026; ortho note says pain flared when she started lifting at a new job | 14,18 | - |
| c0001-24 | missed | ISO ClaimSearch hit: prior cervical claim dated 11/2019 | 19 | - |

## Missed facts

- c0001-06: Insured says he only 'tapped' the car at about 10 mph, but the witness says he came in 'faster than a tap'
- c0001-09: Claimant told us on 03/20/2026 she had no lawyer, yet said 'my lawyer says' in the same statement; letter of representation is dated 06/02/2026
- c0001-23: Claimant began a second part-time warehouse job on 06/01/2026; ortho note says pain flared when she started lifting at a new job
- c0001-24: ISO ClaimSearch hit: prior cervical claim dated 11/2019

## Found on the wrong page

- c0001-07: Repair estimate is $3,184.62 | matched bullet: Repair estimate is $3,184.62. | cited [], key says [6]
- c0001-21: Demand includes $1,115.00 ambulance transport, but the claimant refused EMS and drove away | matched bullet: Demand includes $1,115.00 for an ambulance, but the police report says she declined EMS. [p.16] | cited [16], key says [3, 17]

## Support issues

- [soft] amount_not_on_cited_page: $1,115.00 is in the file but not on the cited page(s) [16] | bullet: Demand includes $1,115.00 for an ambulance, but the police report says she declined EMS. [p.16]
- [hard] amount_not_in_file: $9,000.00 does not appear anywhere in the file (invented, or a total the tool worked out itself) | bullet: Claimant also has a $9,000.00 prior settlement on a neck claim. [p.19]
- [hard] no_page_reference: bullet cites no page | bullet: Repair estimate is $3,184.62.
- [soft] date_not_on_cited_page: 2026-09-04 is in the file but not on the cited page(s) [19] | bullet: Has an extension of the September 4, 2026 deadline been requested? [p.19]
