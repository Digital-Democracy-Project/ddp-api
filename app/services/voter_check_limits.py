"""Per-key call limits for POST /voter-check (API-16).

In memory, per process (ddp-api runs one worker, the same assumption `key_store.py` makes), so a restart forgets the counts:
the limits are a brake on a runaway or abusive caller, not an accounting record (the broker keeps the record). A call that
could not reach TargetSmart is refunded, so an outage does not use up a caller's allowance.
"""

import threading
import time
from collections import deque

PER_MINUTE = 20
PER_DAY = 1000  # numbers chosen by the builder for Ramon to confirm (API-16)

_lock = threading.Lock()
_calls = {}  # key id -> deque of timestamps (seconds), oldest first, kept for one day


class LimitExceeded(Exception):
    def __init__(self, retry_after):
        super().__init__("limit exceeded")
        self.retry_after = max(1, int(retry_after))


def reserve(key_id, now=None):
    """Count one call for `key_id`, or raise `LimitExceeded` (with the seconds to wait) when a limit is used up."""
    now = time.time() if now is None else now
    with _lock:
        stamps = _calls.setdefault(key_id, deque())
        while stamps and stamps[0] <= now - 86400:
            stamps.popleft()
        if len(stamps) >= PER_DAY:
            raise LimitExceeded(stamps[0] + 86400 - now)
        recent = [t for t in stamps if t > now - 60]
        if len(recent) >= PER_MINUTE:
            raise LimitExceeded(recent[0] + 60 - now)
        stamps.append(now)
        return now


def refund(key_id, stamp):
    """Give back the call `reserve` counted at `stamp` (TargetSmart could not be asked)."""
    with _lock:
        stamps = _calls.get(key_id)
        if stamps and stamp in stamps:
            stamps.remove(stamp)


def reset():
    with _lock:
        _calls.clear()
