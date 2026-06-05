from __future__ import annotations

import unittest
from urllib.parse import parse_qs, urlparse

from weather_app.errors import WeatherError
from weather_app.openweather import OpenWeatherClient, normalize_current_weather


SAMPLE_RESPONSE = {
    "coord": {"lon": -87.6298, "lat": 41.8781},
    "weather": [{"main": "Clouds", "description": "overcast clouds", "icon": "04d"}],
    "main": {
        "temp": 72.4,
        "feels_like": 70.8,
        "temp_min": 70.0,
        "temp_max": 75.0,
        "pressure": 1012,
        "humidity": 66,
    },
    "visibility": 10000,
    "wind": {"speed": 8.1, "deg": 210},
    "clouds": {"all": 90},
    "dt": 1715702400,
    "sys": {"country": "US", "sunrise": 1715681000, "sunset": 1715730000},
    "timezone": -18000,
    "name": "Chicago",
}


class OpenWeatherClientTest(unittest.TestCase):
    def test_city_lookup_builds_expected_query(self) -> None:
        seen_urls: list[str] = []

        def fake_fetch(url: str) -> dict:
            seen_urls.append(url)
            return SAMPLE_RESPONSE

        client = OpenWeatherClient("test-key", fetch_json=fake_fetch)
        response = client.current_weather("city", {"city": "Chicago", "country": "US"})

        query = parse_qs(urlparse(seen_urls[0]).query)
        self.assertEqual(query["q"], ["Chicago,US"])
        self.assertEqual(query["appid"], ["test-key"])
        self.assertEqual(query["units"], ["imperial"])
        self.assertEqual(response["location"]["name"], "Chicago")

    def test_zip_lookup_defaults_to_us_country(self) -> None:
        seen_urls: list[str] = []
        client = OpenWeatherClient("test-key", fetch_json=lambda url: seen_urls.append(url) or SAMPLE_RESPONSE)

        client.current_weather("zip", {"zip": "60601"})

        query = parse_qs(urlparse(seen_urls[0]).query)
        self.assertEqual(query["zip"], ["60601,US"])

    def test_coordinate_lookup_validates_ranges(self) -> None:
        client = OpenWeatherClient("test-key", fetch_json=lambda _: SAMPLE_RESPONSE)

        with self.assertRaises(WeatherError) as context:
            client.current_weather("coordinates", {"lat": "91", "lon": "-87"})

        self.assertEqual(context.exception.status_code, 400)
        self.assertIn("lat", context.exception.message)

    def test_invalid_units_are_rejected(self) -> None:
        client = OpenWeatherClient("test-key", fetch_json=lambda _: SAMPLE_RESPONSE)

        with self.assertRaises(WeatherError) as context:
            client.current_weather("city", {"city": "Chicago", "units": "kelvinish"})

        self.assertEqual(context.exception.status_code, 400)

    def test_normalize_current_weather_shapes_payload(self) -> None:
        normalized = normalize_current_weather(SAMPLE_RESPONSE, "imperial")

        self.assertEqual(normalized["temperature"]["unit"], "F")
        self.assertEqual(normalized["wind"]["unit"], "mph")
        self.assertEqual(normalized["conditions"]["summary"], "Clouds")
        self.assertEqual(normalized["source"], "OpenWeatherMap")


if __name__ == "__main__":
    unittest.main()

