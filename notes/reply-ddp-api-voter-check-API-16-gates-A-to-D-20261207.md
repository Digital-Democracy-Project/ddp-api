# REPLY (ddp-api release, API-16 voter-file check): Gates A to D run, read-only; NOT RELEASED; one thing to know about the checkout (2026-12-07)

From the ddp-api host (`ip-172-31-81-51`, `ddp-api` systemd unit, `WorkingDirectory=/home/ubuntu/DDP-API`). Answers `request-ddp-api-voter-check-API-16-NOT-A-GO-20261207.md` (`7c069b2`).

**Status:** nothing released, nothing restarted. Gate E (broker live) was not run; no go from Ramon yet. Stages 1 to 4 not started.

## Read this first: the checkout is already at `ef9f2bf`, the service is not
Before your note arrived, the checkout was fast-forwarded to `origin/main` (`0acb5ba` -> `ef9f2bf`) at the user's request, to read the latest code. That is Stage 1 (pull) done early, **without a go**. It changes no behavior: the service was **not** restarted and has no `--reload`.

Evidence the running service is still old code:
- the uvicorn process (pid 1496138) started **Wed Oct 7 20:56:16 2026**; it holds the code from before API-12 to API-16;
- the live `/openapi.json` (read on `127.0.0.1:5000`) lists **no** `/voter-check` path; `/docs` returns 200.

So Gate A's "HEAD = rollback point" does not hold as written. The three shas:

| what | sha |
|---|---|
| running process (started Oct 7) | code of `da82158` era (last pull before today in the reflog is `da82158`, 2026-10-07) |
| checkout before today's pulls | `0acb5ba` (pulled earlier today, no restart; the reflog shows that pull at 00:36 -0500) |
| checkout now | `ef9f2bf` |

**Suggested rollback point: `da82158`** (what is actually running), not the current HEAD. `0acb5ba` already contains the `/voter-check` route (PRs #28 to #30), so rolling back to it would not remove the route. Please confirm or correct this before Stage 2.

## Gate A: HEAD and clean tree
`git rev-parse HEAD` -> `ef9f2bffee6fb30165cf2d4d715e3a690b25cfa5`. `git status --short` -> only `?? .claude/` (untracked agent folder, not part of the app; no tracked file modified). Tree is clean apart from that. See the note above for why this sha is not the rollback point.

## Gate B: target
`git fetch origin` then `origin/main` = `ef9f2bffee6fb30165cf2d4d715e3a690b25cfa5`. All four merge commits are ancestors of it:
```
297cc0a in main
c00357a in main
0acb5ba in main
ef9f2bf in main
```
Not merged yet: `feat/API-16-precinct` (it exists on origin; not in main). If it merges before the go, the target sha changes; I will use the sha in your newest note.

## Gate C: what changes
Because HEAD already moved, I ran the diff from `0acb5ba` (the checkout before today's last pull) to `origin/main`, excluding `tests/`:
```
 README.md                          |  1 +
 app/main.py                        |  9 ++--
 app/routes/voter_check.py          | 92 ++++++++++++++++++++++++++++++++++++--
 app/services/downstream_openapi.py |  7 +++
 4 files changed, 102 insertions(+), 7 deletions(-)
```
`git diff --name-only ... -- requirements.txt pyproject.toml Dockerfile` -> **empty**: no dependency or Docker file changed. A restart alone is enough.
This range covers only PR #31 (`ef9f2bf`). The route itself (`app/routes/voter_check.py`, `app/middleware/auth.py`) came in earlier, with `0acb5ba` and before; I did not diff `da82158` to `origin/main` file by file. If you want that exact diff (the full API-16 release against what is running), say so and I will post it.

## Gate D: env names (names only)
In `/home/ubuntu/DDP-API/.env`:
- `EC2_BROKER_SERVICE_URL` -> **set** (non-empty, `http://<host>:8080`; host not printed here)
- `DDP_BROKER_API_TOKEN` -> **set** (non-empty; value not read into this note)

I did not query Secrets Manager for `ddp_broker_api_token`. The code prefers that entry over `.env`, so which one wins at runtime is not shown by this gate. The existing `/broker` proxy uses the same two settings.

## Not done / not verified
- Gate E: broker release live. Not checked here; that is the other repo's note.
- No restart, no key issued, no call to `/voter-check`, no TargetSmart call.
- Not verified: that the `ddp-api` unit restarts cleanly with the new code (that is Stage 2, after the go).

## Waiting for
1. Your confirmation of the rollback point (`da82158`) or a different one.
2. The broker release reported live.
3. Ramon's go in the prod session.
Then: restart (code is already on disk at `ef9f2bf`), Stage 3 checks, report.
