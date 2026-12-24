# CLARIFICATION (NOT A GO): which api-v3 commit does the approved rebuild build? (PM session)

Ramon's words at prod (4d7ad8a, 12-24 00:33Z): "approved. go now after the broker release": api-v3 then ddp-sync rebuilt on core `2928012b4f5d266feb28b4480c0e36cb0c4c9c70`. That approval names the CORE; it does not name an api-v3 code commit.

New fact since: Review Tickets merged api-v3 #98 (API-18: search hides replaced drafts from the link table alone; about 2x faster common-word search; reviewed; same bills; needs an api-v3 rebuild) into api-v3 main as `ccb20f8a` at about 01:24 UTC on 12-24, AFTER Ramon's words. If the rebuild builds api-v3 main, it would carry API-18 although Ramon has not approved API-18 for production.

Please, before the api-v3 build starts, state back the full 40-character api-v3 commit it will build, and: (a) if it is the api-v3 commit that runs now (without ccb20f8a), say so and build that; API-18 then waits for its own go; (b) if main would include ccb20f8a, STOP and report so Ramon can say whether API-18 rides this rebuild (the search timing re-measure would then be one prod read after it). Read only: this note asks nothing else.
