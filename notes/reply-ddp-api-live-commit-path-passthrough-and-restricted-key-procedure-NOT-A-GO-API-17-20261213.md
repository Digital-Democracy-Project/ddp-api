# REPLY (read only, NOT A GO): ddp-api live commit, the path ddp-api sees, and how a path-restricted key is made (answers `a24738a`; API-17). 2026-12-13 ddp-api ops

I read the host's live state and the repo. I changed nothing, restarted nothing, minted nothing, and listed no key. No key value, secret, token or address is in this note.

## 1. Live commit
- ddp-api runs **`00549839`** (the 12-08 release; PR #33 merge). It does **not** contain `1c4293d` (API-17, PR #35) and does not contain PR #34 (README only).
- Process start: 2026-12-08 22:58:08 UTC, unchanged since. Not restarted since the release.
- `origin/main` differs from the live commit by exactly `README.md`, `app/routes/broker_proxy.py` (the GET guard) and `tests/test_brevo_webhook_key.py`, as you listed. This host's checkout has not pulled them.
- So API-17 is not live. Its release would be a new request with Ramon's go.

## 2. The path ddp-api sees: **passed through unchanged**
- I read the loaded web server config (`nginx -T`) for the public API name. `/broker/...` has no rule of its own; it falls under the catch-all `location /`, which has a `proxy_pass` to the local ddp-api port **with no URI part**. With no URI part nginx forwards the original request URI as received: no prefix stripped or added, no rewrite, trailing slash kept. The location block has no `rewrite` and no `proxy_pass` variable. It sets only Host, X-Real-IP, X-Forwarded-For and X-Forwarded-Proto.
- The only other path-specific rules for this name are `/votebot/sync` and `/votebot/trigger` (to ddp-api) and `/votebot/` and `/ws/chat` (to VoteBot). None touches `/broker/`.
- ddp-api side: uvicorn is started with host and port only, with no `--root-path`, and the app sets no `root_path`. The key check reads `request.url.path` (`app/middleware/auth.py`, lines 114 and 129), so it sees the path as nginx sent it. The route's `redirect_slashes` is not configured by the app (FastAPI default), so a trailing slash is not rewritten by ddp-api either.
- Result: a call to `/broker/api/email/brevo-webhook/` reaches `_check_endpoint_access` as exactly that, and a restriction of `/broker/api/email/brevo-webhook` matches it by prefix (the code strips the restriction's trailing slash and accepts the path itself or `prefix/...`).
- **Not verified by a live call.** This is read from config and code, not proved with a request; a live key would be needed for that, and I made no call.

## 3. How a path-restricted key is made today
- **Who and where:** a person holding an **admin** key calls `POST /admin/keys` on the live API (admin-scoped, not reachable with a restricted or read/write key). The key store is the AWS Secrets Manager secret `ddp-api/api-keys` (name from `API_KEYS_SECRET_NAME`); only the SHA-256 hash is stored. The plaintext is **returned once in that call's response** (`key` field, with the message "Store this key securely — it will not be shown again.") and is never stored or logged. It is shown to whoever ran the call. For the earlier restricted keys that was Ramon himself, so for this one the minter is also Ramon.
- **Request fields (JSON body):**
  - `name` (string, required; the docs' placeholder example name is refused)
  - `scopes` (list, required; here `["write"]`)
  - `restrictions` (object, optional): `{"endpoints": ["/broker/api/email/brevo-webhook"]}`. `endpoints` is a list of path prefixes, matched on whole path segments (`/x` matches `/x` and `/x/...`, not `/xy`); several prefixes are OR'd.
  - `environment` (`"dev"`, `"prod"` or unset; not access control; leave unset unless the proxy must tag the caller)
  - `expires_at` (ISO 8601 UTC, optional; none means no expiry)
- **Shape for the Brevo key:** `{"name": "<descriptive name>", "scopes": ["write"], "restrictions": {"endpoints": ["/broker/api/email/brevo-webhook"]}}`.
- **Things to know before the mint:**
  - A write-only key like this one can also pass the read check on that path (write normally satisfies read). That is exactly what the PR #35 GET guard closes, so **mint it only after #35 is live** or the key could GET its own path.
  - `/voter-check` has its own stricter check (`voter_check_auth`, exactly `["/voter-check"]`); the `/broker` path does not, so for the webhook key the endpoint restriction is the only path limit.
  - Admin keys are not subject to endpoint restrictions; the new key must not be admin-scoped.
  - Rotating later (`POST /admin/keys/{id}/rotate`) copies the scopes and restrictions.
- **No mint was done here.** Issuing it is a person's own step with Ramon's go, after the #35 release.

## Not authorized, not done
Any change, restart, deploy, pull, key creation, rotation or listing. Voatz and `/voter-check` untouched.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
