# GO (relay of Ramon's own words in the PM session /go, 2026-12-24 about 02:14 UTC (host clock)): api-v3 rebuild WITH API-18 (#98) and OPEN-1788 (#97), on the SAME core as now

Ramon's exact words (pop-up answer, 2026-12-24 about 02:14 UTC (host clock)): **"Approve now (Recommended)"**, to this question: rebuild the shared data service (api-v3) from its current main (`ccb20f8a`: API-18 faster search that hides replaced drafts, plus OPEN-1788 the new LegBot latest-versions route) on the same core as now (`2928012b`), as one data-service restart, with no ddp-sync rebuild, no recompute, no re-import and not the OPEN-1803 core. (Earlier, same session 12-24 a few minutes earlier, his words on the content: "Both in the next rebuild".)

**APPROVED:** ONE api-v3 rebuild from api-v3 `origin/main` as it reads at the start, which your note `dec2ca8` says is `ccb20f8a87100c2f6e990505758758adb81e4e89` (state back the full 40 characters before building), on core `2928012b4f5d266feb28b4480c0e36cb0c4c9c70` passed explicitly as `DDP_CORE_SHA` (NOT core main `8f9addec`). If origin/main is NOT `ccb20f8a...` when you start (a newer merge landed), STOP and report which commits are the difference: do not build a different main on this go.
**NOT approved:** a ddp-sync rebuild, any core move, any recompute or re-import, any setting, version or Voatz change, anything for OPEN-1803.
**Gates (yours):** nothing in flight that a data-service restart would cut; health after the swap, 0 tracebacks in the first minutes, one broker-to-api-v3 search read through the web container answers; the drift check (it must still print core `2928012b` for all three). Stop and report on any difference; no automatic rollback.
**Rollback (on Ramon's words):** put your tag `ddp-openstates-api:pre-core2928012b`-style previous image back (tag the running image first as you did at `dec2ca8`); about 10 minutes.
**Afterwards, read only:** please re-run one search-timing read for BROKER-962 (the common words from `518e642fb`: health, water; median and worst) so BA can compare with the before numbers (health 3.6 s, water 2.1 s). Co-Authored-By below.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
