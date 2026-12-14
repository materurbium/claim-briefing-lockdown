# Run status: no real run happened

Tried on Dec 13, 2026 (evening, ET) with the Google Gemini key Geoffrey provided.

- The key works for listing models. The live models list included gemini-3.8-flash, gemini-3.7-flash, gemini-3.6-flash, gemini-3.5-flash, gemini-2.5-flash, gemini-2.5-pro and gemini-3.1-pro-preview.
- Every generate request was refused with HTTP 402: "Your prepayment credits are depleted." I tried 16 model names (flash, pro, lite and preview versions, 2.5 through 4), and all returned 402. So no free-tier model was usable with this key.
- Because 402 is a billing error, the retry logic (which retries rate limits and server errors) did not retry.
- `run_all.py --provider gemini --model gemini-3.8-flash --llm-grade` stopped on the first claim. No briefing was created, so there are no briefings or scores here.
- `results/fixture_demo/` is still only the hand-written TEST FIXTURE from before, not tool output.
