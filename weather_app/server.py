from __future__ import annotations

import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .api import flatten_query, weather_response
from .config import Settings, load_env_file
from .openweather import OpenWeatherClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PUBLIC_DIR = PROJECT_ROOT / "public"


class WeatherRequestHandler(BaseHTTPRequestHandler):
    client: OpenWeatherClient

    def do_GET(self) -> None:
        self._handle_request(send_body=True)

    def do_HEAD(self) -> None:
        self._handle_request(send_body=False)

    def _handle_request(self, *, send_body: bool) -> None:
        parsed = urlparse(self.path)

        if parsed.path == "/healthz":
            self._send_json(200, {"status": "ok"}, send_body=send_body)
            return

        if parsed.path == "/api/weather":
            params = flatten_query(parsed.query)
            status, payload = weather_response(params, self.client)
            self._send_json(status, payload, send_body=send_body)
            return

        self._serve_static(parsed.path, send_body=send_body)

    def log_message(self, format: str, *args: object) -> None:
        return

    def _send_json(self, status: int, payload: dict, *, send_body: bool) -> None:
        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        if send_body:
            self.wfile.write(encoded)

    def _serve_static(self, request_path: str, *, send_body: bool) -> None:
        relative = request_path.lstrip("/") or "index.html"
        candidate = (PUBLIC_DIR / relative).resolve()
        if not str(candidate).startswith(str(PUBLIC_DIR.resolve())) or not candidate.is_file():
            self._send_json(404, {"error": "Not found."}, send_body=send_body)
            return

        content_type = mimetypes.guess_type(candidate.name)[0] or "application/octet-stream"
        content = candidate.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        if send_body:
            self.wfile.write(content)


def build_server(settings: Settings) -> ThreadingHTTPServer:
    client = OpenWeatherClient(settings.api_key, default_units=settings.default_units)
    class ConfiguredWeatherRequestHandler(WeatherRequestHandler):
        pass

    ConfiguredWeatherRequestHandler.client = client
    return ThreadingHTTPServer((settings.host, settings.port), ConfiguredWeatherRequestHandler)


def main() -> None:
    load_env_file()
    settings = Settings()
    server = build_server(settings)
    print(f"Weather app listening on http://{settings.host}:{settings.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
