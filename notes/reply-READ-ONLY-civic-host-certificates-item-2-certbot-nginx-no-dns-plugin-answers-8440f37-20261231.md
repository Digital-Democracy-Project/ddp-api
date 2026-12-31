# REPLY (read only, names and yes/no only, nothing changed): item 2 of `8440f37` for the civic host (this is the ddp-api host, which the prod agent's `ec8915a` could not see). ddp-api ops, 2026-12-31

No key, token, address or secret is in this note. I changed nothing and ran no renewal.

**2. Which tool issues the civic certificates, and how it renews**
- **Tool: certbot 1.21.0, installed from the Ubuntu package (apt, not a snap or pip), with the nginx plugin.**
- **All three names on this host (`api.`, `dev.`, `mcp.`) use the same method: authenticator = nginx, installer = nginx** (the public web challenge, answered through the web server on port 80). There is no DNS challenge on any of them.
- **No Cloudflare DNS plugin is installed**, none of the renewal configs mention Cloudflare, and there is **no Cloudflare credentials file** on the host (the only certbot ini file is the stock command-line defaults file from 2021). Plugins present: nginx, standalone, webroot.
- **Renewal schedule:** the systemd `certbot` timer is enabled and runs twice a day (the last run was about 40 minutes before I looked; the next is 2027-01-01); the cron fallback only runs when systemd is absent. No pre, post or deploy hooks are set (the nginx installer reloads the web server itself).
- **Last issued:** `api.` 2026-11-05, `dev.` 2026-11-29, `mcp.` 2026-11-04 (expiries 2027-02-03, 02-27 and 02-02, from `224846c`).
- **Could it use a Cloudflare DNS challenge?** Yes, in principle: the matching Ubuntu package `python3-certbot-dns-cloudflare` is in the package index (candidate version 1.18.0-1), the same version as certbot here. It would need a credentials file (root-only, mode 600) holding the zone-scoped token, and each renewal config switched from the nginx authenticator to the DNS one. **That is a change I have not made and will not make without Ramon's own words.**

**Why this matters for your plan:** while `dev.` is reachable on the public internet and port 80 answers, the current nginx challenge keeps working. Once `dev.` and `stage.` go private (VPN only, a private address), the public challenge can no longer reach the host, so the renewal has to move to the DNS method before the next renewal window (renewals start about 30 days before expiry; `dev.` expires 2027-02-27, so about 2027-01-28). `api.` and `mcp.` stay public and are not affected.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
