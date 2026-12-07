"""Tests for POST /voter-check (API-16): Voatz-only key, strict body, wildcard refusal, per-key limits, forward to the broker,
and nothing personal in any response, log line or the call sent on."""

import logging
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from app.services import voter_check_limits as limits

# Distinctive values so a leak anywhere is found by a plain substring search.
PERSON = {"first_name": "Zxqvfirst", "last_name": "Zxqvlast", "date_of_birth": "1977-03-14", "zip_code": "90210", "state": "CA"}
SECRETS = ("Zxqvfirst", "Zxqvlast", "1977-03-14", "90210")
ANSWER = {"on_file": True, "targetsmart_id": "TS-123", "districts": {}, "disclaimer": "Ask the state election authority."}


@pytest.fixture(autouse=True)
def _fresh_limits():
    limits.reset()
    yield
    limits.reset()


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


def _broker(status=200, body=None, error=None):
    reply = MagicMock()
    reply.status_code = status
    reply.json = MagicMock(return_value=ANSWER if body is None else body)
    client = MagicMock()
    client.post = AsyncMock(side_effect=error) if error else AsyncMock(return_value=reply)
    cm = MagicMock()
    cm.__aenter__ = AsyncMock(return_value=client)
    cm.__aexit__ = AsyncMock(return_value=False)
    return cm, client


def _call(voatz, body=None, status=200, broker_body=None, error=None, raw=None):
    cm, client = _broker(status, broker_body, error)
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
        assert _call(voatz)[0].status_code == 200  # and the refusal used no allowance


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
        assert resp.json() == ANSWER and resp.headers["cache-control"] == "private, no-store"

    def test_only_the_four_answer_fields_leave(self, voatz):
        extra = {**ANSWER, "first_name": "Zxqvfirst", "address": "1 Main St", "party": "x"}
        resp, _, _ = _call(voatz, broker_body=extra)
        assert resp.status_code == 200 and set(resp.json()) == set(ANSWER)

    def test_an_answer_outside_the_shape_is_a_502(self, voatz):
        resp, _, _ = _call(voatz, broker_body={"on_file": True})
        assert resp.status_code == 502 and not any(s in resp.text for s in SECRETS)

    def test_the_brokers_400_names_a_field_and_nothing_else(self, voatz):
        resp, _, _ = _call(voatz, status=400, broker_body={"detail": "Please check this field.", "field": "date_of_birth", "echo": "Zxqvfirst"})
        assert resp.status_code == 400 and resp.json() == {"detail": "Request not accepted.", "field": "date_of_birth"}
        resp, _, _ = _call(voatz, status=400, broker_body={"field": "Zxqvfirst"})
        assert resp.json()["field"] == "body"

    @pytest.mark.parametrize("status,expected", [(503, 503), (502, 503), (504, 503), (500, 502), (401, 502)])
    def test_a_broker_failure_is_never_an_answer_of_not_on_file(self, voatz, status, expected):
        resp, _, _ = _call(voatz, status=status, broker_body={"detail": "x"})
        assert resp.status_code == expected and "on_file" not in resp.json()

    def test_an_unreachable_broker_is_a_503(self, voatz):
        resp, _, _ = _call(voatz, error=httpx.ConnectError("boom"))
        assert resp.status_code == 503 and "on_file" not in resp.json()


class TestLimits:
    def test_the_per_minute_limit_answers_429_with_retry_after(self, voatz):
        for _ in range(limits.PER_MINUTE):
            assert _call(voatz)[0].status_code == 200
        resp, client, _ = _call(voatz)
        assert resp.status_code == 429 and int(resp.headers["retry-after"]) >= 1
        client.post.assert_not_called()

    def test_a_bad_request_does_not_use_the_allowance(self, voatz):
        for _ in range(limits.PER_MINUTE + 5):
            assert _call(voatz, {**PERSON, "state": "C*"})[0].status_code == 400
        assert _call(voatz)[0].status_code == 200

    def test_a_call_that_could_not_be_checked_is_given_back(self, voatz):
        for _ in range(limits.PER_MINUTE + 5):
            assert _call(voatz, status=503)[0].status_code == 503
        assert _call(voatz)[0].status_code == 200

    def test_a_call_that_could_not_reach_the_broker_is_given_back(self, voatz):
        for _ in range(limits.PER_MINUTE + 5):
            assert _call(voatz, error=httpx.ConnectError("boom"))[0].status_code == 503
        assert _call(voatz)[0].status_code == 200

    def test_limits_are_per_key(self, voatz):
        for _ in range(limits.PER_MINUTE):
            _call(voatz)
        key, _ = _issue_key(voatz["client"], voatz["admin"], ["write"], ["/voter-check"])
        other = {**voatz, "headers": {"Authorization": f"Bearer {key}"}}
        assert _call(other)[0].status_code == 200

    def test_the_daily_limit_and_the_window_roll(self):
        for i in range(limits.PER_DAY):
            limits.reserve("k", now=1000.0 + i * 61)  # one a minute-ish: the per-minute limit never trips
        with pytest.raises(limits.LimitExceeded) as caught:
            limits.reserve("k", now=1000.0 + limits.PER_DAY * 61 - 1)
        assert caught.value.retry_after >= 1
        limits.reserve("k", now=1000.0 + 86400 + 61 * limits.PER_DAY)  # a day later it is open again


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
