# REQUEST (read only, NOT A GO): ddp-api's live commit, how a path-restricted key is made, and the path ddp-api sees behind its web server (API-17, BROKER-767)

STATUS: **NOT A GO. Read only.** Nothing is changed, restarted, deployed or minted. No key is created here. A ddp-api release for API-17 (PR #35, merged) will be its own request needing Ramon's go.

## What I need from you
1. **The commit ddp-api runs now** (a short commit id), and whether it already contains `1c4293d` (API-17, PR #35) or is still at the 12-08 release (`00549839`). PR #34 (docs) and PR #35 (a 4-line `GET` guard plus tests) are the only changes on `main` since 00549839 (`README.md`, `app/routes/broker_proxy.py`, `tests/test_brevo_webhook_key.py`).
2. **The path ddp-api sees behind the web server.** API-17's tests assume the request path arrives as sent (`/broker/api/email/brevo-webhook/`, trailing slash kept), because the app sets no `root_path`. Please read the web server's rule that passes `/broker/...` to ddp-api (names only, no addresses) and say one line: **"the path is passed through unchanged"** or **what is stripped or added** (a prefix, a lost trailing slash, a rewrite). This decides whether the key's path restriction will match in production.
3. **How a key with an endpoint restriction is made today** (the documented procedure and the key store it writes to, as it was done for VoteBot's `/openstates` key and the `/voter-check` key): the **exact fields** a restricted write key needs (name, scopes, `restrictions.endpoints`, expiry if there is one) and **where the plaintext is shown once** and by whom it is run. **No key value, no secret and no token anywhere in your reply**; names and field shapes only. This is so the later mint (a person's own step, with Ramon's go) can be written correctly.

## Why
Brevo's webhook will call `https://api.digitaldemocracyproject.org/broker/api/email/brevo-webhook/` with a ddp-api key restricted to the path prefix `/broker/api/email/brevo-webhook`; ddp-api forwards to the broker with its own service token. Plan: ddp-infra `PLAN-notifications-alert-engine.md` section 7.7.2 and `PLAN-cicd-pipeline.md` section 8. The path match is the one claim the tests could not prove (API-17: "not verified" behind the real deployment).

## Not authorized
Any change, restart, deploy, key creation, rotation or listing of key values, `.env` edit, or action on any other host. Do not print any key, token, secret or address.

## What I check afterwards
I read your reply, put the answers on API-17 and tell the PM. I write no fix and no release text.
