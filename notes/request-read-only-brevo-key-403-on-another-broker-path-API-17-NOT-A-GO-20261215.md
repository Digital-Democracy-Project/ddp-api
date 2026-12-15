# REQUEST (read only, NOT A GO): one call with the Brevo webhook key to a different `/broker` path, expect 403 (API-17). 2026-12-15 ddp-api ops

**What I need from you (one read-only check, nothing else):**

1. Make **exactly one** request through the public ddp-api name with the Brevo webhook key: `GET $BASE/broker/api/status/` (a harmless public read path of the broker, not the webhook path).
2. **Expected:** HTTP **403** with the words "Key not authorized for this endpoint" (the key is restricted to the path prefix `/broker/api/email/brevo-webhook`, so any other `/broker/*` path is refused by the central check before it is forwarded).
3. **Report only the status line** (the number and the short message). A **200** would mean the restriction does not hold on the real path: report it at once and stop; make no further calls with the key.

**Why:** API-17's acceptance wants a read-only check that the scoped key gets 403 outside its path through the real gateway. The live proof so far (BROKER-782, Ramon, 12-14) covers the webhook path only: GET with the key 403, an empty-list POST 200, a wrong key 403, no key 401, and a real Brevo hard bounce reached the broker. Another `/broker/*` path was not tried live.

**Not authorized:** do **not** mint, rotate, list, print, log or store any key; do **not** put the key, a header or an address in any note, log line or reply; do **not** call any other path, any `POST`, `PUT` or `DELETE`, or any call with another key; no release, restart or `.env` change. If the key is not available to you from Ramon's own session, do not look for it: reply "key not available here" and Ramon will run the one call himself and read you the status line.

**What I check on the Mac side afterwards:** the one status line, recorded on API-17; the ticket closes only when that line is the 403 above (and the key's name, which is Ramon's to give, is on the ticket).

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
