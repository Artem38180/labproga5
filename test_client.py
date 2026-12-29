"""Unit tests for OpenWeatherClient (fully mocked, no network access required)."""

import io
import json
import unittest
from email.message import Message
from typing import Any, Dict, List
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

from openweather_artem38180 import (
    APIKeyError,
    APIResponseError,
    CityNotFoundError,
    OpenWeatherClient,
    RateLimitError,
    __version__,
)


def _make_http_error(code: int, body: str = "", reason: str = "Error") -> HTTPError:
    return HTTPError(
        url="https://api.openweathermap.org/data/2.5/weather",
        code=code,
        msg=reason,
        hdrs=Message(),
        fp=io.BytesIO(body.encode("utf-8")),
    )


class TestOpenWeatherClient(unittest.TestCase):
    def test_version_is_defined(self) -> None:
        self.assertTrue(bool(__version__))

    def test_init_validation(self) -> None:
        with self.assertRaises(APIKeyError):
            OpenWeatherClient("")
        with self.assertRaises(APIKeyError):
            OpenWeatherClient("   ")
        with self.assertRaises(ValueError):
            OpenWeatherClient("key", units="invalid")
        with self.assertRaises(ValueError):
            OpenWeatherClient("key", timeout=0)

    def test_get_current_weather_with_injected_http(self) -> None:
        captured: List[str] = []

        def fake_get(url: str, timeout: float) -> Dict[str, Any]:
            captured.append(url)
            self.assertEqual(timeout, 5.0)
            return {
                "name": "Moscow",
                "sys": {"country": "RU"},
                "main": {"temp": 10.0, "feels_like": 8.0, "humidity": 70, "pressure": 1010},
                "wind": {"speed": 3.0},
                "weather": [{"main": "Clouds", "description": "облачно"}],
            }

        client = OpenWeatherClient(
            "secret-key",
            units="metric",
            lang="ru",
            timeout=5.0,
            http_get=fake_get,
        )
        result = client.get_current_weather("Moscow")

        self.assertEqual(result.city, "Moscow")
        self.assertEqual(result.temperature, 10.0)
        self.assertIn("q=Moscow", captured[0])
        self.assertIn("appid=secret-key", captured[0])
        self.assertIn("units=metric", captured[0])
        self.assertIn("lang=ru", captured[0])

    def test_get_current_weather_empty_city(self) -> None:
        client = OpenWeatherClient("secret-key")
        with self.assertRaises(ValueError):
            client.get_current_weather("  ")

    def test_get_weather_by_coords(self) -> None:
        captured: List[str] = []

        def fake_get(url: str, timeout: float) -> Dict[str, Any]:
            captured.append(url)
            return {"name": "Kazan", "main": {"temp": 5.0}}

        client = OpenWeatherClient("key", http_get=fake_get)
        data = client.get_weather_by_coords(55.79, 49.12)
        self.assertEqual(data.city, "Kazan")
        self.assertIn("lat=55.79", captured[0])
        self.assertIn("lon=49.12", captured[0])

        with self.assertRaises(ValueError):
            client.get_weather_by_coords(95.0, 49.12)
        with self.assertRaises(ValueError):
            client.get_weather_by_coords(55.0, 200.0)

    def test_get_forecast(self) -> None:
        captured: List[str] = []

        def fake_get(url: str, timeout: float) -> Dict[str, Any]:
            captured.append(url)
            return {
                "city": {"name": "Sochi", "country": "RU"},
                "list": [
                    {
                        "dt_txt": "2026-12-19 15:00:00",
                        "main": {"temp": 14.0, "feels_like": 13.0, "humidity": 65},
                        "weather": [{"description": "ясно"}],
                        "wind": {"speed": 2.0},
                    }
                ],
            }

        client = OpenWeatherClient("key", http_get=fake_get)
        forecast = client.get_forecast("Sochi", count=3)
        self.assertEqual(forecast.city, "Sochi")
        self.assertEqual(len(forecast.items), 1)
        self.assertIn("cnt=3", captured[0])

        forecast_all = client.get_forecast("Sochi")
        self.assertEqual(forecast_all.city, "Sochi")
        self.assertNotIn("cnt=", captured[1])

        with self.assertRaises(ValueError):
            client.get_forecast("")
        with self.assertRaises(ValueError):
            client.get_forecast("Sochi", count=0)

    def test_default_http_get_success(self) -> None:
        payload = {"name": "Omsk", "main": {"temp": -5.0}}
        fake_response = MagicMock()
        fake_response.read.return_value = json.dumps(payload).encode("utf-8")
        fake_response.__enter__.return_value = fake_response
        fake_response.__exit__.return_value = False

        client = OpenWeatherClient("key")
        with patch("openweather_artem38180.client.urlopen", return_value=fake_response):
            result = client.get_current_weather("Omsk")
        self.assertEqual(result.city, "Omsk")
        self.assertEqual(result.temperature, -5.0)

    def test_default_http_get_error_mapping(self) -> None:
        client = OpenWeatherClient("key")

        cases = [
            (401, '{"message": "Invalid API key"}', APIKeyError),
            (404, '{"message": "city not found"}', CityNotFoundError),
            (429, '{"message": "rate limit"}', RateLimitError),
            (500, '{"message": "server error"}', APIResponseError),
        ]
        for code, body, expected_exc in cases:
            with patch(
                "openweather_artem38180.client.urlopen",
                side_effect=_make_http_error(code, body=body),
            ):
                with self.assertRaises(expected_exc):
                    client.get_current_weather("Nowhere")

    def test_default_http_get_non_json_error_body(self) -> None:
        client = OpenWeatherClient("key")
        with patch(
            "openweather_artem38180.client.urlopen",
            side_effect=_make_http_error(502, body="bad gateway", reason="Bad Gateway"),
        ):
            with self.assertRaises(APIResponseError) as ctx:
                client.get_current_weather("Nowhere")
        self.assertEqual(ctx.exception.status_code, 502)

    def test_default_http_get_network_error(self) -> None:
        client = OpenWeatherClient("key")
        with patch(
            "openweather_artem38180.client.urlopen",
            side_effect=URLError("connection refused"),
        ):
            with self.assertRaises(APIResponseError):
                client.get_current_weather("Moscow")

    def test_default_http_get_invalid_json(self) -> None:
        fake_response = MagicMock()
        fake_response.read.return_value = b"{not-json"
        fake_response.__enter__.return_value = fake_response
        fake_response.__exit__.return_value = False

        client = OpenWeatherClient("key")
        with patch("openweather_artem38180.client.urlopen", return_value=fake_response):
            with self.assertRaises(APIResponseError):
                client.get_current_weather("Moscow")

    def test_default_http_get_non_dict_json(self) -> None:
        fake_response = MagicMock()
        fake_response.read.return_value = b"[1, 2, 3]"
        fake_response.__enter__.return_value = fake_response
        fake_response.__exit__.return_value = False

        client = OpenWeatherClient("key")
        with patch("openweather_artem38180.client.urlopen", return_value=fake_response):
            with self.assertRaises(APIResponseError):
                client.get_current_weather("Moscow")


if __name__ == "__main__":
    unittest.main()
