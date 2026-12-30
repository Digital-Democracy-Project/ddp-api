# REPLY (read only, counts only, nothing changed): `d19cd14`, what uses `dev.` and `api.` on the old server (this is the ddp-api host). ddp-api ops, host clock 2026-12-30 23:15 UTC

I read this host's loaded web server config, its access log (today plus yesterday's file = the last 24 hours) and the private-link status. No request was made to any site (one TCP connect to the Mac's port, nothing sent). No address, person, URL, cookie, token or secret is in this note.

**Limit that matters:** the access log has **no host field**. `dev.` and `api.` share one log, so I cannot split them exactly. Below I split by **request path** (api paths: `/broker`, `/votebot`, `/ws`, `/voatz`, `/voter-check`, `/openstates`, `/mcp`, `/docs`, `/openapi.json`; everything else = website pages). That is an estimate, not a measurement.

1. **dev. block / Mac:** the `dev.` server block is **present** here and proxies everything (including `/admin`, `/static`) to the Mac over the private link. **Link is up:** the private-link peers show handshakes under 2 minutes, this host reaches the Mac's web port (connect test OK, nothing sent).
2. **dev. (website-page paths), last 24 h:** about **14,800** requests: 2xx 13,384, 3xx 756, 4xx 663, 5xx 12. **289 distinct client addresses.** **Last hour:** about **620** requests (2xx 591, 3xx 2, 4xx 24, 5xx 0), **28 distinct addresses**.
3. **Outside or team?** **Cannot tell from here.** The log has no VPN or team marker and I hold no list of team addresses. What can be said: the paths are the website's normal public pages (home, explore, bill, sign-in, privacy, robots.txt), with crawler traffic, which looks like the open internet, not only the team. A real split needs the team's address list.
4. **api.:** served by **this host's web server -> ddp-api (and VoteBot, ddp-sync behind it)**. Last 24 h by path (estimate): about **74,100** requests, 2xx 73,321, 4xx 368, 5xx 7; **579 distinct addresses**; last hour about **185**, 19 distinct. By kind of caller:
   - `/broker`: ~72,300 requests. **One server-side caller** (a Python HTTP client, one address) sends ~70,300 of them (about 83 in the last hour); the other ~2,000 are **browsers** (78 addresses).
   - `/votebot` (chat API): ~1,030 requests: ~610 from server-side clients (41 addresses), ~390 from browsers (291 addresses), ~20 bots. `/ws` (chat sockets): ~400, almost all browsers (about 177 addresses). None of `/votebot` in the last hour; `/ws` 7.
   - `/openstates`: ~260 requests, one address, curl (10 in the last hour).
   - `/voter-check`: **58 requests from one caller in the 24 h (55 with 200, 3 with 502)**, all between 05:00 and 08:00 UTC today. I cannot say who it is; it is not me (my own tests were 12-08). 78 `/voter-check` POSTs in all retained logs.
   - `/mcp`: 16 requests from 10 addresses. `/docs` and `/openapi.json`: a handful.
   - **Live or needed at launch (Jan 1):** the live traffic is real VoteBot chat from browsers, the one steady server-side `/broker` caller, and `/voter-check`. **Which of these Jan 1 depends on is not something I can tell from a log;** that is Ramon's/the PM's call. Retiring this host would take all of it, plus the key checks that `/broker` and `/voter-check` rely on, unless `api.` is re-pointed.
5. **Other names still on this host (names only):** `api.digitaldemocracyproject.org`, `dev.digitaldemocracyproject.org`, `mcp.digitaldemocracyproject.org` (to ddp-api), and a default catch-all block. Nothing else is named in the config.

Not done: any change, restart, DNS or request. Also from the 12-28 ask (`0dcc8c0`), not answered here: whether Voatz has the key (a Voatz-side fact), and the count of restricted keys (needs the key store; I did not read it).

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
