"""API-17: a write key restricted to the Brevo webhook path.

The key Brevo will hold is a ddp-api write key with
restrictions.endpoints == ["/broker/api/email/brevo-webhook"]. Its path
restriction is the only thing between Brevo and every other /broker/* route,
and `endpoints` is a path PREFIX match, so "one endpoint" is proved here
instead of assumed.

Paths are exactly what request.url.path gives: the app sets no root_path or
prefix (see app/main.py), so the middleware sees the same path nginx
forwards, trailing slash included. The broker call is patched; no network.
The key value below is a made-up test value.
"""

from unittest.mock import patch

import pytest

from tests.test_endpoint_restrictions import _issue_key, _mock_httpx_client

WEBHOOK = "/broker/api/email/brevo-webhook"


@pytest.fixture
def brevo_key(key_store_with_test_keys, test_client):
    admin_h = {"Authorization": f"Bearer {key_store_with_test_keys['admin']}"}
    key = _issue_key(test_client, admin_h, ["write"], [WEBHOOK])
    return {"Authorization": f"Bearer {key}"}


def _call(test_client, method, path, headers):
    mock_cm, mock_client = _mock_httpx_client()
    with patch("app.routes.broker_proxy.httpx.AsyncClient", return_value=mock_cm):
        resp = test_client.request(method, path, headers=headers, json={} if method == "POST" else None,
                                   follow_redirects=False)
    return resp, mock_client


def test_post_to_webhook_with_trailing_slash_is_accepted(test_client, brevo_key):
    resp, mock_client = _call(test_client, "POST", WEBHOOK + "/", brevo_key)
    assert resp.status_code == 200
    mock_client.request.assert_called_once()
    assert mock_client.request.call_args.kwargs["url"] == "/api/email/brevo-webhook/"


def test_post_to_webhook_without_trailing_slash_is_accepted(test_client, brevo_key):
    resp, _ = _call(test_client, "POST", WEBHOOK, brevo_key)
    assert resp.status_code == 200


@pytest.mark.parametrize("path", [
    "/broker/api/email/brevo-webhookx",
    "/broker/api/email/brevo-webhookx/",
    "/broker/api/email/",
    "/broker/api/email",
    "/broker/api/bills/",
    "/broker/api/email/other-hook/",
    "/broker/",
    "/sync/bills",
])
@pytest.mark.parametrize("method", ["POST", "PUT", "DELETE"])
def test_other_paths_are_refused_with_403(test_client, brevo_key, path, method):
    resp, mock_client = _call(test_client, method, path, brevo_key)
    assert resp.status_code == 403
    mock_client.request.assert_not_called()


@pytest.mark.parametrize("path", [
    "/broker/api/email/brevo-webhookx",
    "/broker/api/email/",
    "/broker/api/bills/",
    "/broker/",
])
def test_get_on_other_paths_is_refused_with_403(test_client, brevo_key, path):
    resp, mock_client = _call(test_client, "GET", path, brevo_key)
    assert resp.status_code == 403
    mock_client.request.assert_not_called()


@pytest.mark.parametrize("path", [WEBHOOK + "/", WEBHOOK])
def test_get_on_the_webhook_path_is_refused_with_403(test_client, brevo_key, path):
    """Write scope only: no read use, even though write normally satisfies read."""
    resp, mock_client = _call(test_client, "GET", path, brevo_key)
    assert resp.status_code == 403
    mock_client.request.assert_not_called()


def test_sub_path_of_the_webhook_also_matches(test_client, brevo_key):
    """DOCUMENTED, NOT EXACT-ONLY: endpoints is a prefix, so a sub-path below the
    webhook passes this gate (the broker has no such route and answers 404).
    Do not rely on this key being limited to one URL; it is limited to one
    prefix."""
    mock_cm, mock_client = _mock_httpx_client(status_code=404, content=b'{"detail": "Not found"}')
    with patch("app.routes.broker_proxy.httpx.AsyncClient", return_value=mock_cm):
        resp = test_client.post(WEBHOOK + "/x", headers=brevo_key, json={})
    assert resp.status_code == 404  # the broker's answer, relayed; not a 401/403 from ddp-api
    mock_client.request.assert_called_once()
    assert mock_client.request.call_args.kwargs["url"] == "/api/email/brevo-webhook/x"


def test_a_read_scoped_key_with_the_same_restriction_can_still_get(key_store_with_test_keys, test_client):
    """The GET refusal is only for a key with no read scope; an explicit read key is unchanged."""
    admin_h = {"Authorization": f"Bearer {key_store_with_test_keys['admin']}"}
    key = _issue_key(test_client, admin_h, ["read"], [WEBHOOK])
    resp, _ = _call(test_client, "GET", WEBHOOK + "/", {"Authorization": f"Bearer {key}"})
    assert resp.status_code == 200


@pytest.mark.parametrize("method", ["GET", "POST"])
def test_bare_broker_is_never_forwarded(test_client, brevo_key, method):
    """"/broker" has no route of its own: the app redirects it to "/broker/", which is refused (403)."""
    mock_cm, mock_client = _mock_httpx_client()
    with patch("app.routes.broker_proxy.httpx.AsyncClient", return_value=mock_cm):
        resp = test_client.request(method, "/broker", headers=brevo_key, follow_redirects=True)
    assert resp.status_code == 403
    mock_client.request.assert_not_called()
