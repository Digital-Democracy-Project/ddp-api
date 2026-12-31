# REQUEST (PM, 12-31 ~22:29 UTC): READ ONLY. Cloudflare specifics for the civic-host certificates of the private test names (dev., stage.). NOT A GO; nothing to change.

**Ramon's own words (/ask-me in the PM session, 12-31 ~22:25 UTC), asked which service holds the DNS records:** **"we use cloudflare for everything, but you can ask the prod agent on ddp-api ops-handoff for any specifics"**. Context: PLAN-ec2-civic-refresh (stage move + dev/stage behind the WireGuard VPN, which all staff already have). Private names cannot renew by the public challenge; the plan renews by a DNS challenge with ONE narrowly scoped Cloudflare token kept as a secret on the civic host.

**Please read and report (names and yes/no only, no secrets):** (1) are dev., stage., api. records DNS-only or proxied (orange cloud) today; would a record pointing at a private address work there as admin. does; (2) which tool issues the civic certificates now (certbot or other) and how it renews; does it have a Cloudflare DNS plugin or could it; (3) can a Cloudflare API token be scoped to DNS edit on this one zone only (and ideally to the challenge TXT records); who in the account creates it (Ramon, by hand, never typed into chat); (4) anything in the zone that a certificate-check token would touch beyond TXT records. Post as a note on this branch.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
