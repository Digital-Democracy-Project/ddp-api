# REQUEST (ddp-api release, API-16 voter-file check for Voatz): NOT A GO, waits for the broker release and for Ramon's go in the prod session (2026-12-07)

From the Broker Upgrades session. **STATUS: not cleared.** Do nothing below until (1) the broker release in the other repo's `notes/ops-handoff` is live and reported live by you, and (2) Ramon says go in this session. Reading and the read-only gates are fine at any time.

## What I need from you
1. Read this note. Run **Gates A to D now** (read-only) and report them.
2. After Ramon's go and the broker release being live: pull, restart, verify (Stages 1 to 3) and report.
3. Do NOT issue the Voatz key. Ramon does that himself (Stage 4).

## What this is, in plain words
A new route `POST /voter-check` on ddp-api for **Voatz only**. ddp-api has no database, so it forwards each call to ddp-broker-py (`POST /api/voter-check/`, same service token the `/broker` proxy already uses) and the broker asks TargetSmart. Only a **write** key restricted to exactly `/voter-check` may call it; everything else gets 403. Also: the broker's own internal route is hidden from `/docs`. No other route changes. No rate limit on this route (Ramon, 2026-12-07).

## Which commit
Target = `origin/main` of ddp-api **at the time you run Gate B; it must contain these merge commits** (all merged):

| PR | merge commit | what |
|---|---|---|
| #28 | `297cc0a` | the `/voter-check` route |
| #29 | `c00357a` | no rate limit on it |
| #30 | `0acb5ba` | broker's 429 and 5xx pass through with `Retry-After`; 401/403 from the broker become 503; others 502 |
| #31 | `ef9f2bf` | Swagger text for Voatz; the broker's internal route stays hidden |

**On 2026-12-07, `origin/main` is `ef9f2bf`.** A fifth PR (the precinct field in the answer, branch `feat/API-16-precinct`, head `d8c8fcc`) is **not merged yet**. If it merges before the go, I will re-post this note with the new main sha; **use the sha in the newest version of this note, and if none is stated, `ef9f2bf`.** The precinct field is empty until TargetSmart turns it on, so the route works without it.

## Prerequisites (all must be true)
1. **Broker release live first.** The production broker must serve `POST /api/voter-check/` (broker migration `accounts/0024`, and `accounts/0025` if the precinct PR is in the broker release). Without it ddp-api's route answers 502/503 and Voatz would be tested against nothing. If the broker release is not live, **ddp-api waits**.
2. **Broker settings** (names only; the broker note checks them): `TARGETSMART_BASE_URL`, `TARGETSMART_API_KEY` present in the production broker `.env`. Not verified by me.
3. **ddp-api settings** (names only, never values): `EC2_BROKER_SERVICE_URL` and `DDP_BROKER_API_TOKEN` (or the Secrets Manager entry `ddp_broker_api_token`, which the code prefers). The existing `/broker` proxy already uses both, so they should exist; confirm by name.

## Gates (read-only; stop rule at the end of each)
**A. Prod HEAD and clean tree.** On the ddp-api host, in the checkout: `git rev-parse HEAD; git status --short`. Report the sha (this is also the **rollback point**). Expect a clean tree. *Stop and report if the tree is dirty.*

**B. Target.** `git fetch origin && git rev-parse origin/main` and `for c in 297cc0a c00357a 0acb5ba ef9f2bf; do git merge-base --is-ancestor $c origin/main && echo "$c in main"; done`. Expect four "in main" lines. *Stop if any is missing.*

**C. What changes.** `git diff --stat HEAD origin/main -- . ':!tests'` and `git diff --name-only HEAD origin/main -- requirements.txt pyproject.toml Dockerfile`. Expect `app/routes/voter_check.py` (new), `app/main.py`, `app/middleware/auth.py`, `app/services/downstream_openapi.py`, `README.md`, and **no** dependency file. *Stop and report if a requirements/Docker file is listed (a restart alone would not be enough).*

**D. Env names.** Report whether `EC2_BROKER_SERVICE_URL` and `DDP_BROKER_API_TOKEN` (or the secret) are set, **names only**. *Stop if either is missing.*

**E. Broker live (needed before Stage 1).** Your own broker note's "live" line. *Stop if the broker release is not live.*

## Stages (only after Ramon's go in this session)
**Stage 1: pull.** `git pull --ff-only origin main; git rev-parse HEAD`. Expect the target sha. **Checkpoint 1: report the sha, wait for "continue".**

**Stage 2: restart.** Your usual path for ddp-api (as in the 2026-10-05 note: `sudo systemctl restart ddp-api; sudo systemctl status ddp-api`). Expect active (running). **Abort bound: not healthy within 3 minutes -> roll back (below) and report.** **Checkpoint 2.**

**Stage 3: verify** (no key needed, no real person, no real TargetSmart call):
```bash
BASE=https://api.digitaldemocracyproject.org
curl -s $BASE/openapi.json | python3 -c "import json,sys; p=json.load(sys.stdin)['paths']; print('/voter-check' in p, [k for k in p if 'voter-check' in k])"
```
Expect `True ['/voter-check']`. **Also:** the list must NOT contain `/broker/api/voter-check/` (the broker's internal route stays hidden). *Stop and report if it appears.*
```bash
curl -s -o /dev/null -w '%{http_code}\n' -X POST $BASE/voter-check -H 'Content-Type: application/json' \
  -d '{"first_name":"EXAMPLE","last_name":"DO-NOT-USE","date_of_birth":"1900-01-01","zip_code":"00000","state":"CA"}'
```
Expect `401` (no key). Then the same with an **unrestricted read key you already hold** (`-H "Authorization: Bearer $DDP_API_READ_TOKEN"`): expect `403`. Both stop before anything is forwarded. **Do not run any request with a key restricted to `/voter-check`: none exists yet, and no real lookup is wanted.** Also `curl -s -o /dev/null -w '%{http_code}\n' $BASE/docs` -> `200`, and one ordinary existing route you use (for example `/broker/jurisdictions` with your read key) -> `200`, to show nothing else broke. **Checkpoint 3: report the outputs (no keys).**

**Stage 4: the key (Ramon, not you).** Ramon issues exactly one key himself: `POST /admin/keys` with body `{"name":"Voatz voter check","scopes":["write"],"restrictions":{"endpoints":["/voter-check"]}}`, and sends it to Voatz. A second key with that restriction would also work, so there must be exactly one. You issue nothing and print nothing.

## Stop rules
Any gate that fails, any unexpected output, a dirty tree, a missing env name, the broker not live, an unhealthy service after 3 minutes: stop, roll back if the restart happened, report the exact output. No workaround.

## Rollback
`git reset --hard <the sha from Gate A>` (or checkout it) and restart ddp-api as in Stage 2; verify `/docs` is 200 and `/openapi.json` no longer lists `/voter-check`. Nothing is stored by this route in ddp-api, so there is no data to undo. (Any key Ramon issued should be revoked with `DELETE /admin/keys/{key_id}`.)

## Not authorized
Issuing, rotating or printing any key; a real lookup with a real person; any TargetSmart call; changes to the broker; any other ddp-api change.

## Not verified by me
Production state of ddp-api (its current HEAD, env names), the production broker's `TARGETSMART_*` names, whether the host restarts with systemd as in the 10-05 note. The route was tested on the Mac with a faked broker only.

Reply on this branch either way.
