"""Unit tests for data models."""

import unittest

from openweather_artem38180.models import ForecastData, ForecastItem, WeatherData


class TestModels(unittest.TestCase):
    def test_weather_data_from_api_response(self) -> None:
        payload = {
            "name": "Moscow",
            "sys": {"country": "RU"},
            "main": {"temp": 18.5, "feels_like": 17.2, "humidity": 60, "pressure": 1015},
            "wind": {"speed": 4.2},
            "weather": [{"main": "Clear", "description": "ясно"}],
        }
        weather = WeatherData.from_api_response(payload, units="metric")

        self.assertEqual(weather.city, "Moscow")
        self.assertEqual(weather.country, "RU")
        self.assertEqual(weather.temperature, 18.5)
        self.assertEqual(weather.feels_like, 17.2)
        self.assertEqual(weather.humidity, 60)
        self.assertEqual(weather.pressure, 1015)
        self.assertEqual(weather.wind_speed, 4.2)
        self.assertEqual(weather.description, "ясно")
        self.assertEqual(weather.condition_main, "Clear")
        self.assertEqual(weather.units, "metric")
        self.assertEqual(weather.raw, payload)

    def test_weather_data_missing_fields_defaults(self) -> None:
        weather = WeatherData.from_api_response({})
        self.assertEqual(weather.city, "")
        self.assertEqual(weather.country, "")
        self.assertEqual(weather.temperature, 0.0)
        self.assertEqual(weather.humidity, 0)
        self.assertEqual(weather.description, "")

    def test_forecast_item_and_data_from_api_response(self) -> None:
        payload = {
            "city": {"name": "Saint Petersburg", "country": "RU"},
            "list": [
                {
                    "dt_txt": "2026-12-19 12:00:00",
                    "main": {"temp": -2.0, "feels_like": -6.0, "humidity": 82},
                    "weather": [{"description": "небольшой снег"}],
                    "wind": {"speed": 5.1},
                }
            ],
        }
        forecast = ForecastData.from_api_response(payload, units="metric")
        self.assertEqual(forecast.city, "Saint Petersburg")
        self.assertEqual(forecast.country, "RU")
        self.assertEqual(len(forecast.items), 1)
        self.assertIsInstance(forecast.items[0], ForecastItem)
        self.assertEqual(forecast.items[0].timestamp_txt, "2026-12-19 12:00:00")
        self.assertEqual(forecast.items[0].temperature, -2.0)
        self.assertEqual(forecast.items[0].description, "небольшой снег")

    def test_forecast_item_empty_weather(self) -> None:
        item = ForecastItem.from_api_item({})
        self.assertEqual(item.timestamp_txt, "")
        self.assertEqual(item.description, "")
        self.assertEqual(item.temperature, 0.0)


if __name__ == "__main__":
    unittest.main()
