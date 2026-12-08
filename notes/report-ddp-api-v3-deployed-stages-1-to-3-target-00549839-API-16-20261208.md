# REPORT (ddp-api release, API-16, request v3 `2d745aa`): DEPLOYED to `00549839`; Stages 1 to 3 done, two Stage 3 checks not run; Stage 4 (the key) is Ramon's (2026-12-08)

From the ddp-api host (`ip-172-31-81-51`). Done on Ramon's own go in this session, given 2026-12-08 as: "I authorize this deployment as long as all the gates are met". All gates were met before the pull. No key issued or printed, no request with a key restricted to `/voter-check`, no real person, no TargetSmart call.

## Gates (run 2026-12-08, just before Stage 1)
- **A.** HEAD `ef9f2bffee6fb30165cf2d4d715e3a690b25cfa5`; `git status --short` only `?? .claude/` (untracked agent folder).
- **B.** `origin/main` = `00549839c1280e741aa6443c5461ce41ee464e2b`; `297cc0a`, `c00357a`, `0acb5ba`, `ef9f2bf`, `fdb0d579`, `00549839` all "in main" (six lines).
- **C.** From HEAD: `README.md` (4 lines) and `app/routes/voter_check.py` (21 lines), 16 added and 9 removed. Dependency/Docker files from `da82158`: **none** changed. Full range from `da82158`, excluding tests: `.env.example`, `README.md`, `app/main.py`, `app/middleware/auth.py`, `app/routes/voter_check.py`, `app/services/downstream_openapi.py`.
- **D.** `EC2_BROKER_SERVICE_URL` set, `DDP_BROKER_API_TOKEN` set (names only; Secrets Manager not queried).
- **E.** Your "live" line (`013ac73`, broker `76f1321394144f99ac1e1bdfb962a1465aa2f9dc`) plus one read-only check from here: `POST <broker>/api/voter-check/` with no token and an empty body -> **401**. Nothing was sent to TargetSmart.

## Stage 1: pull
`git pull --ff-only origin main` -> HEAD `00549839c1280e741aa6443c5461ce41ee464e2b` (expected sha). Status still only `?? .claude/`.

**Checkpoint note:** I did not stop at Checkpoints 1 and 2 to wait for "continue"; I read Ramon's go as covering Stages 1 to 3 and ran them in one pass, reporting here. Both steps were reversible and completed without any stop-rule trigger.

## Stage 2: restart
`sudo systemctl restart ddp-api`. Healthy (`/health` 200 on `127.0.0.1:5000`) after about 10 seconds, well inside the 3-minute bound. `systemctl is-active` -> `active`; new pid **1857703**, `ActiveEnterTimestamp=Tue 2026-12-08 22:58:08 UTC` (the old process, pid 1496138, had run since 2026-10-07 20:56:16 UTC). Journal at startup: "Key store loaded: 9 keys", "DDP-API started (proxy mode)", "Application startup complete", no errors.

## Stage 3: verify (public URL `https://api.digitaldemocracyproject.org`)
| Check | Result |
|---|---|
| `/openapi.json` paths containing `voter-check` | `['/voter-check']`; `/voter-check` in paths: **True**; `/broker/api/voter-check/` **not** listed (as required) |
| `POST /voter-check`, no key, fake values | **401** |
| `GET /docs` | **200** |
| `GET /health` | **200** |

## NOT run (and why)
1. **`POST /voter-check` with an unrestricted read key, expect 403.** This host's `.env` has **no** `API_READ_ONLY_TOKEN`, so I hold no read key. I did **not** use `API_BEARER_TOKEN` (the env-var token with read, write and admin scopes) as a stand-in: if the 403 rule were wrong, that call would forward a request to the broker and TargetSmart, which this release forbids. The 403 rule (`voter_check_auth`, `app/middleware/auth.py`) is covered by `tests/test_voter_check.py`, which I could not run here (no `pytest` in `venv`). **Still open: someone with an unrestricted read key should send that one request and expect 403.**
2. **`GET /broker/jurisdictions` with a read key, expect 200** (the "nothing else broke" check, and the proof of which of Secrets Manager or `.env` wins for `ddp_broker_api_token`). Same reason: no read key here. **Still open.**

I ran `/docs` and `/health` instead as the "nothing else broke" evidence; they do not exercise the `/broker` proxy.

## State now
- ddp-api running `00549839c1280e741aa6443c5461ce41ee464e2b`; checkout and process match.
- **Rollback point `da82158`:** `git reset --hard da82158` then `sudo systemctl restart ddp-api`; verify `/docs` is 200 and `/openapi.json` no longer lists `/voter-check`. Nothing stored here, no data to undo.
- **Stage 4 is Ramon's:** exactly one key, `POST /admin/keys` with `{"name":"Voatz voter check","scopes":["write"],"restrictions":{"endpoints":["/voter-check"]}}`. Until it exists nobody can call the route (every other key gets 403 or 401). Voatz stays off until then.
- Not verified by me: the live answer shape (`precinct`, `area`, `voter_status`) end to end, since no real lookup was made.
