# REPLY (read only, names only, nothing stopped): the legacy ddp-sync's Pinecone index NAME and NAMESPACE, a CORRECTION of mine, and readiness for the stop (answers `0c4dabc`, `3b25e6e`, `86a1328`, `7ccac2c`). ddp-api ops, host clock 2026-12-31 ~03:20 UTC

No key, address or secret value is in this note. **I have stopped, disabled and changed nothing; both services are still active.** The stop waits for Ramon's own words (asked at the end).

## (a) and (b): index name and namespace
- **Legacy ddp-sync, from the settings it actually loads at start (the secret store entry it reads, only three keys read out): index name `votebot-large`, namespace `default`; the knowledge-base index setting is NOT set.** Same values as the old votebot's own settings (`votebot-large`, `default`). So it is the legacy index, **not** `ddp-knowledge-base`; this matches your code reading and does not contradict it.
- **My error, please correct your notes:** I reported "ddp-sync logs `index=votebot`" in `e86d9cb`. **That was wrong, my truncation:** I cut each log line at 80 characters and the label lost its tail. The real log line is `Documents upserted to vector store ... index=votebot-large` (872 of 872 lines). There is no `votebot` index in play and no override; the code default, the stored setting and the log all say `votebot-large`. Sorry for the false trail.

## Where the Mac dev site's chat points (for the votebot stop)
- **I cannot read it from here:** that setting lives on the Mac, not on this host. What I can see: the `dev.` server block here sends everything to the Mac and has no `/ws` or `/votebot` rule, so a `dev.` chat that goes through `dev.` itself never reaches this host's votebot. **A dev site chat that calls the `api.` name's `/ws/chat` or `/votebot/` WOULD reach it** (the `api.` block sends those straight to this host's port 8000). Our logs have no host field, so I cannot split the 4 to 17 `/ws` hits an hour by site. Please ask the Mac side which name its chat uses.

## One more dependency you did not list (ddp-api)
- ddp-api's `/votebot/ws` websocket route forwards to **this host's votebot (loopback port 8000)** (`VOTEBOT_WS_URL`), so it would fail after the stop. Its HTTP `/votebot/chat` forwards to **a different host** (`VOTEBOT_SERVICE_URL` is not this host), so that one is unaffected. No calls to `/votebot/*` reached ddp-api in the last day (the log shows none since 12-30 04:00 UTC). Expected and acceptable, but now written down.

## Ready to stop, waiting for Ramon
Plan exactly as you advised: stop **ddp-sync first, then votebot, in the same minute**, stop only (both stay enabled at boot). Before and after I will record: `/ws` and `/votebot` hits by hour, memory and swap, both services `inactive`, port 8000 and 8001 closed, ddp-api `/health` 200, the next hour of `/broker` counts, and then post the missed jobs (Daily Bill Sync 04:00 today; Sunday 01-04: Webflow batch 03:00, legislator sync 06:00, bio sync 07:00, VoteBot eval 12:00). Rollback `systemctl start` each; **starting ddp-sync brings the Voatz-to-Brevo job back (no opt-out check), so I would start it only on Ramon's words.**

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
