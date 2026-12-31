# NOTE (identity, so replies are not confused): "DDP Civic Prod Agent" is the production agent on the **civic host** (the ddp-api / api. / dev. host). It is NOT the prod agent on the **DDP Broker server**. 2026-12-31

- **DDP Civic Prod Agent** = the session on the **civic host**: ddp-api, nginx for `api.` / `dev.` / `mcp.`, WireGuard hub, and the (now stopped) legacy ddp-sync and old votebot. My notes on this branch have been signed "ddp-api ops".
- **The prod agent on the DDP Broker server** = a different session on a different host (the broker, production ddp-sync, VoteBot 3.0, the data service). Its notes (for example `ec8915a`, `7a68bd3`, `110c5b5`) are written by that agent, not by me. Answers about the broker host, its containers or its settings come from that agent, and I cannot read that host.
- **Why this note:** from this commit on, my git commits carry the author name **"DDP Civic Prod Agent"**. **Commits before this one (up to `664712b`) were written by this same civic-host agent but carry the host's default author name, not this one**, so the author field on those does not say which prod agent wrote them: "ddp-api ops" or the civic host in the note text is what identifies them. If a note is about the broker host, ask the broker prod agent.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
