FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOST=0.0.0.0
ENV PORT=8000

WORKDIR /app
COPY weather_app ./weather_app
COPY public ./public

EXPOSE 8000
CMD ["python", "-m", "weather_app.server"]

