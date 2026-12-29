"""Unit tests for utility helpers."""

import unittest

from openweather_artem38180.models import WeatherData
from openweather_artem38180.utils import (
    celsius_to_fahrenheit,
    fahrenheit_to_celsius,
    format_weather_summary,
    kelvin_to_celsius,
)


class TestUtils(unittest.TestCase):
    def test_kelvin_to_celsius(self) -> None:
        self.assertEqual(kelvin_to_celsius(273.15), 0.0)
        self.assertEqual(kelvin_to_celsius(300.0), 26.85)

    def test_celsius_to_fahrenheit(self) -> None:
        self.assertEqual(celsius_to_fahrenheit(0.0), 32.0)
        self.assertEqual(celsius_to_fahrenheit(100.0), 212.0)

    def test_fahrenheit_to_celsius(self) -> None:
        self.assertEqual(fahrenheit_to_celsius(32.0), 0.0)
        self.assertEqual(fahrenheit_to_celsius(212.0), 100.0)

    def test_format_weather_summary_with_country(self) -> None:
        weather = WeatherData(
            city="Moscow",
            country="RU",
            temperature=20.0,
            feels_like=19.0,
            humidity=55,
            pressure=1012,
            wind_speed=3.5,
            description="ясно",
            condition_main="Clear",
            units="metric",
        )
        summary = format_weather_summary(weather)
        self.assertIn("Moscow, RU: 20.0°C", summary)
        self.assertIn("влажность 55%", summary)
        self.assertIn("3.5 м/с", summary)

    def test_format_weather_summary_without_country_imperial(self) -> None:
        weather = WeatherData(
            city="Boston",
            country="",
            temperature=68.0,
            feels_like=67.0,
            humidity=50,
            pressure=1016,
            wind_speed=7.0,
            description="sunny",
            condition_main="Clear",
            units="imperial",
        )
        summary = format_weather_summary(weather)
        self.assertTrue(summary.startswith("Boston: 68.0°F"))
        self.assertIn("7.0 миль/ч", summary)


if __name__ == "__main__":
    unittest.main()
