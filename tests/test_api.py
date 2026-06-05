from __future__ import annotations

import unittest

from weather_app.api import flatten_query, weather_response
from weather_app.errors import WeatherError


class FakeClient:
    def __init__(self, should_fail: bool = False) -> None:
        self.should_fail = should_fail
        self.calls: list[tuple[str, dict[str, str]]] = []

    def current_weather(self, lookup: str, params: dict[str, str]) -> dict:
        self.calls.append((lookup, params))
        if self.should_fail:
            raise WeatherError(404, "City not found.")
        return {"location": {"name": "Chicago"}}


class ApiTest(unittest.TestCase):
    def test_flatten_query_uses_last_value(self) -> None:
        params = flatten_query("lookup=city&city=Austin&city=Chicago")
        self.assertEqual(params["city"], "Chicago")

    def test_weather_response_success(self) -> None:
        client = FakeClient()
        status, payload = weather_response({"lookup": "city", "city": "Chicago"}, client)

        self.assertEqual(status, 200)
        self.assertEqual(payload["data"]["location"]["name"], "Chicago")
        self.assertEqual(client.calls[0][0], "city")

    def test_weather_response_error(self) -> None:
        status, payload = weather_response({"lookup": "city", "city": "Missing"}, FakeClient(True))

        self.assertEqual(status, 404)
        self.assertEqual(payload["error"], "City not found.")


if __name__ == "__main__":
    unittest.main()

