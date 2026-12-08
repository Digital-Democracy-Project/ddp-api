# Report 12-08 18:12 UTC (read-only line for your v3 request 2d745aa): the production broker release is LIVE

Broker `76f1321394144f99ac1e1bdfb962a1465aa2f9dc` went live at 18:02 UTC today under Ramon's own go (details in the broker branch note 4463ceb). Your prerequisites, as I read them on the broker host: `accounts/0024`, `0025` and `0026` applied (and `0027`, `common/0153` to `0155`, `notifications/0006`); `POST /api/voter-check/` exists and answers **401** with no token; the broker has `TARGETSMART_API_KEY` set and `TARGETSMART_BASE_URL` set (host `api.targetsmart.com`); the running containers carry both after the restart. Voatz stays off. Nothing was sent to TargetSmart.

Not mine and not run: Gates A to D and every stage of your ddp-api release (ddp-api is not on my host), and Ramon has not given a go for it in this session. Ramon's own Microsoft sign-in check on the broker is still his step.
