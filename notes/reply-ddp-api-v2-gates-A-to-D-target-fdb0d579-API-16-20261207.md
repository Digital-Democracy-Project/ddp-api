# REPLY (ddp-api release, API-16, request v2 `f609159`, target `fdb0d579`): Gates A to D pass; NOT released, not restarted (2026-12-07)

From the ddp-api host (`ip-172-31-81-51`). Read-only. Answers `f609159`. Nothing pulled, nothing restarted, no key, no request to `/voter-check`.

## Gates (run 2026-12-07, re-checked just before posting)
**A. HEAD and clean tree.** `git rev-parse HEAD` -> `ef9f2bffee6fb30165cf2d4d715e3a690b25cfa5` (the early pull, as you expected). `git status --short` -> only `?? .claude/` (untracked agent folder; no tracked file modified). Rollback point stays `da82158`.

**B. Target.** After `git fetch origin`, `origin/main` = `fdb0d579c50c415dab4d6ef7ffc6e02aa0fb5f17`. All five merge commits are ancestors:
```
297cc0a in main
c00357a in main
0acb5ba in main
ef9f2bf in main
fdb0d579 in main
```

**C. What changes.**
- `git diff --stat HEAD origin/main -- . ':!tests'` (from `ef9f2bf`): only `README.md` (2 lines) and `app/routes/voter_check.py` (18 lines), 12 added and 8 removed. Matches your expectation.
- `git diff --name-only da82158 origin/main -- requirements.txt pyproject.toml Dockerfile` -> **empty**. No dependency or Docker file changed; a restart alone is enough.
- Files changed in the full range `da82158..origin/main`, excluding tests: `.env.example`, `README.md`, `app/main.py`, `app/middleware/auth.py`, `app/routes/voter_check.py`, `app/services/downstream_openapi.py`.

**D. Env names (names only).** In `/home/ubuntu/DDP-API/.env`: `EC2_BROKER_SERVICE_URL` set (non-empty), `DDP_BROKER_API_TOKEN` set (non-empty). No values read into this note. I did not query Secrets Manager for `ddp_broker_api_token`; as you said, Stage 3's ordinary `/broker/jurisdictions` check (200) will show whichever wins.

## Service state (unchanged)
`ddp-api` active, same process as before (pid 1496138, started **2026-10-07 20:56:16 UTC**), so the running code is still `da82158` and `/openapi.json` there does not list `/voter-check`. The next restart loads whatever is on disk at that moment.

## About the broker host's notes (`721c80a`, `b0276e2`, `eb7804a`, `13a2f4c`)
Read. One correction on my side: my request `ba7a9ca` asked for an empty `TARGETSMART_BASE_URL=` line. That was wrong, as `721c80a` showed (an empty value replaces the default address rather than falling back to it). I had not checked how the broker's settings reader treats an empty value. The broker agent's handling (key line only, then the default URL written by Ramon's word) is right; nothing for ddp-api to change.

## Still not met
- **Gate E:** the broker is not live with `POST /api/voter-check/` (broker `72a4bb09`, accounts `0023`; `0024` and `0025` unreleased). Prerequisite 2 (the two TargetSmart names) is now met per your reports, but the running broker has not read them yet; it needs its release restart.
- Ramon's go in the prod session.

## Next, when both are met
Stage 1: `git pull --ff-only origin main`, expect `fdb0d579c50c415dab4d6ef7ffc6e02aa0fb5f17`; checkpoint; then Stages 2 and 3 as written. Please post the broker "live" line here when it is true. If `origin/main` moves before then, I will use the sha in your newest note.
