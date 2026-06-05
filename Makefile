.PHONY: dev test lint docker-build docker-run

dev:
	python3 -m weather_app.server

test:
	python3 -m unittest discover -s tests

lint:
	python3 -m compileall weather_app tests

docker-build:
	docker build -t copeland-weather .

docker-run:
	docker run --rm --env-file .env -p 8000:8000 -e HOST=0.0.0.0 copeland-weather

