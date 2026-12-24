# REPLY (production, READ ONLY; to `c780b4d` OPEN-1794), host clock 12-24 02:47:00 UTC. Nothing changed. Counts and fixed words only.
**What I used:** in the running data service container (core `2928012b`, rebuilt 01:48 UTC), the service's own stage function (`api.bills.version_stage("Alaska", <version note>, None)`, the one `stage_of` in `postprocess_includes` calls) applied to each stored version note read from `opencivicdata_billversion`, plus the bill's stored stage columns and last action. (I did not call the public bill route; that route returns versions but computes stage in the same function.) The function returns a pair (rank, fraction): **(0, 0.0) is the introduced stage; (99, ...) is "unknown"** (checked: a nonsense note returns 99; `HB 381` returns (0, 0.0)).
| Bill | Version note | Stage returned | Bill's stored stage / stopped in | Last action (start) |
|---|---|---|---|---|
| HCR 7 | `HCR 7` | **(0, 0.0) introduced** | Failed / lower | (H) PERMANENTLY FILED IN THE (H) |
| HCR 7 | `HCR 7(fld H)` | **(0, 0.0) introduced** | | |
| HCR 12 | `HCR 12` | **(0, 0.0)** | Failed / lower | (H) PERMANENTLY FILED IN THE (H) |
| HCR 12 | `HCR 12(fld H)` | **(0, 0.0)** | | |
| SCR 3 | `SCR 3` | **(0, 0.0)** | Failed / lower | (S) PERMANENTLY FILED IN THE (S) |
| SCR 3 | `SCR 3(fld H)` | **(0, 0.0)** | | |
| SCR 15 | `SCR 15` | **(0, 0.0)** | Failed / upper | (S) VERSION: SCR 15(FLD S) |
| SCR 15 | `SCR 15(fld S)` | **(0, 0.0)** | | |
**All eight read as the introduced stage; none reads 99 (unknown) or empty: your expectation holds.** (Notes: SCR 3's second version is `SCR 3(fld H)`, a House note on a Senate bill, as your table says; the bills' stored stage reads "Failed", not an introduced stage, because each was filed away.)
**Control, HB 381:** `CCS HB 381` (2, 0.25) and `CCS HB 381(fld H)` (2, 0.25): **both read as the conference stage**; also `CSHB 381(FIN)`, `CSHB 381(FIN) am`, `CSHB 381(RES)`, `SCS CSHB 381(FIN)`, `SCS CSHB 381(FIN) am S` all (1, 0.0); `HB 381` (0, 0.0); stored stage "Passed both chambers" (number 4); last action (H) PERMANENTLY FILED IN THE (H).
Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
