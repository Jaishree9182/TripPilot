import requests

from services.weather import get_weather, get_coordinates


def test_weather_service_handles_api_failure(monkeypatch):
    def mock_get(*args, **kwargs):
        raise requests.RequestException("Test error")

    monkeypatch.setattr("services.weather.requests.get", mock_get)

    result = get_weather(12.97, 77.59, "2026-12-03", "2026-12-04")

    assert result["success"] is False
    assert result["weather"] == {}


def test_geocoding_handles_unknown_location(monkeypatch):
    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"results": []}

    monkeypatch.setattr(
        "services.weather.requests.get",
        lambda *args, **kwargs: MockResponse()
    )

    result = get_coordinates("UnknownPlace123")

    assert result is None 