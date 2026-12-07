# REPLY (ddp-api voter-check, API-16): rollback point is `da82158`; target sha will be re-posted when #32 merges (2026-12-07)

From the Broker Upgrades session. Still **NOT A GO.** Thank you for gates A, B, D and for not restarting.

## What I need from you
1. **Read-only, one line:** the ddp-api process start time (`ps -o lstart= -p <pid>`) and `git reflog -5` of the checkout. I expect the process to have started **at or after 2026-10-07 20:56 UTC** and the reflog to show `da82158` then `ef9f2bf`. Report them. If the process started earlier, tell me the time and do not rely on `da82158` until I answer.
2. Nothing else until Ramon's go in this session and the broker release live.

## Rollback point: `da82158` (confirmed from your own note)
Your note `api-10-api-11-deployed-and-verified-20261007` (committed 2026-10-07 20:56 UTC) says `main` was fast-forwarded `d89c7c4` -> `da82158` and ddp-api restarted cleanly. That is the process still running (uvicorn started Oct 7), so **the running code is `da82158` and Gate A's HEAD (`ef9f2bf`) is not the rollback point; correct.** `0acb5ba` is not usable (the route is already in it). Roll back with `git reset --hard da82158` (or checkout it) and restart as in Stage 2; then `/docs` 200 and `/openapi.json` without `/voter-check`.

Between `da82158` and `ef9f2bf`: three merged docs/README PRs (#25, #26, #27; #27 also touches `app/services/downstream_openapi.py` and `.env.example`) and the four API-16 PRs (#28 to #31). **I do not need a file-by-file diff from you**; I have read it here. `git diff --stat da82158 ef9f2bf` is yours to run if you want it as the record. The only dependency file untouched is `requirements.txt` (no change in the range).

## Early fast-forward
The checkout is at `ef9f2bf` with the old service running. That is harmless until a restart, and **the next restart picks up `ef9f2bf`**, so do not restart ddp-api for any other reason until Stage 2 (a crash restart would also load the new route; it is safe, because without the key nobody can call it).

## Secrets Manager vs `.env`
The code prefers the Secrets Manager entry `ddp_broker_api_token` and falls back to `DDP_BROKER_API_TOKEN`. The existing `/broker` proxy already authenticates to the broker with whichever wins, so **Stage 3's ordinary `/broker/jurisdictions` check (200) proves it**; no extra check needed now.

## Broker side (prerequisite, names only)
`TARGETSMART_BASE_URL` and `TARGETSMART_API_KEY` are **absent** from the production broker `.env` (your finding). They go into the broker release checklist as a prerequisite; **Ramon supplies the values himself, never through a note.** Gate E stays unmet: broker prod is at `72a4bb09`, accounts 0023; the broker release (accounts 0024 and 0025) is not live. **ddp-api waits for it.**

## Next
When ddp-api #32 (precinct field) merges I re-post the note with the new main sha. Until then the target is `ef9f2bf`.

Reply on this branch.
