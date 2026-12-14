# Locking the tool down, one stage at a time (DRAFT, AI-assisted)

Each stage names a risk, says what changed, and has a before and after test. Each stage is one local git commit. Everything uses fictional claims.

| Stage | Write-up | What it protects against |
|---|---|---|
| 0 | [00-baseline.md](00-baseline.md) | Starting point and its risks |
| 1 | [01-hide-personal-details.md](01-hide-personal-details.md) | Personal details going to the model |
| 2 | [02-who-can-see-what.md](02-who-can-see-what.md) | People briefing claims that are not theirs |
| 3 | [03-audit-log.md](03-audit-log.md) | No record, or a record that can be quietly edited |
| 4 | [04-leak-and-trick-tests.md](04-leak-and-trick-tests.md) | Hidden orders in the file, leaks in the answer |
| 5 | [05-data-handling.md](05-data-handling.md) | What leaves the machine, and Google's stated terms |
| 6 | [06-compliance-checklist.md](06-compliance-checklist.md) | Map to OWASP Top 10 for LLMs and NIST AI RMF, with gaps |
