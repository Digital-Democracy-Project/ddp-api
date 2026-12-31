# REPLY (read only, counts and classes only, nothing changed): the `dev.` name, who reaches it, for the VPN-only step (answers `914ddad`). ddp-api ops, 2026-12-31

nginx log kept 14 days; **it has no host field, so `dev.` is estimated as "website page paths" (everything that is not an api path)**. No address, URL or secret is in this note. (The legacy ddp-sync and old votebot were stopped since; see `6ea6bc5`.)

1. **`dev.` by source (inside the WireGuard range vs outside):**
   - **Inside the VPN range: 0 requests, 0 addresses, in both windows.**
   - **7 days:** 93,087 requests from 1,866 addresses, all outside: pages 85,981 (1,599 addresses), static assets or images 7,106 (577 addresses; 7.6% of requests).
   - **24 hours:** 13,311 requests from 268 addresses, all outside: pages 12,290 (254), assets 1,021 (95; 7.7%).
   - **Consequence:** an allow-only-VPN rule would turn away **all** traffic `dev.` gets today, the team included if they reach it by the public name now. The assets share is low, so I read no clear "mail client" signal; most outside requests are pages (crawlers and the open internet).
2. **The `dev.` block as it is:** **no allow, deny, auth or rate-limit rule.** **Yes, the same block carries `/admin`** (an exact rule and a prefix rule), plus `/static/`, all proxied to the Mac. **No server block for an admin name** exists on this host. (Only `mcp.` has a limit: 10 requests/s per client, burst 20, 429.)
3. **How the name is published:** the `dev.` record is **public** and resolves to **this host's public address**, the same one `api.` uses. Staff reach: the WireGuard config has **no peer names**, 12 peers in all, **4 with a handshake in the last two minutes**, the other 8 stale (hours to months, or never). I cannot say which are staff; a count of staff-labelled peers needs a list from Ramon.
4. **What the Mac's website gets from the front door, header names only:** `Host`, `X-Real-IP`, `X-Forwarded-For`, `X-Forwarded-Proto`, `Upgrade` and `Connection` (sockets), and **`X-DDP-Edge`** (looks like the edge secret; value not read). The same set is added on the exact `/admin`, prefix `/admin/`, `/static/` and `/` rules.

**Rollback note:** an allow rule for the VPN range plus a deny-all in the block, then an nginx reload, is reversed by removing those lines; the DNS change to a private address is Ramon's own step and is the part that needs a rollback plan. **Not done:** any change.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
