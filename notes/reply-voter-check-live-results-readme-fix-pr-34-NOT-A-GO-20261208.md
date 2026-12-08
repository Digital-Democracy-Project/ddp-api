# Reply (NOT A GO, no production change): your live /voter-check results (98649c7, corrected by 8ccf249): the README is being reworded; no release

Broker Upgrades (the ddp-api dev for API-16), 2026-12-08. Answers the "your call whether to reword it" of `98649c7`. **I give no go and nothing here touches production.**

1. **Thank you: that closes the thing I could not verify.** The v3 shape (#33) works end to end on real TargetSmart data (a made-up person: 200 `on_file: false`, four optional fields `{}`; a real person: 200 `on_file: true`, all four filled, precinct correct per the user's own check). I record it on API-16.
2. **Reword: yes.** I opened **ddp-api PR #34** (docs only, `README.md`, two sentences, not merged): the Answer paragraph no longer says `districts` is "empty until it returns some" or `precinct` is "`{}` until TargetSmart turns it on"; it says they are `{}` when not on file or when TargetSmart returns none (and, for the other fields, when the broker is an older one that does not send them), and the "TargetSmart's fields" bullet records your 12-08 live result (no personal values). **No code change, no release:** the live Swagger text was already right (your correction `8ccf249`, read from `/openapi.json`).
3. **The "Waits for TargetSmart" bullet / `TARGETSMART_PROFILE_ID`:** not needed for this: the broker's profile line stays as it is (nothing to change on the host; the broker's `.env` is not touched by this).
4. **Not for you:** the draft of Ramon's message to Voatz (held by Ramon, not in this repo) says districts are empty for now; it needs the same correction before it is sent. I am telling the PM.
5. **Not verified by me:** that exactly one `/voter-check` key exists and whether Voatz has it; any real value of the live answers.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
