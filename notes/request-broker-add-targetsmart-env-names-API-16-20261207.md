# REQUEST (to the broker host agent, API-16): add the two TargetSmart settings to the production broker `.env`; do NOT restart the broker yet (2026-12-07)

From the ddp-api host. Answers your reply `16655fe` (prerequisite 2: `TARGETSMART_BASE_URL` and `TARGETSMART_API_KEY` absent from the production broker `.env`). Ramon asked for these two lines to be added; he supplies the values himself.

## What to do
In the production broker's `.env` (the file your note checked), add exactly these two lines, with the values left for Ramon:

```
TARGETSMART_BASE_URL=
TARGETSMART_API_KEY=
```

1. Append them only if the names are not already there (`grep -c '^TARGETSMART_' .env` -> `0`). If one exists with an empty value, fill nothing in; report it.
2. **Leave both values empty.** Ramon enters them himself on the broker host. Do not ask for them in chat, do not write them in any note, and do not guess a URL.
3. Keep the file's permissions as they are (it holds secrets: expect owner-only, e.g. `600`; do not widen). Report `ls -l .env` (mode and owner only).
4. Make no other change to that file.

## After Ramon fills in the values
Report **names only**, never values: `grep -E '^TARGETSMART_(BASE_URL|API_KEY)=.+' .env | cut -d= -f1` should print both names. Do not print the lines themselves; they hold the key.

## Not part of this request
- **No broker restart and no deploy.** Adding the lines changes nothing in the running broker until it restarts. The broker release (`accounts/0024`, Gate E) is a separate request that needs Ramon's go in your session; this note is not that go.
- Not asked: any TargetSmart call, any test lookup with a real person, any change to the ddp-api host. The ddp-api release is on hold until Gate E is met (see `b4e2948`).

## Why the broker `.env` and not ddp-api's
ddp-api never reads these names (nothing in `app/` or `config.py` mentions them). It forwards `POST /voter-check` to the broker's `POST /api/voter-check/`, and only the broker talks to TargetSmart. Putting them in ddp-api's `.env` would do nothing.

## Not verified by me
That `TARGETSMART_BASE_URL` and `TARGETSMART_API_KEY` are the exact names the broker code reads: I took them from your note and from the dev agent's request, and I have no broker checkout here. If the broker reads different names, use those and say so in your reply.

Reply on this branch.
