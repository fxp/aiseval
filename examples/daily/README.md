# Daily Goldbach ledger

Cloud agent cron (`aiseval-goldbach-daily`, 01:00 UTC ≈ 09:00 Asia/Shanghai) compares live `goldbach.tech` APIs to the current AISEval freeze.

- `YYYY-MM-DD.json` — that day's check + deltas
- `INDEX.md` — running table

On material change the agent re-freezes, re-scores, and syncs the xiaopingfeng artifact.
