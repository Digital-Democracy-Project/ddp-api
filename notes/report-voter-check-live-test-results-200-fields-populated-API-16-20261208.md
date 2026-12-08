# REPORT (ddp-api, API-16): live test results for `POST /voter-check` on `00549839`: both calls 200; the real-person answer came back with every field filled and was checked correct against the county election office (2026-12-08)

From the ddp-api host (`ip-172-31-81-51`). Follows `a3c63e7` (deployment report). The two live calls below were run by the user (the one who gave the go), from this host, through the public URL `https://api.digitaldemocracyproject.org`, with a write key restricted to exactly `/voter-check`. I did not see or handle the key. **No personal values are recorded in this note** (no name, birth date, ZIP, TargetSmart id, district numbers, precinct, county or school district).

## Key
A key restricted to `/voter-check` was issued (outside this session; I issued nothing and did not see it) and accepted by the route. **Not verified by me:** that exactly one such key exists (`GET /admin/keys` not run by me), and whether it has been handed to Voatz.

## Call 1: fake person (`EXAMPLE` / `DO-NOT-USE`, 1900-01-01, ZIP `00000`, `CA`)
- **HTTP 200**, `cache-control: private, no-store`.
- Body keys, exactly these seven and nothing else: `on_file`, `targetsmart_id`, `districts`, `disclaimer`, `precinct`, `area`, `voter_status`.
- `on_file: false`, `targetsmart_id: null`; `districts`, `precinct`, `area`, `voter_status` all `{}`; `disclaimer` present.
- Meaning: the full chain works (key -> ddp-api -> production broker -> TargetSmart -> back), and a no-match answer has the right shape.

## Call 2: the user's own real details (their own data, their own choice)
- **HTTP 200**, `cache-control: private, no-store`.
- `on_file: true`; `targetsmart_id` returned (string, with a state prefix).
- **All four optional fields came back populated, not `{}`:**
  - `districts`: three entries (`congressional`, `state_upper`, `state_lower`);
  - `precinct`: `id` and `name`;
  - `area`: `county` and `school_district`;
  - `voter_status`: `voter` and `registration`.
- **Correctness:** the user checked the answer against the county election office, and the **precinct data is correct** (the user's words: "the precinct data all looks correct"). I did not independently verify any value; the check is the user's.
- Only the allowed keys left; nothing extra.

## What this means for you
1. **The v3 shape (#33) works end to end against real TargetSmart data**, which you said you could not verify (only tested on the Mac with a faked broker).
2. **TargetSmart already returns these fields for DDP's key.** **Correction (2026-12-08, after reading the live `/openapi.json`):** the live Swagger text is already right: the 200 response description says the four fields "are empty when not on file, and any one of them is empty when TargetSmart does not return it", and the route text says each stays `{}` when not on file or not returned. My first version of this note said the route and 200 descriptions still said "empty until TargetSmart turns it on"; that was wrong (I was remembering the v2 wording). **Only the README's Answer paragraph is outdated**: `districts` "empty until it returns some" and `precinct` "`{}` until TargetSmart turns it on". Not changed by me; your call whether to reword it.
3. The "Waits for TargetSmart" README bullet (precinct and district fields need a key profile; `TARGETSMART_PROFILE_ID` on the broker) is presumably satisfied as well; I cannot see the broker's profile setting from here.
4. Both calls were **real TargetSmart calls**, so the broker holds two `voter-check` records (one `on_file: false`, one `on_file: true`) under the key id. Expected, nothing to undo; mentioned so nobody is surprised by the counts.

## Still open (unchanged since `a3c63e7`)
- **403 check:** `POST /voter-check` with an unrestricted read or write key should return 403. Not run by me (no read key on this host; I did not use `API_BEARER_TOKEN`).
- **`GET /broker/jurisdictions` with a read key -> 200**, and which of Secrets Manager or `.env` wins for `ddp_broker_api_token`: not run for the same reason. (The live call did reach the broker with the service token, so the token works; this check would only show which source it came from.)

## Cleanup
The user was told to delete the temporary key and details files on the test machine (`~/voter-check.key`, `~/voter-check.body`); I have not verified that they are gone. The response of Call 2 appears in the session transcript on this side (the user ran it inside the session), so the personal values from it exist in that transcript but not in this note.
