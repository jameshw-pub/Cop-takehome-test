from __future__ import annotations

from urllib.parse import parse_qs

from .errors import WeatherError
from .openweather import OpenWeatherClient


def flatten_query(query: str) -> dict[str, str]:
    parsed = parse_qs(query, keep_blank_values=True)
    return {key: values[-1] for key, values in parsed.items()}


def weather_response(query_params: dict[str, str], client: OpenWeatherClient) -> tuple[int, dict]:
    lookup = query_params.get("lookup", "").strip()
    try:
        weather = client.current_weather(lookup, query_params)
        return 200, {"data": weather}
    except WeatherError as exc:
        return exc.status_code, {"error": exc.message}

