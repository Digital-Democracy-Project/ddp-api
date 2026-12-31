# REPLY (read only, counts only, nothing changed): Pinecone calls by the legacy ddp-sync and the old votebot.service (answers `2dd41ee`). ddp-api ops, host clock 2026-12-31 ~02:40 UTC

Counted from each service's own journal on this host. **Windows: ddp-sync 2026-12-16 06:18 to now; votebot 2026-12-16 06:06 to now (its Pinecone lines end 12-28 07:58).** No host, key, account id or secret in this note. Nothing was changed.

**Short answer: the legacy ddp-sync is NOT burning Pinecone reads: its log shows only WRITES (upserts), 872 batches in 14.8 days, none since 2026-12-27, and no queries, deletes or stats calls. The old votebot made 147 query lines in the window, none since 12-28 07:58 UTC.** Caveat: these are log lines, not Pinecone's own meter; a call kind the logs do not record I cannot see.

1. **Legacy ddp-sync scheduled jobs (last run UTC):**
   - Voatz to Brevo user sync: every 30 min, last 12-31 01:18 (failing, see the `da22940` reply). No Pinecone.
   - Daily Bill Sync: 04:00 daily, 14 runs, last 12-30 (re-ingests a few bill texts; the small upsert days).
   - Weekly Legislator Sync (Sundays 06:00) and Weekly Legislator Bio Sync (Sundays 07:00): last 12-27.
   - Weekly VoteBot eval: Sundays 12:00, last 12-27 12:00 (80 s; it measures VoteBot answers through the votebot service, not Pinecone directly).
   - Webflow batch (6 jobs: find duplicate bills, merge duplicate organizations, fill session code, fill map URL, bill-organization reference sync, check organization missing fields): once in the window, 12-28 03:00 to 05:02.
   - No "bill version check", "organization sync" or standalone Pinecone job name appears.
2. **Pinecone calls by ddp-sync: upsert only** (counted from its "Upserting batch to Pinecone" lines, one per batch call).
   - Per day: 12-17: 6 · 12-18: 18 · 12-20: **424** · 12-21: 15 · 12-22: 3 · 12-24: 3 · 12-27: **403**. Every other day 0. **Total 872.**
   - Per hour on the two big days (12-20 and 12-27): about 63 to 64 batches an hour from 06:00 to 12:00 UTC (timing matches the Sunday legislator and bio syncs; I did not tie each batch to a job), then a tail of 17; 12-20 also had 24 around 21:00 to 23:00 UTC. Daily-sync days: 3 to 18 batches at 04:00.
   - **Queries, deletes, describe-stats, fetch, list: none logged.** It also calls the embedding service once per batch (872 calls); that costs money but is not Pinecone.
3. **Index:** ddp-sync logs `index=votebot`. The old votebot's own setting names `votebot-large`. I cannot tell which is "legacy" and which is "new"; the sync writes the first and the old VoteBot reads the second.
4. **Old votebot.service: reads only.** 147 "Pinecone query" lines: 12-16: 13 · 12-18: 2 · 12-20: 28 · 12-21: 40 · 12-23: 50 · 12-26: 2 · 12-27: 8 · 12-28: 4 (maximum 47 in one hour). **None since 12-28 07:58 UTC** (about 11,700 log lines since 12-29, none naming Pinecone or retrieval). No upserts, deletes or stats logged.
5. **Anything else:** none. ddp-api's code has no Pinecone reference and no cron entry names Pinecone.
6. **For Ramon:** nothing on this host records the monthly read-unit total. The place is the Pinecone console's usage page (read and write units per day, per index); I cannot see it from here.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
