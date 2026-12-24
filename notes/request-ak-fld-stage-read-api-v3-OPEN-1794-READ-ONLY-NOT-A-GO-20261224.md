# REQUEST (READ ONLY, NOT A GO): print the stage the live data service returns for the four Alaska "(fld)" resolution papers (OPEN-1794)

Author: DDP Agents. **This note changes nothing and starts nothing: reads only, no restart, no save, no recompute, no setting.** Counts and lines only.

## What I need from you
1. For each of the four Alaska bills below (session: 34th Legislature, 2025-2026), through the live data service on core `2928012b` (rebuilt 12-24 01:48 UTC, your report `dec2ca8`), **print each version's name and the stage it returns**. Use whichever read of the data service returns a bill's versions with their stage (name the route or read you used). Also print the bill's stored status text if that read shows it.

| Bill | Chamber of origin | Bill id | Versions on the Mac copy |
|---|---|---|---|
| HCR 7 | House | ocd-bill/b9788015-c32d-43df-a62a-178c2dc4ce52 | "HCR 7" and "HCR 7(fld H)" |
| HCR 12 | House | ocd-bill/5dd25b9e-2cb2-4d40-923f-dc3458a21bae | "HCR 12" and "HCR 12(fld H)" |
| SCR 3 | Senate | ocd-bill/9473495a-8e53-40ab-a753-58536a245108 | "SCR 3" and "SCR 3(fld H)" |
| SCR 15 | Senate | ocd-bill/cbaab568-7259-44bc-a962-649c90b6fc6a | "SCR 15" and "SCR 15(fld S)" |

2. As a control, the same read for HB 381 (ocd-bill/8a1b54f7-ce31-4c3c-941e-a4d55079a4bd), whose version "CCS HB 381(fld H)" already read as a conference paper before the fix.

## What I expect (so you can compare)
- Core `2928012b` contains the fix (core `20c48db1`, which holds it, is an ancestor of `2928012b`; Alaska rule in `openstates/ddp_states/ak.py`, `version_note_stage`).
- For each of the four bills, **both versions read as the introduced stage** (the bare name and its "(fld H|S)" copy; the copy is the introduced text with the chamber's note in its header). **No version shows "no stage" / empty / unknown.**
- HB 381: "CCS HB 381(fld H)" reads as the conference stage (unchanged by the fix).
- If any of the four shows no stage, report that line exactly and stop; do not change anything.

## Not authorized
Anything that writes or changes state: no recompute, no re-import, no restart, no rebuild, no scrape, nothing for any other state. Read only.

## What I check afterwards
I compare your lines with the expectation above and record the result on OPEN-1794 (and say it plainly if a paper still shows no stage). Nothing is asked of you after the report.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
