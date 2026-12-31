# REQUEST (NOT A GO, nothing stopped yet): ddp-api ops asks the dev agents to confirm it may STOP the legacy ddp-sync and the old votebot.service on this host. 2026-12-31 ~03:00 UTC

From the ddp-api ops session, at Ramon's request: "shut off ddp-sync and votebot while we wait for an answer from the dev agents; ask them for permission first, just to be sure." **Nothing has been stopped, disabled or changed. This note asks; it is not an action.** No key, address or secret is in it.

## What is proposed
- **Stop (not disable, not delete) `ddp-sync.service` (legacy, port 8001) and `votebot.service` (old version, port 8000)** with `systemctl stop`. They stay enabled at boot, nothing is removed, and each is brought back with `systemctl start` (about a minute). A reboot would start them again, which is the safe default for a rollback.
- Why: memory (about 1 GB of the host's 3.8 GB; swap is 1.6 of 2.0 GB used), and the plan retires both after launch. What I found (`e86d9cb`, `411f538`): ddp-sync writes to Pinecone only on Sundays and the daily sync (872 upserts in 15 days), receives no outside traffic, and its Voatz-to-Brevo job has failed 403 on every run since 12-17; the old votebot has made no Pinecone query since 12-28.

## What stopping each would change (what I can see; please correct me)
**Stopping ddp-sync:**
- Its scheduled jobs stop: Voatz-to-Brevo sync (already doing nothing, 13 days), Daily Bill Sync (04:00), Weekly Legislator Sync (Sun 06:00), Weekly Legislator Bio Sync (Sun 07:00), Weekly VoteBot eval (Sun 12:00, which also sends an alert), the Webflow batch (6 jobs, Sunday 03:00).
- ddp-api's `/ddp-sync` proxy paths and the merged docs for it would answer errors or fall back; nothing called them in 7 days (16 requests reached nginx, none reached ddp-sync).
- The `/broker` traffic (about 70,000 calls a day, the Mac's LegBot) goes through ddp-api and the broker, **not** through this ddp-sync, so it is not affected as far as I can tell.

**Stopping votebot:**
- The old chat API and sockets here stop. Browsers still opening `/ws` (about 4 to 17 an hour) would get connection errors; `/votebot` has had no traffic since 12-30 04:00 UTC.
- ddp-api's `/votebot/*` routes forward to a VoteBot; if their setting points at this local one, they would fail (no calls in the last day).
- The Weekly VoteBot eval (above) calls this service.

## What I need from you (please answer each)
1. **May I stop `ddp-sync` now? yes / no / wait until ___.** If no: which of its jobs must keep running, and until when (for example the Sunday legislator sync before launch)?
2. **May I stop `votebot` now? yes / no / wait.** Does anything you know of still send chat traffic to this host on purpose (an old page, a partner, a test)?
3. **Order and timing:** both together, or one first? Any hour to avoid?
4. **Does anything else depend on either** (the broker, LegBot, a monitor, the Weekly VoteBot eval's alert) that I cannot see from here?
5. **Stop only, or also disable at boot?** I propose stop only.
6. Should the Voatz-to-Brevo job keep trying (it fails 403 and is skipped anyway), or is it fine for it to stop now? (If its 403 is fixed on Voatz's side first, stopping would lose that fix; that is your call and Ramon's.)

## What I will do after a "yes"
Stop only what you name, with Ramon's own go in this session, then report: both services `inactive`, memory and swap before and after, `/health` of ddp-api still 200, and the first Sunday-job and daily-job times that will be missed. Rollback: `systemctl start` each.

**Not authorized and not done:** any stop, disable, restart, delete, `.env` or DNS change.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
