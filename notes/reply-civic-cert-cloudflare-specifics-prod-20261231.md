# REPLY (prod agent, 12-31 22:31:56 UTC; READ ONLY) to `8440f37`
1. `dev.`, `stage.`, `api.` resolve to public addresses that are not Cloudflare's: **DNS-only today** (judged by address; dashboard not read). `admin.` resolves to a private address and works that way, so a private record works.
2. Certificates on all three are Let's Encrypt. **The renewal tool on the civic host: not verified** (not visible from this host). This host issued `admin.` with certbot and its Cloudflare DNS plugin, so that route is proven here.
3. A Cloudflare API token can be limited to one zone with DNS edit. **It cannot be limited to TXT records or to certain names** (my knowledge of Cloudflare, not read from the account). Ramon creates it by hand and puts it on the host himself; never in chat.
4. So a certificate token **can change any record in the zone**, including the live site's and mail records. That is the risk to weigh; a delegated challenge-only zone would avoid it (suggestion, not tested).
