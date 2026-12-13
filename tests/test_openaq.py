import pytest
import requests

from app.services.openaq_client import OpenAQClient, OpenAQError


class FakeResponse:
    def __init__(self, status_code=200, payload=None, json_error=False):
        self.status_code = status_code
        self._payload = payload
        self._json_error = json_error

    def json(self):
        if self._json_error:
            raise ValueError("not json")
        return self._payload


class FakeSession:
    def __init__(self, response=None, exception=None):
        self.response = response
        self.exception = exception
        self.last_request = None

    def get(self, url, **kwargs):
        self.last_request = (url, kwargs)
        if self.exception:
            raise self.exception
        return self.response


def test_openaq_disabled_without_key():
    client = OpenAQClient(api_key="", session=FakeSession())

    assert client.is_configured() is False
    assert "devre dışı" in client.status()

    with pytest.raises(OpenAQError, match="anahtarı"):
        client.get_locations()


def test_openaq_sends_api_key_and_parses_json():
    session = FakeSession(FakeResponse(payload={"results": [{"id": 1}]}))
    client = OpenAQClient(api_key="test-only-key", session=session, timeout=3)

    payload = client.get_location(1)

    assert payload["results"] == [{"id": 1}]
    url, kwargs = session.last_request
    assert url.endswith("/locations/1")
    assert kwargs["headers"]["X-API-Key"] == "test-only-key"
    assert kwargs["timeout"] == 3


def test_openaq_timeout_is_safe():
    session = FakeSession(exception=requests.Timeout())
    client = OpenAQClient(api_key="test-only-key", session=session)

    with pytest.raises(OpenAQError, match="zaman aşımına"):
        client.get_locations()


@pytest.mark.parametrize(
    ("status_code", "message"),
    [
        (429, "hız sınırına"),
        (401, "reddedildi"),
        (500, "başarısız"),
    ],
)
def test_openaq_http_errors(status_code, message):
    client = OpenAQClient(
        api_key="test-only-key",
        session=FakeSession(FakeResponse(status_code=status_code, payload={"error": "hidden"})),
    )

    with pytest.raises(OpenAQError, match=message):
        client.get_locations()


def test_openaq_invalid_json():
    client = OpenAQClient(
        api_key="test-only-key",
        session=FakeSession(FakeResponse(payload=None, json_error=True)),
    )

    with pytest.raises(OpenAQError, match="geçerli JSON"):
        client.get_locations()
