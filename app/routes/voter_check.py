"""POST /voter-check: a voter-file check for Voatz, forwarded to ddp-broker-py (API-16).

Ramon, 2026-12-02/03/06 (Jira API-16): only Voatz calls it, with its own admin-issued key restricted to this path alone; the
answer is whether the person is on the voter file, the TargetSmart id (Voatz re-verifies voters by it when district maps are
redrawn) and the districts TargetSmart returns. ddp-api has no database, so the broker asks TargetSmart and keeps the record
(who asked, what came back, when; indefinitely). **The name, birth date and ZIP are never kept, logged or echoed here**: the body
is read by hand (never as a validated model, whose 422 answer would echo the input), only field NAMES appear in an error, and
nothing but fixed text is logged.
"""

import json
import logging
import re

import httpx
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.middleware.auth import voter_check_auth
from app.routes.broker_proxy import EC2_BROKER_SERVICE_URL, _get_ddp_broker_api_token
from app.services import voter_check_limits as limits

logger = logging.getLogger(__name__)

router = APIRouter(tags=["voter-check"])

FIELDS = ("first_name", "last_name", "date_of_birth", "zip_code", "state")
MAX_BODY_BYTES = 2048
MAX_FIELD_CHARS = 100
BIRTH_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")  # the broker accepts YYYY-MM-DD only (it turns it into TargetSmart's YYYYMMDD)
ANSWER_KEYS = ("on_file", "targetsmart_id", "districts", "disclaimer")
_HEADERS = {"Cache-Control": "private, no-store"}

_OPENAPI_BODY = {
    "requestBody": {
        "required": True,
        "content": {"application/json": {"schema": {
            "type": "object", "additionalProperties": False, "required": list(FIELDS),
            "properties": {name: {"type": "string"} for name in FIELDS},
            # obviously fake values (API-7): the /docs example must never be a real person
            "example": {"first_name": "EXAMPLE", "last_name": "DO-NOT-USE", "date_of_birth": "1900-01-01", "zip_code": "00000", "state": "CA"},
        }}},
    }
}


def _bad(field, status=400):
    return JSONResponse({"detail": "Request not accepted.", "field": field}, status_code=status, headers=_HEADERS)


def _check_body(raw):
    """The five fields as a dict, or the NAME of the first thing wrong (never a value)."""
    if len(raw) > MAX_BODY_BYTES:
        return None, "body"
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        return None, "body"
    if not isinstance(data, dict):
        return None, "body"
    if set(data) - set(FIELDS):
        return None, "fields"  # an unknown field is refused whole; its name is not echoed
    for name in FIELDS:
        value = data.get(name)
        if not isinstance(value, str) or not value.strip() or len(value) > MAX_FIELD_CHARS or "*" in value:
            return None, name  # missing, not text, too long, or a wildcard (a way to search the voter file)
    if not BIRTH_DATE.match(data["date_of_birth"]):
        return None, "date_of_birth"  # YYYY-MM-DD: caught here, so a wrong format never costs a broker call or an allowance
    return data, None


@router.post("/voter-check", summary="Is this person on the voter file? (Voatz only)", openapi_extra=_OPENAPI_BODY)
async def voter_check(request: Request, key=Depends(voter_check_auth)):
    """Send exactly `first_name`, `last_name`, `date_of_birth` (**YYYY-MM-DD**), `zip_code` (five digits) and `state` (two letters); get back `on_file`, `targetsmart_id`,
    `districts` and a `disclaimer`. Callable only with a key restricted to this path. Nothing typed is stored or logged;
    the broker keeps a record of the call (key id, state, outcome, TargetSmart id, time). 400 names the field that is not valid
    (never its value); 429 is the per-key limit; 503 means TargetSmart could not be asked (never an answer of "not on file")."""
    data, bad = _check_body(await request.body())
    if bad:
        return _bad(bad)
    try:
        stamp = limits.reserve(key.id)
    except limits.LimitExceeded as exc:
        return JSONResponse({"detail": "Too many checks; try again later."}, status_code=429,
                            headers={**_HEADERS, "Retry-After": str(exc.retry_after)})
    try:
        async with httpx.AsyncClient(base_url=EC2_BROKER_SERVICE_URL, timeout=15.0) as client:
            reply = await client.post(
                "/api/voter-check/", json=data,
                headers={"Authorization": f"Bearer {_get_ddp_broker_api_token()}", "X-DDP-Caller": key.id})
    except httpx.HTTPError as exc:
        limits.refund(key.id, stamp)
        logger.warning("voter-check: the broker could not be reached (%s)", type(exc).__name__)  # the type only, never the text
        return JSONResponse({"detail": "The check could not be made right now."}, status_code=503, headers=_HEADERS)
    if reply.status_code == 200:
        try:
            body = reply.json()
            return JSONResponse({k: body[k] for k in ANSWER_KEYS}, headers=_HEADERS)  # only these four ever leave
        except (ValueError, KeyError, TypeError):
            logger.error("voter-check: the broker's answer was not in the expected shape")
            return JSONResponse({"detail": "The check could not be made right now."}, status_code=502, headers=_HEADERS)
    if reply.status_code == 400:
        field = None
        try:
            field = reply.json().get("field")
        except (ValueError, AttributeError):
            pass
        return _bad(field if field in FIELDS or field in ("body", "fields") else "body")
    limits.refund(key.id, stamp)  # TargetSmart (or the broker) could not answer: not counted against the caller
    logger.warning("voter-check: the broker answered %s", reply.status_code)
    status = 503 if reply.status_code in (502, 503, 504) else 502
    return JSONResponse({"detail": "The check could not be made right now."}, status_code=status, headers=_HEADERS)
