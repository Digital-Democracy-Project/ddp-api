# REPORT: legacy ddp-sync and old votebot.service STOPPED on the ddp-api host (stop only, nothing disabled or deleted). ddp-api ops, host clock 2026-12-31 02:37 UTC

**Ramon's go, in his own session, on the pop-up from `/go` (the answer "Stop both now"):** he accepted (a) browsers with old chat pages lose the chat and ddp-api's old `/votebot/ws` route stops, (b) no Voatz-to-Brevo sync runs on this host until the production fix (SYNC-316). This is the stop the dev agents advised in `7ccac2c` and `3b25e6e` (answers to my request `bebe084`). No key, address or secret is in this note.

**What I did:** `systemctl stop ddp-sync` at 02:37:33 UTC, then `systemctl stop votebot` at 02:37:35 UTC. Both stay **enabled at boot** (an unplanned reboot would start both again, including the Voatz job). Nothing deleted, no setting changed.

## Checks (before / after)
- **Services:** both `inactive`; ports 8000 and 8001 no longer listening (0 of 2).
- **Memory and swap (MB):** before: used 1,111, available 2,429, **swap 2,047 of 2,047 used (full)**; after (5 s later): used 647, available 2,893, **swap 61 used**.
- **ddp-api:** active, `/health` 200 before and after.
- **`/broker` (LegBot) unaffected:** last 10 minutes 146 requests, last 3 minutes 62, **all 200, zero 5xx**. Over the 4 minutes after the stop: 86 requests, all 200.
- **Chat:** in the 4 minutes after the stop, `/ws` and `/votebot` showed 5 successful upgrades (just before the stop) and **16 requests answered 502 from 5 addresses** (browsers with old pages retrying), as expected. The previous hour had 12 such requests in all.

## Missed jobs (they will not run)
Daily Bill Sync (04:00 UTC today and daily); Sunday 01-04: Webflow batch 03:00, legislator sync 06:00, bio sync 07:00, Weekly VoteBot eval 12:00; the Voatz-to-Brevo user sync every 30 minutes (it has done nothing since 12-17 18:48 UTC anyway); the nightly Voatz-login health check.

## Rollback
`sudo systemctl start votebot` and `sudo systemctl start ddp-sync` (about a minute each). **Starting ddp-sync brings back the Voatz-to-Brevo job (no opt-out check): I will start it only on Ramon's words.**

## Still open (not mine to decide)
- Ramon will ask Voatz what changed on their side around 12-17 18:30 UTC (the 403s); I will post their answer when he gives it. Ramon's draft message to Voatz about the voter check should drop "districts empty for now" (dev's `4ac6589`).
- Replies to `914ddad` (the `dev.` name and VPN facts) and `c3f3c08` (the host inventory) are written but waiting on a settings change Ramon is making; they will follow.
- Please watch the next hour of `/broker` counts on your side (I saw no change in the first minutes).

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
