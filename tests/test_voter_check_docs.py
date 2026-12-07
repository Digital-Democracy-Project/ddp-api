"""What the public /docs page tells Voatz about POST /voter-check (API-16), and that the broker's internal route stays hidden."""
import asyncio
import json

import pytest

from app.services import downstream_openapi as dso


@pytest.fixture
def op(test_client):
    spec = test_client.get("/openapi.json").json()
    return spec["paths"]["/voter-check"]["post"]


def test_the_route_is_in_the_public_spec_with_a_tag_entry(test_client):
    spec = test_client.get("/openapi.json").json()
    assert "post" in spec["paths"]["/voter-check"]
    assert "voter-check" in {t["name"] for t in spec["tags"]}
    assert spec["paths"]["/voter-check"]["post"]["tags"] == ["voter-check"]


def test_every_status_code_voatz_can_see_is_documented(op):
    assert {"200", "400", "403", "429", "500", "502", "503"} <= set(op["responses"])


def test_the_200_example_has_the_answer_fields_and_fake_values(op):
    example = op["responses"]["200"]["content"]["application/json"]["example"]
    assert set(example) == {"on_file", "targetsmart_id", "districts", "precinct", "area", "voter_status", "disclaimer"}
    assert "EXAMPLE" in example["targetsmart_id"]
    assert "districts" in op["responses"]["200"]["description"] and "empty when not on file" in op["responses"]["200"]["description"]
    assert "precinct" in op["responses"]["200"]["description"] and "precinct" in op["description"]


def test_the_400_example_names_a_field_never_a_value(op):
    example = op["responses"]["400"]["content"]["application/json"]["example"]
    assert set(example) == {"detail", "field"}


@pytest.mark.parametrize("code,always", [("429", True), ("503", True), ("500", False)])
def test_retry_after_is_documented_as_whole_seconds_1_to_300(op, code, always):
    header = op["responses"][code]["headers"]["Retry-After"]
    assert header["schema"] == {"type": "integer", "minimum": 1, "maximum": 300}
    assert ("Always sent" in header["description"]) is always  # 429 and 503 always carry one; the other 5xx only when given


def test_the_429_says_it_is_not_a_ddp_limit(op):
    assert "DDP itself sets no limit" in op["responses"]["429"]["description"]


def test_a_502_says_report_it_and_has_no_retry_after(op):
    assert "headers" not in op["responses"]["502"]
    assert "Report it to DDP" in op["responses"]["502"]["description"]


def test_the_description_tells_voatz_how_to_use_it(op):
    text = op["description"]
    for needle in ("Voatz only", "restricted to exactly `/voter-check`", "Authorization: Bearer", "Try it out", "call this route directly",
                   "YYYY-MM-DD", "first_name", "last_name", "date_of_birth", "zip_code", "state", "Nothing typed is stored or logged",
                   "never an answer of \"not on file\"", "Fix that field", "Retry-After", "Report it to DDP", "curl -X POST",
                   "Each stays empty"):
        assert needle in text, needle


def test_the_examples_and_curl_use_only_fake_values(op):
    curl = op["description"].split("curl -X POST", 1)[1].split("```", 1)[0]
    assert "EXAMPLE" in curl and "DO-NOT-USE" in curl and "1900-01-01" in curl and "00000" in curl
    assert "YOUR_VOTER_CHECK_KEY" in curl and "Bearer sk" not in curl
    body = op["requestBody"]["content"]["application/json"]["schema"]["example"]
    assert body["first_name"] == "EXAMPLE" and body["last_name"] == "DO-NOT-USE"


def test_try_it_out_is_off_for_it(op):
    assert op.get("x-ddp-write") is True


def test_the_broker_route_is_not_pulled_into_the_public_spec(monkeypatch):
    downstream = {"paths": {"/api/voter-check/": {"post": {"summary": "internal", "operationId": "x"}},
                            "/api/voter-check": {"post": {"summary": "internal", "operationId": "z"}},
                            "/api/flags/": {"post": {"summary": "kept", "operationId": "y"}}}}

    async def fake_fetch(url, cache_key):
        return downstream

    monkeypatch.setattr(dso, "_fetch_spec", fake_fetch)
    base = {"paths": {}, "components": {"schemas": {}}}
    asyncio.run(dso.merge_broker(base, "http://downstream"))
    assert not [p for p in base["paths"] if "voter-check" in p]  # with and without the trailing slash
    assert "/broker/api/flags/" in base["paths"]  # positive control: the merge itself works


def test_no_path_of_the_public_spec_mentions_the_internal_route(test_client):
    paths = test_client.get("/openapi.json").json()["paths"]
    assert not [p for p in paths if "voter-check" in p and p != "/voter-check"]
    assert json.dumps(paths).count("X-DDP-Caller") == 0
