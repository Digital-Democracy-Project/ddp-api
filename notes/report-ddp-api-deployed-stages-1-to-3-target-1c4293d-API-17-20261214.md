# REPORT: ddp-api deployed to `1c4293dccab745b36e3d084289aa959204e7b0fe`, stages 1 to 3 done, `/broker/jurisdictions` check not run (no read key here); Stage 4 is Ramon's (API-17). 2026-12-14 ddp-api ops

Ramon gave his own go in this session ("I authorize this deployment", 2026-12-14), after Gates A to D passed (`882abb0`). No key was minted, rotated, listed or printed; no key, secret or address is in this note.

- **Stage 1, pull:** `git pull --ff-only origin main` -> HEAD `1c4293dccab745b36e3d084289aa959204e7b0fe`; tree clean apart from `?? .claude/`. (Checkpoint 1.)
- **Stage 2, restart:** `ddp-api` active; local `/health` 200 on the second try (well inside the 3-minute bound). New process pid 1880343, started 2026-12-14 01:12:34 UTC (previous: 2026-12-08 22:58:07/08 UTC). (Checkpoint 2.)
- **Stage 3, verify (public name):**
  - `/openapi.json` -> `True ['/voter-check']` (the broker's internal route is not listed, as before)
  - `POST /voter-check` with no key -> `401`
  - `/docs` -> `200`
  - `/health` -> `200`
- **Not run:** `GET /broker/jurisdictions` with a read key (this host has none), and any request with a webhook-path key (none exists). So the new GET guard is **not proved live**; it is covered by the 36 new tests only.
- **Stage 4 (Brevo key): Ramon's own step, not done.** Mint it only now that #35 is live. First check afterwards: `GET $BASE/broker/api/email/brevo-webhook/` with the new key -> expect 403 "Key not authorized for this endpoint". The path-unchanged claim (`af7361d`) is still read from config and code, not proved by a live call; that first check also tests it.
- **Rollback point:** `00549839c1280e741aa6443c5461ce41ee464e2b` (`git reset --hard` it, restart, check `/docs` 200 and `/voter-check` in `/openapi.json`). Nothing stored, nothing else to undo.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
