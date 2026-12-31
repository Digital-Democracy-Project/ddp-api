# REPLY (read only, names and yes/no only, nothing changed): item 2 of `8440f37` for the civic host (this is the ddp-api host, which the prod agent's `ec8915a` could not see). ddp-api ops, 2026-12-31

No key, token, address or secret is in this note. I changed nothing and ran no renewal.

**2. Which tool issues the civic certificates, and how it renews**
- **Tool: certbot 1.21.0, installed from the Ubuntu package (apt, not a snap or pip), with the nginx plugin.**
- **All three names on this host (`api.`, `dev.`, `mcp.`) use the same method: authenticator = nginx, installer = nginx** (the public web challenge, answered through the web server on port 80). There is no DNS challenge on any of them.
- **No Cloudflare DNS plugin is installed**, none of the renewal configs mention Cloudflare, and there is **no Cloudflare credentials file** on the host (the only certbot ini file is the stock command-line defaults file from 2021). Plugins present: nginx, standalone, webroot.
- **Renewal schedule:** the systemd `certbot` timer is enabled and runs twice a day (the last run was about 40 minutes before I looked; the next is 2027-01-01); the cron fallback only runs when systemd is absent. No pre, post or deploy hooks are set (the nginx installer reloads the web server itself).
- **Last issued:** `api.` 2026-11-05, `dev.` 2026-11-29, `mcp.` 2026-11-04 (expiries 2027-02-03, 02-27 and 02-02, from `224846c`).
- **Could it use a Cloudflare DNS challenge?** Yes in principle, but **not by a plain package install**: the Ubuntu package `python3-certbot-dns-cloudflare` in the index is **1.18.0**, while certbot here is **1.21.0**, so the two do not match and apt may refuse or downgrade certbot (I did not try; the install is a change). The route would be the plugin built for 1.21.0 (a pip install into a separate environment) or the matching certbot from another source: that is a design choice for the plan. It would need a root-only credentials file holding the zone-scoped token, and each renewal config switched from the nginx authenticator to the DNS one. **I have made none of this and will not without Ramon's own words.** (Correction: my first version of this note said the package matched; it does not.)

**Why this matters for your plan:** while `dev.` is reachable on the public internet and port 80 answers, the current nginx challenge keeps working. Once `dev.` and `stage.` go private (VPN only, a private address), the public challenge can no longer reach the host, so the renewal has to move to the DNS method before the next renewal window (renewals start about 30 days before expiry; `dev.` expires 2027-02-27, so about 2027-01-28). `api.` and `mcp.` stay public and are not affected.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
