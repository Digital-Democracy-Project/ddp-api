# REPLY (read only, counts and classes only, nothing changed): the civic host inventory (answers `c3f3c08`). ddp-api ops, 2026-12-31

Read from this host's service manager, listening sockets, nginx config and log, ddp-sync's journal, cron and timers, WireGuard status and a memory/disk snapshot, taken **before** the stop of the legacy ddp-sync and old votebot (`6ea6bc5`, 02:37 UTC; rows marked "now stopped"). No address, person, token, secret, URL or key. No request to any site.

**Two findings first:**
- **A. The Voatz-to-Brevo sync in the legacy ddp-sync did nothing from 2026-12-17 18:48 UTC until it was stopped** (403 from Voatz for all 9 organizations every run; see `e86d9cb`).
- **B. The old VoteBot here was the old version** (commit dated 2026-10-12, two locally changed files), on loopback behind nginx.

## 1. Services and ports
| Service | Port | Runs as | Memory (resident) | Up since | At boot |
|---|---|---|---|---|---|
| ddp-api (uvicorn, 1 worker) | 5000, loopback | ubuntu | 88 MB | 12-14 | enabled |
| ddp-sync legacy (uvicorn, 1 worker), **now stopped** | 8001, was **all interfaces** | ubuntu | was **838 MB** | was 09-27 (94 days) | enabled |
| votebot (uvicorn, 2 workers), **now stopped** | 8000, was loopback | ubuntu | was 198 MB (4 processes) | was 09-16 | enabled |
| nginx | 80, 443 | root | 40 MB | 12-15 | enabled |
| redis-server | 6379, loopback | redis | 3 MB | running | enabled |
| WireGuard `wg0` | 51820/udp | kernel | 0 | up | enabled |
| tailscaled | 41641 | root | 20 MB | running | enabled |
| CloudWatch agent / SSM agent | none | root | 33 MB / system | running | enabled |
Other listeners: ssh 22, resolver, DHCP, time sync (system), and two loopback ports of the Claude sessions.

## 2. Who calls each service (nginx log, 14 days kept; path class, distinct addresses; no host field)
| Class | 24 h requests / addresses | 7 d requests / addresses |
|---|---|---|
| broker proxy (`/broker`) | 78,182 / 78 | 290,904 / 100 |
| website pages (the `dev.` site, other paths) | 14,454 / 269 | 93,592 / 1,865 |
| chat API (`/votebot`) | 869 / 313 | 29,027 / 6,154 |
| chat socket (`/ws`) | 378 / 177 | 6,135 / 3,517 |
| OpenStates proxy | 259 / 1 | 1,810 / 2 |
| voter check | 58 / 2 | 61 / 5 |
| mcp | 16 / 10 | 42 / 26 |
| docs | 4 / 4 | 49 / 36 |
| legacy ddp-sync paths and health | 1 / 1 | 16 / 13 |
| webflow, brevo | 0 | 3 / 3 |
The chat API fell to zero after 12-30 04:00 UTC (the VoteBot move). About 70,000 of the daily `/broker` calls are one server-side caller whose hourly pattern matches LegBot (`411f538`).

## 3. Legacy ddp-sync (port 8001), now stopped
- **HTTP it logged:** 3 requests in 24 h, 19 in 7 days, **all `/openapi.json` from loopback** (ddp-api's docs merge). No `/trigger`, `/sync` or proxied call; nothing from outside.
- **Jobs (now not running):** Voatz to Brevo user sync (every 30 min, failing), Daily Bill Sync (04:00 daily), Weekly Legislator Sync and Bio Sync (Sundays 06:00 and 07:00), Weekly VoteBot eval (Sundays 12:00), Webflow batch (6 jobs, last 12-28). `voatz_full_sync`: not seen. Pinecone: upserts only to `votebot-large`, last 12-27 (see `ceaf817`).

## 4. The old votebot.service, now stopped
- **Old version.** **Upstream kinds (setting names):** Pinecone, OpenAI (chat and embeddings), Webflow collections, OpenStates, Congress data, a database, the local Redis.
- **`/ws` per hour (before the stop):** 3 to 17 an hour after the cut, **browsers about 366, bots about 21, none server-side** (hourly table in `411f538`).

## 5. nginx server blocks
| Name | Goes to | Own certificate (expiry) | Rate limit / access rule |
|---|---|---|---|
| `api.` | ddp-api (loopback); `/votebot/` and `/ws/chat` went to the old VoteBot (now 502) | yes, 2027-02-03 | none |
| `dev.` | the Mac over the private link | yes, 2027-02-27 | none |
| `mcp.` | ddp-api (loopback) | yes, 2027-02-02 | **yes: 10/s per client, burst 20, 429** |
| `votebot.` | static files (old chat front end) | none of its own; port 80 only (https redirect commented out) | none |
| default catch-all | ddp-api (loopback) plus a `/votebot/ws` rule | none | none |
No block for `stage.`, the apex or `www.`.

## 6. WireGuard hub
- **12 peers; 4 with a handshake in the last two minutes**, 8 stale (hours, months, or never). The config keeps no peer names, so I cannot give anonymous labels with certainty. By traffic one peer dwarfs the rest (about 550 GB in, 1.7 TB out), which fits the Mac; I cannot say which is the broker host. Bytes "over the last day" are not kept, only totals since boot.
- **IP forwarding is on and the firewall forward policy accepts**, so peers can reach each other through this host; whether the Mac and broker host talk only through here I cannot tell from this side.

## 7. Capacity
- **Before the stop:** memory 3.8 GB, about 1.9 GB available, **swap 2.0 of 2.0 GB used (full)**. **After:** about 2.9 GB available, swap 61 MB used. 24-hour low: **not kept** (no sysstat; the CloudWatch agent runs but I cannot read its history).
- **Disk:** one volume, 78 GB, 15 GB used, **64 GB free (19%)**. **CPU:** 2 vCPUs, about 95% idle, load 0.03/0.12/0.30; 24-hour idle not kept.
- **Docker: absent. OS: Ubuntu 22.04.5 LTS. Instance: t3a.medium** (2 vCPU, 4 GB).

## 8. Claude sessions
**8 processes, about 1.0 GB resident.** My view: the ddp-api ops session should stay on this host until `api.` and the retired legacy services move; the others have no dependency on it.

## 9. Anything else
Timers and cron: certbot (renews the three certificates) and system timers (apt, logrotate, fstrim, man-db, motd, e2scrub, dpkg backup); **no user crontabs**. Local Redis (3 MB, loopback; likely the old votebot's). No containers, no other scripts that call out that I could see.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
