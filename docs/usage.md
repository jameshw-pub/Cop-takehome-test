# Usage

## Browser

Start the server and open `http://127.0.0.1:8000`.

Use the City, ZIP, or GPS tab. GPS supports manual latitude/longitude entry and browser geolocation.

## API

All responses are JSON.

```sh
curl "http://127.0.0.1:8000/api/weather?lookup=city&city=Austin&country=US"
curl "http://127.0.0.1:8000/api/weather?lookup=zip&zip=78701&country=US"
curl "http://127.0.0.1:8000/api/weather?lookup=coordinates&lat=30.2672&lon=-97.7431"
```

Supported `units` values are `imperial`, `metric`, and `standard`.

