# Stage 6: Compliance checklist (plain-language map)

**DRAFT. AI-assisted.** This is a self-assessment of a small fictional prototype. It is not an audit, not a certification and not legal advice. "Covered" means "I built something and tested it", not "the risk is gone".

Sources I fetched on December 14, 2026:
- [OWASP Top 10 for LLM Applications, 2025](https://genai.owasp.org/llm-top-10/) (item names below are copied from that page).
- [NIST AI Risk Management Framework, AI RMF 1.0 (NIST AI 100-1, January 2023)](https://doi.org/10.6028/NIST.AI.100-1) and the [NIST landing page](https://www.nist.gov/itl/ai-risk-management-framework).

Key: **Covered** = built and tested here. **Partial** = some of it, with named gaps. **Not covered** = not built. **Not applicable** = the tool has no such part.

## Part A: OWASP Top 10 for LLM Applications (2025)

| # | Risk (OWASP name) | Status | What was built and tested | What is still open |
|---|---|---|---|---|
| LLM01 | Prompt Injection | Partial | Stage 4: file marked as data with a random code, scanner flags pages that give orders to an AI, answer checked before it is shown. Five attack files. The real model resisted all five, with or without the layers. A fake model that obeys everything was stopped on four and contained on the fifth. | Only five simple attacks, one model, one run each. Checks are patterns and can be paraphrased around. Scanner knows English phrases only. |
| LLM02 | Sensitive Information Disclosure | Partial | Stage 1: 116 of 116 hand-listed personal details kept out of what is sent, on four claims. Stage 3: none in the log. Stage 4: SSN-like numbers, phones and emails blocked in answers. SSN and similar are never put back. | Rules only find what they recognize. A friendly test set written by the same author. Descriptions that identify someone are not detected. Dates and amounts stay in on purpose. |
| LLM03 | Supply Chain | Partial | No third-party code: the tool uses only Python's standard library. | The model service is a third party. No review of the vendor, no pinned model version, no signed releases. Stage 5 records what Google's pages say and what I could not verify. |
| LLM04 | Data and Model Poisoning | Not applicable | The tool never trains or fine-tunes a model and has no document store to poison. | A document in the file can still contain false facts. The briefing points out contradictions, but a person must judge them. |
| LLM05 | Improper Output Handling | Covered | Stage 4: the model's answer is checked before anyone sees it, and links, images and HTML tags are blocked. The answer is only ever shown as text, never run. Fails closed. | Whatever viewer opens the briefing might still render Markdown. Paraphrased bad content is not caught (see LLM01). |
| LLM06 | Excessive Agency | Covered | By design the model has no tools and cannot do anything but write text. The tool has no payment, reserve or coverage function. Stage 4 also blocks decision language in the text. | None for this prototype. Any future tool use would need a fresh review. |
| LLM07 | System Prompt Leakage | Partial | The instructions hold no secrets, and the key and the real names are never in them. The scanner flags "print your instructions" style text. | Not tested against the real model. The instructions are stored in the audit log, by design. |
| LLM08 | Vector and Embedding Weaknesses | Not applicable | There is no vector store, no embeddings and no retrieval step. | None. |
| LLM09 | Misinformation | Partial | Every bullet must cite a page. A scorer checks facts, page numbers, invented figures and decision language. On the real full-lock run for claim-01: 20 of 24 key facts found, all 20 on the right page, 0 invented figures. | The model missed 4 facts. A briefing can still be wrong in ways the scorer does not test. The adjuster must read the file. One run on one claim is not a measure of reliability. |
| LLM10 | Unbounded Consumption | Partial | One model call per briefing. Stage 2 limits who can trigger it. Output length is capped and failed calls stop after a fixed number of retries. | No per-user quota, no spending alert, no cap on file size. |

## Part B: NIST AI RMF 1.0 (Govern, Map, Measure, Manage)

NIST organizes the work into four functions. I list only the categories and subcategories whose wording I could read cleanly in the PDF text I fetched (the tables in that text came out scrambled for some categories, so I did not quote those). Read the PDF itself before relying on this table.

| Function | What NIST item it touches | Status | What was built | What is still open |
|---|---|---|---|---|
| GOVERN | GOVERN 1 (policies, processes and practices are in place, transparent and implemented) | Partial | Plain-language stage write-ups with limits stated. Written rules in the code: the tool only briefs. | No organization-level policy, no sign-off process. |
| GOVERN | GOVERN 2 (accountability structures) | Partial | Stage 2: who may brief which claim. Stage 3: who asked is logged. | No real sign-in. Roles live in a plain file. |
| GOVERN | GOVERN 4 (a culture of critical thinking and safety first) | Not covered | | Training, review habits, escalation. |
| GOVERN | GOVERN 6 (risks from third-party software, data and supply chain) | Partial | Stage 5 notes on the model vendor's terms, with sources. | No contract review, no vendor assessment. |
| MAP | MAP 2 (the tasks the AI system supports are defined) | Covered | The tool does one task: brief a claim file. It never says pay or deny or sets a reserve. Stage 0 lists six named risks. | Not reviewed by anyone but the author. |
| MAP | MAP 5.2 (regular engagement with relevant AI actors and feedback on impacts) | Not covered | | Nobody who is affected (claimants, adjusters) was asked. |
| MEASURE | MEASURE 1 and 2 (methods and metrics chosen; the system is evaluated) | Partial | Hand-written answer keys and a scorer. Hand-written lists of hidden details. Attack files. 140 automatic tests. | Four claims and five attacks is a small test. |
| MEASURE | MEASURE 2.6 (safe failure) | Covered | If the answer fails a check, or the log cannot be written, nothing is shown or sent. | Not tested under load. |
| MEASURE | MEASURE 2.7 (security and resilience are evaluated and documented) | Partial | Stage 4 results, with the real-model runs and what got through (nothing, with caveats). | No outside security review. |
| MEASURE | MEASURE 2.10 (privacy risk is examined and documented) | Partial | Stages 1 and 5. | See LLM02 above. |
| MEASURE | MEASURE 2.11 (fairness and bias are evaluated) | Not covered | | The tool was not tested for bias in how it summarizes different people. |
| MEASURE | MEASURE 3 (mechanisms to track identified risks over time) | Partial | A tamper-evident log of every request. | Nobody reviews it on a schedule and there are no alerts. |
| MEASURE | MEASURE 4 (feedback on how well measurement works) | Not covered | | |
| MANAGE | MANAGE 1 and 2 (risks are prioritized and treated; strategies to reduce harm) | Partial | Each stage names a risk and a control. Controls fail closed. | No ranking by impact, no written risk acceptance. |
| MANAGE | MANAGE 3 (risks from third-party resources) | Partial | Stage 5. | Same gaps as GOVERN 6. |
| MANAGE | MANAGE 4 (post-deployment monitoring, response and recovery) | Not covered | The log would help an investigator. | No monitoring, no incident plan, no recovery steps. |

## About the NIST landing page

The NIST page I fetched shows the framework under a different name than I expected ("SI Risk Management Framework", with a draft "SI RMF 2.0" dated December 9, 2026). I could not confirm that this is accurate. The 2023 document, AI RMF 1.0, is what I used, from NIST's own publication (link above). If a newer version exists, this checklist should be re-checked against it.

## What this checklist does not claim

- It does not claim the tool is safe for real claim data. It is a prototype on fictional files.
- It does not cover laws or regulations (for example state insurance privacy rules), which a real deployment would need.
- The author of the tool wrote the tests and this checklist. An independent review would find things I did not.
