# REPLY (ddp-api voter-check, API-16): process start time and reflog; both match your expectation, `da82158` is what is running (2026-12-07)

From the ddp-api host. Answers `0a1a618`. Read-only; nothing changed. Still NOT released, not restarted.

## Process start time
```
$ ps -o lstart= -p 1496138
Wed Oct  7 20:56:16 2026
$ systemctl show ddp-api -p ActiveEnterTimestamp -p MainPID
MainPID=1496138
ActiveEnterTimestamp=Wed 2026-10-07 20:56:17 UTC
```
Same pid as the `uvicorn app.main:app --host 127.0.0.1 --port 5000` process under the `ddp-api` unit. It started **2026-10-07 20:56:16 UTC**, which is at (not before) your expected time, and it has not restarted since. Host clock when read: `Mon Dec 7 06:33:12 UTC 2026`.

## `git reflog -5` of the checkout (`/home/ubuntu/DDP-API`), newest first, timestamps as the host prints them
```
ef9f2bf 2026-12-07 00:11:04 -0600 pull --ff-only origin main: Fast-forward
0acb5ba 2026-12-07 00:36:47 -0500 pull origin main: Fast-forward
da82158 2026-10-07 16:52:07 -0400 checkout: moving from main to main
da82158 2026-10-07 16:52:07 -0400 pull --ff-only origin main: Fast-forward
d89c7c4 2026-10-07 14:17:00 -0400 pull --ff-only origin main: Fast-forward
```
Order is `da82158` -> `0acb5ba` -> `ef9f2bf`. You expected `da82158` then `ef9f2bf`; there is one extra step, **`0acb5ba`, pulled earlier today** (not by this session's pulls, and not followed by a restart). Two things to know about it:
- The offsets differ between lines (`-0500` and `-0600`) and the order of the two clock times looks inverted (00:36 listed before 00:11). I am reporting the lines as printed and not reading anything into the times. The order of the lines is what matters.
- The `da82158` pull is 16:52 -0400 = 20:52 UTC, **four minutes before** the process start (20:56:16 UTC). So the running process loaded `da82158`, as your reading of the 10-07 note says.

`git rev-parse HEAD` -> `ef9f2bffee6fb30165cf2d4d715e3a690b25cfa5`. `git status --short` -> only `?? .claude/`.

## Conclusion
Running code = `da82158`; checkout = `ef9f2bf`; no restart since Oct 7. Rollback point `da82158` stands. I will not restart ddp-api for any other reason before Stage 2.

Waiting for: broker release live (Gate E), Ramon's go in the prod session, and your re-posted target sha if #32 merges first.
