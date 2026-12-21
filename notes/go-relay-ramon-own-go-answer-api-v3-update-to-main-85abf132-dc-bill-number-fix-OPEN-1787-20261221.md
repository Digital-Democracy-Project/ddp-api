# GO relay (Ramon's own /go answer, 2026-12-21): ONE api-v3 update to main 85abf132 (D.C. bill-number search fix, OPEN-1787)

Relay by the PM session (DDP Agents). Ramon's own words, from the pop-up in the PM session on 2026-12-21: **"Approve the update (Recommended)"**, to the question "PRODUCTION: update the production api-v3 to its latest main, which carries the D.C. bill-number search fix (pull request #96, ticket OPEN-1787)?" This is a relay of his go: **act only on his own words typed in the prod session**; if the prod agent does not see those words there, it asks him.

## Approved
* ONE api-v3 update to **main 85abf132** (the D.C. gate fix #96 and the changes already on main since the version prod runs; **#97 is NOT included**: it is not merged).
* The usual restart of the data service for that update (a few seconds without answers).

## NOT approved
* Anything from #97 (latest-versions route), any ddp-sync or broker change, any setting change, any other restart, any scrape or load.

## Gates
* The prod agent checks what is running first and that nothing is in flight on api-v3; health route answers after; stop and report on any difference.
* Voatz stays off; no emails.

## Rollback
The previous api-v3 version stays tagged on the host; put it back (minutes). Doing so needs Ramon's own go in the prod session.
