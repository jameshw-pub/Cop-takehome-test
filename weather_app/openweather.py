from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .errors import WeatherError

OPENWEATHER_CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
SUPPORTED_UNITS = {"standard": ("K", "m/s"), "metric": ("C", "m/s"), "imperial": ("F", "mph")}

FetchJson = Callable[[str], dict[str, Any]]


def _as_float(value: str | None, field_name: str) -> float:
    if value is None or not str(value).strip():
        raise WeatherError(400, f"{field_name} is required.")
    try:
        return float(value)
    except ValueError as exc:
        raise WeatherError(400, f"{field_name} must be a number.") from exc


def _iso_from_timestamp(timestamp: int | float | None) -> str | None:
    if timestamp is None:
        return None
    return datetime.fromtimestamp(timestamp, UTC).isoformat()


def _clean(value: str | None) -> str:
    return str(value or "").strip()


class OpenWeatherClient:
    def __init__(
        self,
        api_key: str,
        *,
        default_units: str = "imperial",
        base_url: str = OPENWEATHER_CURRENT_URL,
        fetch_json: FetchJson | None = None,
    ) -> None:
        self.api_key = api_key.strip()
        self.default_units = default_units
        self.base_url = base_url
        self.fetch_json = fetch_json or self._fetch_json

    def current_weather(self, lookup: str, params: dict[str, str]) -> dict[str, Any]:
        if not self.api_key:
            raise WeatherError(500, "OPENWEATHER_API_KEY is not configured.")

        units = _clean(params.get("units")) or self.default_units
        if units not in SUPPORTED_UNITS:
            raise WeatherError(400, "units must be one of: imperial, metric, standard.")

        request_params = self._build_query_params(lookup, params)
        request_params["units"] = units
        request_params["appid"] = self.api_key

        url = f"{self.base_url}?{urlencode(request_params)}"
        payload = self.fetch_json(url)
        return normalize_current_weather(payload, units)

    def _build_query_params(self, lookup: str, params: dict[str, str]) -> dict[str, str]:
        if lookup == "city":
            city = _clean(params.get("city"))
            if not city:
                raise WeatherError(400, "city is required.")
            country = _clean(params.get("country"))
            return {"q": f"{city},{country}" if country else city}

        if lookup == "zip":
            postal_code = _clean(params.get("zip"))
            if not postal_code:
                raise WeatherError(400, "zip is required.")
            country = _clean(params.get("country")) or "US"
            return {"zip": f"{postal_code},{country}"}

        if lookup == "coordinates":
            lat = _as_float(params.get("lat"), "lat")
            lon = _as_float(params.get("lon"), "lon")
            if not -90 <= lat <= 90:
                raise WeatherError(400, "lat must be between -90 and 90.")
            if not -180 <= lon <= 180:
                raise WeatherError(400, "lon must be between -180 and 180.")
            return {"lat": f"{lat:.6f}", "lon": f"{lon:.6f}"}

        raise WeatherError(400, "lookup must be one of: city, zip, coordinates.")

    def _fetch_json(self, url: str) -> dict[str, Any]:
        request = Request(url, headers={"User-Agent": "copeland-weather/1.0"})
        try:
            with urlopen(request, timeout=10) as response:
                body = response.read().decode("utf-8")
        except HTTPError as exc:
            message = "OpenWeatherMap request failed."
            try:
                payload = json.loads(exc.read().decode("utf-8"))
                message = payload.get("message", message)
            except (json.JSONDecodeError, UnicodeDecodeError):
                pass
            raise WeatherError(exc.code, str(message).capitalize()) from exc
        except (TimeoutError, URLError) as exc:
            raise WeatherError(502, "Unable to reach OpenWeatherMap.") from exc

        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            raise WeatherError(502, "OpenWeatherMap returned an invalid response.") from exc


def normalize_current_weather(payload: dict[str, Any], units: str) -> dict[str, Any]:
    temperature_unit, wind_unit = SUPPORTED_UNITS[units]
    main = payload.get("main") or {}
    wind = payload.get("wind") or {}
    clouds = payload.get("clouds") or {}
    sys = payload.get("sys") or {}
    coord = payload.get("coord") or {}
    weather_items = payload.get("weather") or []
    weather = weather_items[0] if weather_items else {}

    return {
        "location": {
            "name": payload.get("name") or "Unknown location",
            "country": sys.get("country"),
            "coordinates": {"lat": coord.get("lat"), "lon": coord.get("lon")},
            "timezoneOffsetSeconds": payload.get("timezone"),
        },
        "observedAt": _iso_from_timestamp(payload.get("dt")),
        "conditions": {
            "summary": weather.get("main"),
            "description": weather.get("description"),
            "icon": weather.get("icon"),
            "visibilityMeters": payload.get("visibility"),
            "cloudCoverPercent": clouds.get("all"),
        },
        "temperature": {
            "current": main.get("temp"),
            "feelsLike": main.get("feels_like"),
            "min": main.get("temp_min"),
            "max": main.get("temp_max"),
            "unit": temperature_unit,
        },
        "atmosphere": {
            "humidityPercent": main.get("humidity"),
            "pressureHpa": main.get("pressure"),
        },
        "wind": {
            "speed": wind.get("speed"),
            "degrees": wind.get("deg"),
            "gust": wind.get("gust"),
            "unit": wind_unit,
        },
        "sun": {
            "sunrise": _iso_from_timestamp(sys.get("sunrise")),
            "sunset": _iso_from_timestamp(sys.get("sunset")),
        },
        "source": "OpenWeatherMap",
    }

