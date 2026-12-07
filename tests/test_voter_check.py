"""Tests for POST /voter-check (API-16): Voatz-only key, strict body, wildcard refusal, forward to the broker,
and nothing personal in any response, log line or the call sent on."""

import logging
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest


# Distinctive values so a leak anywhere is found by a plain substring search.
PERSON = {"first_name": "Zxqvfirst", "last_name": "Zxqvlast", "date_of_birth": "1977-03-14", "zip_code": "90210", "state": "CA"}
SECRETS = ("Zxqvfirst", "Zxqvlast", "1977-03-14", "90210")
ANSWER = {"on_file": True, "targetsmart_id": "TS-123", "districts": {}, "disclaimer": "Ask the state election authority."}


def _issue_key(test_client, admin_header, scopes, endpoints):
    resp = test_client.post(
        "/admin/keys", json={"name": "Voatz", "scopes": scopes, "restrictions": {"endpoints": endpoints}}, headers=admin_header)
    assert resp.status_code == 200
    return resp.json()["key"], resp.json().get("id") or resp.json().get("key_id")


@pytest.fixture
def voatz(key_store_with_test_keys, test_client):
    admin_h = {"Authorization": f"Bearer {key_store_with_test_keys['admin']}"}
    key, key_id = _issue_key(test_client, admin_h, ["write"], ["/voter-check"])
    return {"headers": {"Authorization": f"Bearer {key}"}, "key_id": key_id, "admin": admin_h, "client": test_client}


def _broker(status=200, body=None, error=None, headers=None):
    reply = MagicMock()
    reply.status_code = status
    reply.headers = headers or {}
    reply.json = MagicMock(return_value=ANSWER if body is None else body)
    client = MagicMock()
    client.post = AsyncMock(side_effect=error) if error else AsyncMock(return_value=reply)
    cm = MagicMock()
    cm.__aenter__ = AsyncMock(return_value=client)
    cm.__aexit__ = AsyncMock(return_value=False)
    return cm, client


def _call(voatz, body=None, status=200, broker_body=None, error=None, raw=None, headers=None):
    cm, client = _broker(status, broker_body, error, headers)
    with patch("app.routes.voter_check.httpx.AsyncClient", return_value=cm) as factory:
        kwargs = {"content": raw, "headers": {**voatz["headers"], "Content-Type": "application/json"}} if raw is not None else {
            "json": PERSON if body is None else body, "headers": voatz["headers"]}
        resp = voatz["client"].post("/voter-check", **kwargs)
    return resp, client, factory


class TestWhoMayCall:
    def test_no_key_is_refused(self, test_client):
        assert test_client.post("/voter-check", json=PERSON).status_code == 401

    def test_env_var_write_token_is_refused(self, test_client, auth_headers):
        cm, client = _broker()
        with patch("app.routes.voter_check.httpx.AsyncClient", return_value=cm):
            assert test_client.post("/voter-check", json=PERSON, headers=auth_headers).status_code == 403
        client.post.assert_not_called()

    def test_unrestricted_write_key_is_refused(self, key_store_with_test_keys, test_client):
        h = {"Authorization": f"Bearer {key_store_with_test_keys['write']}"}
        cm, client = _broker()
        with patch("app.routes.voter_check.httpx.AsyncClient", return_value=cm):
            assert test_client.post("/voter-check", json=PERSON, headers=h).status_code == 403
        client.post.assert_not_called()

    def test_key_that_also_reaches_other_routes_is_refused(self, key_store_with_test_keys, test_client):
        admin_h = {"Authorization": f"Bearer {key_store_with_test_keys['admin']}"}
        for endpoints in (["/voter-check", "/broker"], ["/"]):
            key, _ = _issue_key(test_client, admin_h, ["write"], endpoints)
            cm, client = _broker()
            with patch("app.routes.voter_check.httpx.AsyncClient", return_value=cm):
                resp = test_client.post("/voter-check", json=PERSON, headers={"Authorization": f"Bearer {key}"})
            assert resp.status_code == 403, endpoints
            client.post.assert_not_called()

    def test_read_only_key_is_refused(self, key_store_with_test_keys, test_client):
        admin_h = {"Authorization": f"Bearer {key_store_with_test_keys['admin']}"}
        key, _ = _issue_key(test_client, admin_h, ["read"], ["/voter-check"])
        assert test_client.post("/voter-check", json=PERSON, headers={"Authorization": f"Bearer {key}"}).status_code == 403

    def test_the_voatz_key_reaches_nothing_else(self, voatz):
        assert voatz["client"].get("/broker/api/status/", headers=voatz["headers"]).status_code == 403

    def test_the_voatz_key_is_accepted(self, voatz):
        resp, client, _ = _call(voatz)
        assert resp.status_code == 200
        client.post.assert_called_once()


class TestRequestChecks:
    @pytest.mark.parametrize("name", list(PERSON))
    def test_a_wildcard_in_any_field_is_refused_before_the_broker(self, voatz, name):
        resp, client, _ = _call(voatz, {**PERSON, name: PERSON[name][:2] + "*"})
        assert resp.status_code == 400 and resp.json()["field"] == name
        client.post.assert_not_called()

    @pytest.mark.parametrize("name", list(PERSON))
    def test_a_missing_or_empty_field_is_named(self, voatz, name):
        for body in ({k: v for k, v in PERSON.items() if k != name}, {**PERSON, name: "  "}, {**PERSON, name: 5}):
            resp, client, _ = _call(voatz, body)
            assert resp.status_code == 400 and resp.json()["field"] == name
            client.post.assert_not_called()

    def test_an_extra_field_is_refused_whole_and_not_echoed(self, voatz):
        resp, client, _ = _call(voatz, {**PERSON, "party": "x"})
        assert resp.status_code == 400 and resp.json() == {"detail": "Request not accepted.", "field": "fields"}
        assert "party" not in resp.text
        client.post.assert_not_called()

    def test_a_long_field_a_big_body_and_bad_json_are_refused(self, voatz):
        for resp_client in (_call(voatz, {**PERSON, "first_name": "a" * 101}), _call(voatz, raw=b'{"x": "' + b"a" * 3000 + b'"}'),
                            _call(voatz, raw=b"not json"), _call(voatz, raw=b"[1, 2]")):
            resp, client, _ = resp_client
            assert resp.status_code == 400
            client.post.assert_not_called()

    def test_a_refusal_never_echoes_what_was_sent(self, voatz):
        resp, _, _ = _call(voatz, {**PERSON, "zip_code": "9021*"})
        assert not any(s in resp.text for s in SECRETS)


class TestDocsExample:
    """The /docs example must be a body the whole path accepts (ddp-api's checks AND the broker's: dates are YYYY-MM-DD, the state a
    real one). On 2026-12-07 the broker's own clean_birth_date / clean_state / clean_zip accepted exactly this body and refused
    the first version (YYYYMMDD and state ZZ), which is why the example is pinned here."""

    def _example(self):
        from app.main import app
        from fastapi.openapi.utils import get_openapi
        spec = get_openapi(title="t", version="0", routes=app.routes)
        return spec["paths"]["/voter-check"]["post"]["requestBody"]["content"]["application/json"]["schema"]["example"]

    def test_the_example_passes_this_routes_own_checks_and_reaches_the_broker(self, voatz):
        resp, client, _ = _call(voatz, self._example())
        assert resp.status_code == 200
        client.post.assert_called_once()

    def test_the_example_has_the_shape_the_broker_accepts(self):
        import re
        example = self._example()
        assert set(example) == set(PERSON)
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", example["date_of_birth"])
        assert re.fullmatch(r"\d{5}", example["zip_code"]) and example["state"] == "CA"
        assert "*" not in "".join(example.values())

    def test_a_yyyymmdd_birth_date_is_refused_here_with_the_field_name(self, voatz):
        resp, client, _ = _call(voatz, {**PERSON, "date_of_birth": "19770314"})
        assert resp.status_code == 400 and resp.json()["field"] == "date_of_birth"
        client.post.assert_not_called()


class TestForwardAndAnswer:
    def test_forwards_the_five_fields_with_the_caller_and_the_service_token(self, voatz, monkeypatch):
        monkeypatch.setenv("DDP_BROKER_API_TOKEN", "service-token-xyz")
        resp, client, factory = _call(voatz)
        (url,), kwargs = client.post.call_args
        assert url == "/api/voter-check/" and kwargs["json"] == PERSON
        assert kwargs["headers"]["X-DDP-Caller"] == voatz["key_id"]
        assert kwargs["headers"]["Authorization"] == "Bearer service-token-xyz"
        assert "?" not in url  # nothing personal travels in a URL
        assert factory.call_args.kwargs["timeout"] == 15.0
        assert resp.json() == {**ANSWER, "precinct": {}, "area": {}, "voter_status": {}} and resp.headers["cache-control"] == "private, no-store"

    def test_only_the_answer_fields_leave(self, voatz):
        extra = {**ANSWER, "precinct": {"id": "7"}, "first_name": "Zxqvfirst", "address": "1 Main St", "party": "x"}
        resp, _, _ = _call(voatz, broker_body=extra)
        assert resp.status_code == 200 and set(resp.json()) == set(ANSWER) | {"precinct", "area", "voter_status"}

    def test_the_precinct_passes_through_unchanged(self, voatz):
        resp, _, _ = _call(voatz, broker_body={**ANSWER, "precinct": {"id": "0042", "name": "WARD 4"}})
        assert resp.json()["precinct"] == {"id": "0042", "name": "WARD 4"}

    def test_the_area_and_voter_status_pass_through_unchanged(self, voatz):
        area, status = {"county": "KING", "ward": "3"}, {"voter": "Active", "registration": "Registered"}
        resp, _, _ = _call(voatz, broker_body={**ANSWER, "area": area, "voter_status": status})
        assert (resp.json()["area"], resp.json()["voter_status"]) == (area, status)

    def test_an_older_broker_without_area_or_status_gives_empty_ones_not_an_error(self, voatz):
        resp, _, _ = _call(voatz, broker_body=ANSWER)
        assert resp.status_code == 200 and (resp.json()["area"], resp.json()["voter_status"]) == ({}, {})

    def test_an_older_broker_without_precinct_gives_an_empty_one_not_an_error(self, voatz):
        resp, _, _ = _call(voatz, broker_body=ANSWER)  # no `precinct` key
        assert resp.status_code == 200 and resp.json()["precinct"] == {}

    def test_an_answer_outside_the_shape_is_a_502(self, voatz):
        resp, _, _ = _call(voatz, broker_body={"on_file": True})
        assert resp.status_code == 502 and not any(s in resp.text for s in SECRETS)

    def test_the_brokers_400_names_a_field_and_nothing_else(self, voatz):
        resp, _, _ = _call(voatz, status=400, broker_body={"detail": "Please check this field.", "field": "date_of_birth", "echo": "Zxqvfirst"})
        assert resp.status_code == 400 and resp.json() == {"detail": "Request not accepted.", "field": "date_of_birth"}
        resp, _, _ = _call(voatz, status=400, broker_body={"field": "Zxqvfirst"})
        assert resp.json()["field"] == "body"

    # (what the broker answered, its Retry-After) -> (what Voatz gets, its Retry-After)
    @pytest.mark.parametrize("status,header,expected,wait", [
        (429, "17", 429, "17"), (429, None, 429, "30"), (429, "0", 429, "1"), (429, "86400", 429, "300"), (429, "soon", 429, "30"),
        (503, "9", 503, "9"), (503, None, 503, "30"),
        (504, None, 504, None), (504, "12", 504, "12"), (500, None, 500, None), (502, None, 502, None),
        (401, None, 503, "30"), (403, None, 503, "30"),
        (404, None, 502, None), (302, None, 502, None),
    ])
    def test_a_broker_failure_keeps_its_code_and_wait_and_is_never_an_answer_of_not_on_file(self, voatz, status, header, expected, wait):
        resp, client, _ = _call(voatz, status=status, broker_body={"detail": "Zxqvfirst", "message": "Zxqvlast"},
                                headers={"Retry-After": header} if header is not None else {})
        assert resp.status_code == expected and "on_file" not in resp.json()
        assert resp.headers.get("Retry-After") == wait
        assert resp.json() == {"detail": "The check could not be made right now."}  # our words, never the broker's or TargetSmart's
        assert client.post.await_count == 1  # no retry
        assert not any(s in resp.text for s in SECRETS)

    @pytest.mark.parametrize("error", [httpx.ConnectError("boom"), httpx.ReadTimeout("slow")])
    def test_an_unreachable_or_slow_broker_is_a_503_with_a_wait(self, voatz, error):
        resp, client, _ = _call(voatz, error=error)
        assert resp.status_code == 503 and "on_file" not in resp.json()
        assert resp.headers["Retry-After"] == "30" and client.post.await_count == 1

    def test_an_answer_outside_the_shape_has_no_retry_after(self, voatz):
        resp, _, _ = _call(voatz, broker_body={"on_file": True})
        assert resp.status_code == 502 and "Retry-After" not in resp.headers


class TestNothingPersonalIsLogged:
    def _scan(self, caplog, voatz, **kwargs):
        caplog.set_level(logging.DEBUG)
        resp, _, _ = _call(voatz, **kwargs)
        text = resp.text + "\n".join(f"{r.getMessage()} {r.exc_text or ''} {r.args}" for r in caplog.records)
        return resp, text

    def test_success_miss_and_failures_log_nothing_personal(self, voatz, caplog):
        for kwargs in ({}, {"broker_body": {**ANSWER, "on_file": False}}, {"status": 503}, {"status": 400, "broker_body": {"field": "state"}},
                       {"error": httpx.ConnectError("could not reach http://x/?first_name=Zxqvfirst&dob=1977-03-14&zip_code=90210")},
                       {"body": {**PERSON, "zip_code": "9021*"}}, {"raw": b"not json Zxqvfirst"}):
            caplog.clear()
            _, text = self._scan(caplog, voatz, **kwargs)
            assert not any(s in text for s in SECRETS), kwargs
