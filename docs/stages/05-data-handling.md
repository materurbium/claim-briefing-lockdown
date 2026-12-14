# Stage 5: Where the data goes, and what the model company says it does with it

**DRAFT. AI-assisted.** Fictional claims only. This is a plain-language reading of public web pages, not legal advice. I fetched the three Google pages below on December 14, 2026. Terms change, so a real deployment must re-read them and have a lawyer review them.

## What leaves the machine

Only one thing: one web request per briefing, sent over the internet (HTTPS) to `generativelanguage.googleapis.com`, Google's Gemini API. It carries:

1. The instructions to the model (the same text every time, plus the random marker code).
2. The claim file **after** Stage 1 hiding. Names, addresses, phones, dates of birth, ID numbers and similar are tokens like `[PERSON_1]`.
3. The API key, in a request header. The key is not in the address and not in the body.
4. A length setting. No tools, no web search, no uploaded files, no saved context, no conversation history.

Anything else stays on the machine: the token table (the real names), the audit log, the signing key for the log, the assignments list and the final briefing with real names.

Not hidden from Google, because the briefing needs it: dollar amounts, dates of loss and treatment, page numbers, the facts of the claim (what happened, injuries, treatment) and, as Stage 1 admits, anything the rules did not recognize. Google also sees ordinary network facts such as the sender's internet address.

**Test:** `tests/test_stage5_data_leaving.py` (4 tests) replaces the network call with a recorder and checks all of the above: one request, one address, a body with only the instructions, the file text and a length setting, the key only in the header, and none of the 116 hand-listed personal details in anything sent, on all four claims. The recorder means nothing was actually sent during the test.

## What Google's pages say

**Which terms apply depends on whether the project is a "Paid Service".** Per the [Gemini API Additional Terms of Service](https://ai.google.dev/gemini-api/terms) (effective March 23, 2026):

> "Your access to Gemini API is a 'Paid Service' only when accessing the API through a Cloud Project associated with an active billing account."

**If it is a Paid Service**, the same page says:

> "When you use Paid Services, including, for example, the paid quota of the Gemini API, Google doesn't use your prompts (including associated system instructions, cached content, and files such as images, videos, or documents) or responses to improve our products, and will process your prompts and responses in accordance with the Data Processing Addendum for Products Where Google is a Data Processor. For Paid Services, Google logs prompts and responses for a limited period of time, solely for detecting and preventing violations of the Prohibited Use Policy to maintain the safety and security of the Services, and any required legal or regulatory disclosures. This data may be stored transiently or cached in any country in which Google or its agents maintain facilities."

In plain words: no training on your prompts, but Google keeps a copy for a limited time to check for misuse, and it may sit in any country where Google has facilities.

The [zero data retention page](https://ai.google.dev/gemini-api/docs/zdr) agrees and adds:

> "If your workload requires guaranteed zero data retention or enterprise data processing agreements, use Vertex AI."

That page also lists other things that keep data (Google Search grounding, saved conversation state in the Interactions API, uploaded files, explicit context caching). **This tool uses none of them**, as the test above shows.

**If it were an Unpaid Service** (free quota), the Terms say Google uses what you send to "provide, improve, and develop Google products and services and machine learning technologies", that "human reviewers may read, annotate, and process your API input and output", and "Do not submit sensitive, confidential, or personal information to the Unpaid Services." For a claims tool, the free tier is therefore not acceptable even with fictional data as a habit.

**Logging.** The [data logging page](https://ai.google.dev/gemini-api/docs/logs-policy) says logs of calls are kept for billing-enabled projects, are "private to your Google Cloud project", and "are separate from any logs held solely for abuse monitoring purposes". Logs are kept up to "a default maximum period of 55 days" and the retention can be set to 7, 14, 28 or 55 days. By default "prompts and responses within logs are not used for product improvement or development", but a project owner can choose to share log datasets with Google, and shared datasets are treated under the unpaid terms. The page says logging is on by default for Generate Content calls "in projects created on or after October 26, 2026", and can be turned off on the Logs page.

## What I could not verify

- **Whether Geoffrey's project counts as a Paid Service.** Prepaid credit was added, but I have not seen the project's billing page. The "no training" promise above is for Paid Services only.
- **Whether logging is on for his project**, and what the retention is set to. It could be on by default if the project is new enough. Nothing in this tool shares logs with Google.
- **How long the misuse-check copy is kept.** The Terms say "a limited period of time" and give no number. The 55 days on the logging page is for project logs, which are a different thing.
- **Which cache rules apply to the model used here (gemini-3.8-flash).** The zero data retention page describes different caching for different model families. I did not confirm which applies.
- **Where the data is stored.** The Terms say it may be in any country where Google or its agents have facilities.
- **Anything about legal duties for real claim data** (state insurance privacy rules, the company's contracts with its customers). Out of scope for this fictional project.

## What a real deployment would add (not built here)

- **Private connections.** Reach the model through a private network path instead of the open internet, and use the enterprise version of the model service (Vertex AI is the one Google's own page points to for guaranteed zero retention and enterprise data agreements).
- **Key management.** Keep the API key in a managed secret store with rotation and access logging, not in a file or an environment setting on a shared machine. Use one key per application so a leak can be traced and revoked.
- **Encryption at rest.** Encrypt the token table and the audit log on disk with keys the application operator does not hold, and keep copies of the audit log in write-once storage.
- **Real sign-in.** Take the user name from company sign-in (Stage 2's limit).
- **A signed data processing agreement** and a review of where the data may be stored.
- **A bigger redaction test set** on realistic data, possibly with a trained name finder alongside the rules (Stage 1's limit).
