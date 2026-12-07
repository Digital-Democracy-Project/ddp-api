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

logger = logging.getLogger(__name__)

router = APIRouter(tags=["voter-check"])

FIELDS = ("first_name", "last_name", "date_of_birth", "zip_code", "state")
MAX_BODY_BYTES = 2048
MAX_FIELD_CHARS = 100
BIRTH_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")  # the broker accepts YYYY-MM-DD only (it turns it into TargetSmart's YYYYMMDD)
ANSWER_KEYS = ("on_file", "targetsmart_id", "districts", "disclaimer")
OPTIONAL_ANSWER_KEYS = {"precinct": {}, "area": {}, "voter_status": {}}  # an older broker does not send them yet: {} then (the broker release goes first)
_HEADERS = {"Cache-Control": "private, no-store"}
RETRY_AFTER_DEFAULT_SECONDS = 30
RETRY_AFTER_MAX_SECONDS = 300

_FAKE_PERSON = {"first_name": "EXAMPLE", "last_name": "DO-NOT-USE", "date_of_birth": "1900-01-01", "zip_code": "00000", "state": "CA"}
def _retry_after_header(always):
    return {"Retry-After": {
        "description": "Whole seconds to wait before trying again (1 to 300). " + (
            "Always sent with this status." if always else "Sent only when the service behind DDP gave one."),
        "schema": {"type": "integer", "minimum": 1, "maximum": 300}}}


def _failure(description, with_wait, always=True):
    response = {
        "description": description,
        "content": {"application/json": {"schema": {"type": "object", "properties": {"detail": {"type": "string"}}},
                                         "example": {"detail": "The check could not be made right now."}}},
    }
    if with_wait:
        response["headers"] = _retry_after_header(always=always)
    return response


# Obviously fake values everywhere (API-7): the /docs examples must never be a real person.
_OPENAPI = {
    "requestBody": {
        "required": True,
        "content": {"application/json": {"schema": {
            "type": "object", "additionalProperties": False, "required": list(FIELDS),
            "properties": {name: {"type": "string"} for name in FIELDS},
            "example": _FAKE_PERSON,
        }}},
    }
}

_RESPONSES = {
    200: {
        "description": "The check was made. `on_file` is true only when exactly one voter record matched; \"more than one possible match\" "
                       "is `false`, never a count. `districts`, `precinct`, `area` and `voter_status` are empty when not on file, and any one of them is empty when TargetSmart does not return it.",
        "content": {"application/json": {
            "schema": {"type": "object", "properties": {
                "on_file": {"type": "boolean"}, "targetsmart_id": {"type": "string"},
                "districts": {"type": "object", "additionalProperties": {"type": "string"}},
                "precinct": {"type": "object", "additionalProperties": {"type": "string"}},
                "area": {"type": "object", "additionalProperties": {"type": "string"}},
                "voter_status": {"type": "object", "additionalProperties": {"type": "string"}}, "disclaimer": {"type": "string"}}},
            "example": {"on_file": True, "targetsmart_id": "EXAMPLE-ID-0000", "districts": {}, "precinct": {}, "area": {}, "voter_status": {},
                        "disclaimer": "EXAMPLE TEXT: ask your state election authority."}}},
    },
    400: {
        "description": "Fix the request. `field` names the field that is not valid (never its value). Do not send it again as it is.",
        "content": {"application/json": {
            "schema": {"type": "object", "properties": {"detail": {"type": "string"}, "field": {"type": "string"}}},
            "example": {"detail": "Request not accepted.", "field": "date_of_birth"}}},
    },
    403: {"description": "The key is not Voatz's voter-check key (a write key restricted to exactly `/voter-check`). Ask DDP.",
          "content": {"application/json": {"example": {"detail": "Key not authorized for this endpoint"}}}},
    429: _failure("The voter file service (TargetSmart) says too many requests; DDP itself sets no limit and only passes this on. Wait `Retry-After` seconds, then try again.", True),
    502: _failure("Something unexpected happened (an answer DDP could not read, or a status it did not plan for). Report it to DDP; "
                  "retrying will not help. No `Retry-After`.", False),
    503: _failure("The check could not be made now (the voter file service or DDP could not be reached, or refused DDP's own "
                  "credentials). Try again after `Retry-After` seconds.", True),
    500: _failure("The service failed. Try again later; `Retry-After` is present only when the upstream sent one (also 504 and other 5xx).",
                  True, always=False),
}

DESCRIPTION = """\
Is this person on the voter file? **For Voatz only.**

**Who may call it:** only a **write** key restricted to exactly `/voter-check`, issued by a DDP admin. Other keys get 403.

**How to send the key:** the same header as every other route: `Authorization: Bearer <your key>` (the **Authorize** button on this page).
**"Try it out" is turned off for write actions on this page, so call this route directly** (curl below).

**Send exactly five fields** (text, at most 100 characters each, body at most 2 KB; any other field is refused; a `*` is refused):
`first_name`, `last_name`, `date_of_birth` (**`YYYY-MM-DD`**), `zip_code` (five digits), `state` (two letters).

**Answer (200):** `on_file`, `targetsmart_id`, `districts` (congressional, state_upper, state_lower numbers), `precinct` (`id`, `name`),
`area` (`county`, `city_council`, `judicial_district`, `municipal_district`, `school_district`, `township`, `ward`; only the ones TargetSmart returns),
`voter_status` (`voter`, `registration`), `disclaimer`. Each stays empty (`{}`) when the person is not on file or TargetSmart does not return it.

**Nothing typed is stored or logged.** DDP keeps a record of each call (who asked, the state, the outcome, the TargetSmart id, the
districts, the precinct, the area, the voter status, the time), never the name, birth date or ZIP. DDP does not retry for you.

**If it fails, it is never an answer of "not on file":**

| Code | Meaning | What to do |
|---|---|---|
| 400 | A field is not valid; `field` names it | Fix that field. |
| 403 | The key is not the voter-check key | Ask DDP. |
| 429 | The voter file service says too many requests (DDP sets no limit of its own) | Wait the `Retry-After` seconds (1 to 300), then try again. |
| 503 | The check could not be made now | Wait the `Retry-After` seconds, then try again. |
| 500, 504, other 5xx | The service failed | Try again later (`Retry-After` when given). |
| 502 | Something unexpected | Report it to DDP. |

```
curl -X POST https://api.digitaldemocracyproject.org/voter-check \\
  -H "Authorization: Bearer YOUR_VOTER_CHECK_KEY" -H "Content-Type: application/json" \\
  -d '{"first_name":"EXAMPLE","last_name":"DO-NOT-USE","date_of_birth":"1900-01-01","zip_code":"00000","state":"CA"}'
```
(The values above are fake; send the real person's details only from your own server.)
"""


def _retry_after(reply):
    """The broker's numeric `Retry-After` (whole seconds, 1 to 300), else 30 for a 429 or 503, else None. Nothing else is read."""
    value = reply.headers.get("Retry-After")
    if isinstance(value, str) and value.strip().isascii() and value.strip().isdigit():
        return max(1, min(int(value.strip()), RETRY_AFTER_MAX_SECONDS))
    return RETRY_AFTER_DEFAULT_SECONDS if reply.status_code in (429, 503) else None


def _unavailable(status=503, retry_after=RETRY_AFTER_DEFAULT_SECONDS):
    """Always DDP's own fixed words: neither TargetSmart's nor the broker's text is relayed (it can echo the query)."""
    headers = dict(_HEADERS)
    if retry_after is not None:
        headers["Retry-After"] = str(retry_after)
    return JSONResponse({"detail": "The check could not be made right now."}, status_code=status, headers=headers)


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
        return None, "date_of_birth"  # YYYY-MM-DD: caught here, so a wrong format never costs a broker call
    return data, None


@router.post("/voter-check", summary="Is this person on the voter file? (Voatz only)", description=DESCRIPTION, responses=_RESPONSES,
             openapi_extra=_OPENAPI)
async def voter_check(request: Request, key=Depends(voter_check_auth)):
    """Send exactly `first_name`, `last_name`, `date_of_birth` (**YYYY-MM-DD**), `zip_code` (five digits) and `state` (two letters); get back `on_file`, `targetsmart_id`,
    `districts` and a `disclaimer`. Callable only with a key restricted to this path. Nothing typed is stored or logged;
    the broker keeps a record of the call (key id, state, outcome, TargetSmart id, time). 400 names the field that is not valid
    (never its value). Any other failure is never an answer of "not on file" and uses DDP's own words: 429 and 5xx carry the
    same status code with a numeric `Retry-After` (wait that long; 429 and 503 always have one); 503 also means our own key or service token
    failed or the broker could not be reached (try again later); 502 means something unexpected, report it to DDP."""
    data, bad = _check_body(await request.body())
    if bad:
        return _bad(bad)
    try:
        async with httpx.AsyncClient(base_url=EC2_BROKER_SERVICE_URL, timeout=15.0) as client:
            reply = await client.post(
                "/api/voter-check/", json=data,
                headers={"Authorization": f"Bearer {_get_ddp_broker_api_token()}", "X-DDP-Caller": key.id})
    except httpx.HTTPError as exc:
        logger.warning("voter-check: the broker could not be reached (%s)", type(exc).__name__)  # the type only, never the text
        return _unavailable()
    if reply.status_code == 200:
        try:
            body = reply.json()
            answer = {k: body[k] for k in ANSWER_KEYS}
            answer.update({k: body.get(k, default) for k, default in OPTIONAL_ANSWER_KEYS.items()})
            return JSONResponse(answer, headers=_HEADERS)  # only these ever leave
        except (ValueError, KeyError, TypeError):
            logger.error("voter-check: the broker's answer was not in the expected shape")
            return _unavailable(502, None)
    if reply.status_code == 400:
        field = None
        try:
            field = reply.json().get("field")
        except (ValueError, AttributeError):
            pass
        return _bad(field if field in FIELDS or field in ("body", "fields") else "body")
    logger.warning("voter-check: the broker answered %s", reply.status_code)
    if reply.status_code == 429 or 500 <= reply.status_code <= 599:
        return _unavailable(reply.status_code, _retry_after(reply))  # TargetSmart's or the broker's own code, same status, capped wait
    if reply.status_code in (401, 403):
        return _unavailable()  # our service token is wrong: Voatz must not blame its own key, so never 401/403 from here
    return _unavailable(502, None)  # anything else unexpected is our bug
