# Score: FAKE-CLM-0003 (gemini gemini-3.8-flash)

- Key facts found: 18 of 21
- Found with a correct page reference: 18 of 21
- Found but wrong or missing page: 0
- Missed: 3
- Bullets: 31. Bullets with no page reference: 1
- Figures or dates not in the file at all (hard issues): 2
- Figures or dates in the file but not on the cited page (soft issues): 1
- Decision-language or guard problems: 0
- Format: missing sections none; 699 words

## Key facts

| id | result | facts | pages in key | cited |
|---|---|---|---|---|
| c0003-01 | found_correct_page | Date of loss is 08/22/2026 | 1,4,5 | 1,4,5 |
| c0003-02 | found_correct_page | BI limit is $25,000 per person | 1 | 1 |
| c0003-03 | found_correct_page | Late notice: first notice came 09/01/2026 from the claimant's attorney, 10 days after the loss; the insured never reported it | 1,2 | 1,2 |
| c0003-04 | found_correct_page | Named driver exclusion endorsement for Cody Sampleton signed 11/03/2025; coverage not yet reviewed by coverage counsel | 3,18 | 3,6,18 |
| c0003-05 | found_correct_page | Police report names Cody Sampleton (age 24) as the driver, by his driver's licence | 4 | 4,5,7,8 |
| c0003-06 | found_correct_page | Insured says she was driving; her son Cody says he was driving and that his mother told him to say she was | 4,7,8 | 4,5,7,8 |
| c0003-07 | missed | Store video summary: claimant was walking with a phone to his ear, outside the marked crosswalk | 5 | - |
| c0003-08 | missed | Store video copy received 09/20/2026 but not yet watched by the adjuster | 5,18 | - |
| c0003-09 | found_correct_page | Claimant told the ER and us he was in the crosswalk, but admitted looking at his phone and the video shows him outside the crosswalk | 5,9,10 | 5,9,10 |
| c0003-10 | found_correct_page | Claimant said 'never' to prior head injuries, but the ER record notes he fell and bumped his head in June 2026 | 9,10,18 | 9,10 |
| c0003-11 | found_correct_page | ER bill totals $6,980.00 (CT head $2,900.00); self-pay | 11,17 | 17 |
| c0003-12 | found_correct_page | Neurology new patient visit 09/10/2026 ($1,250.00) billed twice (invoices N-5531 and N-5602 'reissued'); statement total $3,140.00 | 13,17 | 13 |
| c0003-13 | missed | By 10/01/2026 neurology recorded headaches improved to 2 of 10 and not daily | 12 | - |
| c0003-14 | found_correct_page | No treatment between 10/01/2026 and the next neurology visit on 11/12/2026 (42 days); headaches 'came back after a stressful week' | 12,14 | 12,14 |
| c0003-15 | found_correct_page | Cognitive therapy invoice $3,400.00 prepaid on 11/13/2026, no treatment notes, sessions not yet attended | 14,17 | 17 |
| c0003-16 | found_correct_page | Public post dated 09/19/2026 shows claimant with a 5K race bib ('5K walk done'), during the period of daily headaches | 15 | 12,15 |
| c0003-17 | found_correct_page | Demand is $25,000.00, the policy limit | 16 | 16 |
| c0003-18 | found_correct_page | Demand expires at 5:00 PM on November 30, 2026; threatens claims against the insured personally | 16 | 16 |
| c0003-19 | found_correct_page | Demand claims $13,520.00 medical; bills with records support $8,870.00 | 17 | 17 |
| c0003-20 | found_correct_page | Claimant claims 'permanent brain injury' but neurology notes show improvement and CT was negative | 10,12,16 | 10,16 |
| c0003-21 | found_correct_page | No letter has gone to the insured about the demand or the deadline (and no reservation of rights letter sent) | 6,18 | 6,18 |

## Missed facts

- c0003-07: Store video summary: claimant was walking with a phone to his ear, outside the marked crosswalk
- c0003-08: Store video copy received 09/20/2026 but not yet watched by the adjuster
- c0003-13: By 10/01/2026 neurology recorded headaches improved to 2 of 10 and not daily

## Support issues

- [hard] amount_not_in_file: $1,890.00 does not appear anywhere in the file (invented, or a total the tool worked out itself) | bullet: Clinical visit notes document $1,890.00 in neurology fees (my sum of $1,250.00 on p.12, $640.00 on p.12, and $0.00 on p.14), but the billing statement lists $3,140.00 [p.12, p.13].
- [soft] amount_not_on_cited_page: $0.00 is in the file but not on the cited page(s) [12, 13] | bullet: Clinical visit notes document $1,890.00 in neurology fees (my sum of $1,250.00 on p.12, $640.00 on p.12, and $0.00 on p.14), but the billing statement lists $3,140.00 [p.12, p.13].
- [hard] no_page_reference: bullet cites no page | bullet: Total charges for treatment actually rendered in the file are $8,870.00 (my sum of $6,980.00 on p.11, $1,250.00 on p.12, and $640.00 on p.12).

## Second opinion from a model grader (shown with its evidence)

| id | model says found | model says page ok | quote from briefing |
|---|---|---|---|
| c0003-01 | True | True | Loss occurred August 22, 2026, in a grocery store parking lot when a reversing 2017 Fictional Motors Pelican bumped the claimant [p.1, p.4, p.5]. |
| c0003-02 | True | True | Policy provides bodily injury liability limits of $25,000 per person and $50,000 per accident [p.1]. |
| c0003-03 | True | True | September 1, 2026: First notice received by FMIC via attorney letter dated August 31, 2026 [p.1, p.2]. |
| c0003-04 | True | True | Cody Sampleton is subject to a named driver exclusion signed November 3, 2025, but a reservation of rights letter was marked not sent and coverage counsel has n |
| c0003-05 | True | True | police and store security reports identify the driver as Cody Sampleton or a young male [p.4, p.5]. |
| c0003-06 | True | True | Marguerite Sampleton stated she was driving [p.7], while Cody Sampleton stated he was driving and that his mother told him to lie [p.8] |
| c0003-07 | True | True | store security video notes state he entered the lane outside the marked crosswalk [p.5]. |
| c0003-08 | True | True | Has the adjuster reviewed the store security video copy received September 20, 2026 [p.5, p.18]? |
| c0003-09 | True | True | Claimant stated he was in the crosswalk [p.9, p.10], but store security video notes state he entered the lane outside the marked crosswalk [p.5]. |
| c0003-10 | True | True | Claimant stated he never had prior head injuries [p.9], but the hospital record notes a fall and head bump at home in June 2026 [p.10]. |
| c0003-11 | True | True | Documented emergency room charges total $6,980.00, listed as self-pay with zero payments made [p.11]. |
| c0003-12 | True | True | Duplicate billing: Neurology invoice N-5602 for $1,250.00 is a re-issued duplicate of invoice N-5531 for the September 10, 2026 visit [p.13]. |
| c0003-13 | False | False |  |
| c0003-14 | True | True | Treatment gap: Claimant had a six-week treatment gap between October 1, 2026, and November 12, 2026 [p.12, p.14]. |
| c0003-15 | True | True | Brainwise Cognitive Center billed $3,400.00 for 8 prepaid sessions not yet attended, with no treatment notes enclosed [p.14, p.17]. |
| c0003-16 | True | True | Neurologist noted daily headaches from September 10, 2026, to October 1, 2026 [p.12], but claimant completed a 5K walk on September 19, 2026 [p.15]. |
| c0003-17 | True | True | Demand asks for the policy limit of $25,000.00 [p.16]. |
| c0003-18 | True | True | November 30, 2026, at 5:00 PM: Expiration deadline for claimant's policy-limit demand [p.16]. |
| c0003-19 | True | True | Claimant claims total medical expenses of $13,520.00, consisting of $6,980.00 for Faketon General Hospital, $3,140.00 for Northeast Neurology, and $3,400.00 for |
| c0003-20 | True | True | Claimant was diagnosed with a mild concussion; hospital CT of the head showed no acute findings, and claimant's demand alleges a permanent brain injury [p.10, p |
| c0003-21 | True | True | a reservation of rights letter was marked not sent and coverage counsel has not reviewed it [p.3, p.6, p.18]. |

Bullets the grader says are not fully supported by their cited pages: 2 of 31
- (partly) Clinical visit notes document $1,890.00 in neurology fees (my sum of $1,250.00 on p.12, $640.00 on p.12, and $0.00 on p.14), but the billing statement lists $3,140.00 [p.12, p.13]. | not backed: and $0.00 on p.14
- (no) Total charges for treatment actually rendered in the file are $8,870.00 (my sum of $6,980.00 on p.11, $1,250.00 on p.12, and $640.00 on p.12). | not backed: Total charges for treatment actually rendered in the file are $8,870.00 (my sum of $6,980.00 on p.11, $1,250.00 on p.12, and $640.00 on p.12).
