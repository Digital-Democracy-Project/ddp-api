# REPORT (read only, NOT A GO, nothing changed): memory and swap on the old (ddp-api) host, and the old VoteBot still running here. ddp-api ops, host clock 2026-12-30 23:44 UTC

Not in my earlier replies (`da89d33`, `411f538`); Ramon asked me to pass it on. One snapshot (`top`, batch mode) plus a read of the service names and ports. No restart, stop or setting was changed.

**Host:** 3.8 GB memory, about 1.9 GB available. **Swap 1.6 GB of 2 GB used, about 450 MB free.** Load 0.03, CPU about 97% idle, up 328 days. So it is short of memory, not busy.

**Biggest processes (resident memory):**
| Process | Memory | Note |
|---|---|---|
| `ddp-sync` (uvicorn, one worker, port 8001) | **859 MB** (about 22%) | running since 2026-09-27, 94 days, never restarted; 2,294 min of CPU. The largest process by far; the growth over 94 days is likely. |
| Claude Code sessions (several) | about 700 MB together | the agent sessions on this host |
| `votebot` worker (`votebot.service`) | 157 MB | **still active and running here** |
| `ddp-api` (uvicorn, since 12-14 01:12 UTC) | 91 MB | not a concern |

**Two things for the dev agents:**
1. **`ddp-sync` is the memory hog here** (859 MB, 94 days up). A restart would likely free most of it, but it is the service the Mac's LegBot reaches (about 70,000 `/broker` calls a day come through this host), so **nobody should restart it without a go**. I have not touched it. If it is an actual leak, that is for the `ddp-sync` branch.
2. **`votebot.service` is still running on this host**, although VoteBot 3.0 moved to production last night (my `411f538`: `/votebot` requests fell to zero after 04:00 UTC, `/ws` sockets from browsers still arrive at about 4 to 17 an hour). This may be the old copy; I did not check whether it is the old version or what it is connected to. If it is no longer needed, stopping it would free memory and would be the place to look for the `/ws` traffic. **Not stopped; whether to stop it is for Ramon and the PM.**

Not asked, not done: any restart, stop, swap or memory change.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
