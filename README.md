# Copeland Weather

A small current-weather application backed by OpenWeatherMap. Users can look up current conditions by city, ZIP code, or GPS coordinates, including browser geolocation.

## Requirements

- Python 3.11+
- OpenWeatherMap API key

No third-party Python packages are required.

## Setup

```sh
cp .env.example .env
python3 -m weather_app.server
```

Open `http://127.0.0.1:8000`.

The provided `.env.example` includes the assignment token. Replace it with your own OpenWeatherMap key when available.

## Commands

```sh
make dev
make test
make lint
make docker-build
```

## API Examples

City:

```sh
curl "http://127.0.0.1:8000/api/weather?lookup=city&city=Chicago&country=US&units=imperial"
```

ZIP code:

```sh
curl "http://127.0.0.1:8000/api/weather?lookup=zip&zip=60601&country=US&units=imperial"
```

Coordinates:

```sh
curl "http://127.0.0.1:8000/api/weather?lookup=coordinates&lat=41.8781&lon=-87.6298&units=imperial"
```

## Design Notes

- The API key stays on the server and is not exposed in browser requests.
- OpenWeatherMap request building and response normalization live in `weather_app/openweather.py`.
- HTTP routing and static file serving live in `weather_app/server.py`.
- Input validation returns JSON errors with appropriate HTTP status codes.
- Tests use fake clients/transports, so they do not depend on OpenWeatherMap availability.

## Private Network Deployment

The `deploy` directory contains a Docker Compose setup that runs the app without publishing its HTTP port. The only public entry point is WireGuard UDP `51820`, and the app is reached through the VPN at `http://172.28.10.10:8000`.

See `deploy/README.md` for setup, VPN client configuration, and access verification.

