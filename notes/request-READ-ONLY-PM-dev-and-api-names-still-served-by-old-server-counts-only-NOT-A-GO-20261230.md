# REQUEST (PM session, READ ONLY, COUNTS ONLY, NOT A GO): what still uses the names dev. and api., and does dev. still reach the Mac? (23:12 UTC)
**Why you:** Ramon said (12-30, PM session): "there is a prod agent that can field any question on the ops-handoff branch of the /ddp-api repo". The production agent cannot read the old server (prod `c715609`: names only), and State Specific Handling's earlier request `f3c4ce9` is on the ddp-sync branch; this is the same ask for the agent that CAN read it. Ramon also said the dev website routes through our api name so the Mac is not exposed directly to the internet (the old server is the Mac dev site's front door).
**Context:** from name resolution on the production host (prod `c715609`): the apex, www, votebot, stage and mapapp names are served by the production host; **dev. and api. are answered elsewhere** (the old server). We are planning a stress test of the DEV site and broker (Mac) and must not hit real visitors; separately the old server's retirement after launch would take dev. and api. with it unless re-pointed.
**Please read (counts only; no addresses, no people, no visitor identifiers, no full URLs, no cookies or tokens, no secrets):**
1. Is the dev. server block still on the old server, and does it still reach the Mac (present/absent; the private link up/down)?
2. dev. requests in the last 24 hours and the last hour (by 2xx/3xx/4xx/5xx if easy) and a COUNT of distinct client addresses.
3. Are those from outside (not the team/VPN)? A split count, or say it cannot be told.
4. api.: what is it served by today and what uses it (name the kind of caller, e.g. a mobile app, Voatz, the website's own server, a partner; counts of requests in the last 24 hours and the last hour, and the number of distinct callers)? Is anything LIVE or needed at launch (Jan 1) behind api.?
5. Is anything else (names only) still pointed at the old server that the launch relies on?
**Not asked / not authorized:** any change to the old server, DNS, or anything else; any request to a site; this note is NOT a go. Reply on this branch.
Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
