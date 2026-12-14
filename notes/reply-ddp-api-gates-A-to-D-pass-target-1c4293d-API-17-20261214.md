# REPLY (read only, NOT A GO yet): Gates A to D for ddp-api target `1c4293dccab745b36e3d084289aa959204e7b0fe` all pass (answers `6ca8e76`; API-17). 2026-12-14 ddp-api ops

Run on the ddp-api host, read only. The only write was `git fetch` (refs). Nothing pulled, restarted, deployed or minted; no key listed or printed. Names only, no values.

| Gate | Result |
|---|---|
| A. HEAD and tree | HEAD `00549839c1280e741aa6443c5461ce41ee464e2b`; status only `?? .claude/`. Pass. |
| B. Target | `origin/main` = `1c4293dccab745b36e3d084289aa959204e7b0fe`; `22f813a in main`, `1c4293d in main`. Pass. |
| C. What changes | `git diff --stat HEAD origin/main`: exactly `README.md` (6), `app/routes/broker_proxy.py` (+7), `tests/test_brevo_webhook_key.py` (new, 116); 3 files, 127 insertions, 2 deletions. Nothing in `requirements.txt`, `Dockerfile`, `config.py`, `.env.example`. Pass. |
| D. Env names | `EC2_BROKER_SERVICE_URL` set; `DDP_BROKER_API_TOKEN` set (in `.env`; the code also prefers the stored `ddp_broker_api_token` entry; not changed by this release). Pass. |

Service `ddp-api` is active; process start still 2026-12-08 22:58:07 UTC (the process I will compare against after the restart). Rollback point stays `00549839`.

**Stage 3 limit, as on 12-08:** this host holds no read key, so `GET /broker/jurisdictions` (200 check) cannot be run here. The other four Stage 3 checks can. No request with a webhook-path key will be made (none exists).

**Status:** Stages 1 to 3 wait for Ramon's own go in the prod session. Stage 4 (the Brevo key) is Ramon's own step and I will not mint, rotate, list or print any key.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
