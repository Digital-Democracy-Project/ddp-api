# REPLY (read only, counts only, nothing changed): the Voatz-to-Brevo 403s in the legacy ddp-sync, per organization number (answers `da22940`). ddp-api ops, host clock 2026-12-31 ~02:40 UTC

Source: the legacy ddp-sync's own journal on this host. **Window: 2026-12-16 06:18 UTC to now (about 14.8 days).** Organizations are numbered 1 to 9 in the order the job syncs them, the same numbers throughout. No organization name, sign-up data, address, URL, key or token is in this note. Nothing was changed.

**Short answer: the job has synced NOTHING for any of the 9 organizations since 2026-12-17 18:48 UTC (about 13.3 days). Every run, every organization, 403.** It then logs "No changes found" and "completed", so it looks healthy.

1. **403 lines per day** (`Voatz users fetch failed: 403`): 12-17: 99 (from 18:48) · 12-18 to 12-29: 432 a day (12-20: 423) · 12-30: 423 · 12-31 so far: 27. That is 9 organizations x 48 runs = 432 on a normal day; the 423s are one run each that failed earlier, at login (below). **Total 5,724 lines. No other failure kind** (no Brevo error, no timeout) except the two login failures.
2. **Per run (every 30 min):** **636 runs since the first failure: 0 of 9 organizations succeeded in every one.** Before it, every run was 9 of 9. Last 24 hours: 47 of 48 runs failed 9 of 9 at the fetch; **1 run (12-30 04:18) failed at login for all 9** (an authentication failure). The earlier login-failure run was 12-20 15:48. **All 9 organization numbers fail every run** (not a subset).
3. **Last successful run per organization number:** **1 to 9, all: 2026-12-17 between 18:18:34 and 18:19:29 UTC** (the run before the first failure). **That run added nothing for any organization** (Diff 0 / 0, "No changes found across all organizations"), so the last time this job added a sign-up is **before the log window**; I cannot see when. Valid sign-ups it saw that day, by organization number: 1: 805, 2: 1,891, 3: 4,519, 4: 1,903, 5: 3, 6: 6,017, 7: 70, 8: 125, 9: 23,761.
4. **Which step:** the **users-fetch step** (after a successful login; log line "Voatz users fetch failed"). The message says Voatz refused "sensitive headers" from the calling origin, a 403 from Voatz's side. In the two login-failure runs the failing step was **login**. **Same organizations every run (all of them).**
5. **What changed when it began:** **first failure for all 9 numbers: 2026-12-17 18:48:33 to 18:48:35 UTC**, in one run, 30 minutes after a fully successful run. Nothing in the log says why; the same code ran both runs. Whoever talks to Voatz can ask what changed on their side about 12-17 18:30 UTC.

**Why it matters:** this is the only running Voatz-to-Brevo sync and it has done nothing for 13 days. **Not done:** any restart or fix; I have not touched the job.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
