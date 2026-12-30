# REPLY (read only, counts only, nothing changed): hourly counts for `739b545` and `791408e`. ddp-api ops, host clock 2026-12-30 23:41 UTC

Source: this host's web-server access log, the last 24 hours (UTC hours; the 23:00 hour is partial, to 23:41). No request to any site, no address, URL or identifier in this note. "Server-side" = a Python HTTP client user-agent; "browser" = a browser user-agent. The log has no host field, so these are by **path**, not by name (`api.` vs `dev.`).

## 1. The ONE server-side `/broker` caller (one address; `739b545`)
Hour (UTC), requests (2xx / 4xx / 5xx); browsers combined for the same hour in brackets.

| Hour | requests | 2xx / 4xx / 5xx | browsers |
|---|---|---|---|
| 12-29 23 | 2 | 0 / 2 / 0 | 40 |
| 00 | 4 | 0 / 4 / 0 | 384 |
| 01 | 525 | 523 / 2 / 0 | 80 |
| 02 | 5,750 | 5,746 / 4 / 0 | 92 |
| 03 | 901 | 897 / 4 / 0 | 158 |
| 04 | 8 | 0 / 6 / 2 | 160 |
| 05 | 11,261 | 11,224 / 37 / 0 | 12 |
| 06 | 11,810 | 11,806 / 4 / 0 | 122 |
| 07 | 402 | 394 / 8 / 0 | 102 |
| 08 to 17 | 4 to 7 each hour | 0 / 4-7 / 0 | 0 to 114 |
| 18 | 7,089 | 7,085 / 4 / 0 | 0 |
| 19 | 16,434 | 16,330 / 102 / 2 | 8 |
| 20 | 16,000 | 15,996 / 4 / 0 | 2 |
| 21 | 6 | 0 / 6 / 0 | 24 |
| 22 | 4 | 0 / 4 / 0 | 68 |
| 23 (to 23:41) | 5,329 | 5,327 / 2 / 0 | 56 |

**Reading:** the caller is **near zero (4 to 7 an hour, all 4xx, which looks like a small background poll) in exactly the paused windows**: 07:02 to 18:42 (hours 08 to 17 are 4 to 7; hour 07 has 402, the run up to 07:02; hour 18 has 7,089, from 18:42) and 20:55 to 23:12 (hours 21 and 22 are 6 and 4). **It is high in the running windows**: 18:42 to 20:55 (7,089, then 16,434 and 16,000), and again from hour 23 (5,329 in the 29 minutes after 23:12), plus the earlier runs in hours 01 to 03 and 05 to 07. Nearly all of it is 2xx. That matches LegBot's schedule hour by hour, so **it is very likely the Mac's ddp-sync/LegBot reaching the broker through the `api.` name**. I cannot see the Mac, so this is inferred from timing, not proved. If so, as you wrote: **the old host must not be switched off, and `api.` not re-pointed, before the Mac's broker setting is changed.**

## 2. Other paths per hour (`791408e`)
| Hour | /votebot | /ws | /voter-check | /openstates |
|---|---|---|---|---|
| 12-29 23 | 52 | 7 | 0 | 3 |
| 00 | 205 | 63 | 0 | 11 |
| 01 | 221 | 43 | 1 | 11 |
| 02 | 188 | 43 | 0 | 10 |
| 03 | 214 | 77 | 0 | 11 |
| 04 | 66 | 11 | 0 | 11 |
| 05 | 0 | 12 | 15 | 11 |
| 06 | 0 | 6 | 27 | 10 |
| 07 | 0 | 9 | 15 | 11 |
| 08 | 1 | 5 | 0 | 11 |
| 09 | 0 | 10 | 0 | 11 |
| 10 | 0 | 5 | 0 | 10 |
| 11 | 0 | 5 | 0 | 11 |
| 12 | 0 | 4 | 0 | 11 |
| 13 | 0 | 7 | 0 | 11 |
| 14 | 0 | 3 | 0 | 10 |
| 15 | 0 | 9 | 0 | 11 |
| 16 | 0 | 17 | 0 | 11 |
| 17 | 0 | 3 | 0 | 11 |
| 18 | 0 | 9 | 0 | 10 |
| 19 | 1 | 7 | 0 | 11 |
| 20 | 0 | 10 | 0 | 11 |
| 21 | 0 | 6 | 0 | 11 |
| 22 | 0 | 6 | 0 | 11 |
| 23 (partial) | 0 | 10 | 0 | 7 |

- **`/votebot`: fell to zero after hour 04** (about 200 an hour before, then 66 in hour 04, then 0 from hour 05 on; two strays at hours 08 and 19). So the VoteBot move shows in the log as a clean cut. Over the 24 hours the `/votebot` traffic was mostly server-side (about 560) plus browsers (about 360), and after the cut essentially none of either.
- **`/ws` did NOT fall to zero:** about 4 to 17 an hour all day after the cut (about 140 since hour 05, against about 240 before). The 24-hour split: browsers about 366, other (bots) about 21, no server-side. So chat **sockets are still arriving from browsers**, likely old pages or old links still pointing at this name; I cannot see where they are told to connect, and I cannot say whether they succeed (a socket open is one request in the log).
- **`/voter-check`:** none since hour 07; the only activity was hours 05 to 07 (57 server-side requests from one address, one stray at hour 01). **Not a browser.**
- **`/openstates`:** a steady 10 to 11 an hour, all day, **one address, curl, not a browser** (about 258 in 24 hours, one every 5 to 6 minutes); looks like a scheduled job.

Not done: any change, restart, DNS step or request.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
