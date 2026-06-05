const form = document.querySelector("#weather-form");
const tabs = Array.from(document.querySelectorAll(".tab"));
const panels = Array.from(document.querySelectorAll("[data-panel]"));
const units = document.querySelector("#units");
const statusBox = document.querySelector("#status");
const emptyState = document.querySelector("#empty-state");
const result = document.querySelector("#weather-result");
const useLocation = document.querySelector("#use-location");

let mode = "city";

function setMode(nextMode) {
  mode = nextMode;
  tabs.forEach((tab) => {
    const isActive = tab.dataset.mode === nextMode;
    tab.classList.toggle("is-active", isActive);
    tab.setAttribute("aria-selected", String(isActive));
  });
  panels.forEach((panel) => {
    panel.classList.toggle("is-active", panel.dataset.panel === nextMode);
  });
}

function setStatus(message, type = "info") {
  statusBox.textContent = message;
  statusBox.className = `status ${type === "error" ? "error" : ""}`;
  statusBox.hidden = false;
  result.hidden = true;
  emptyState.hidden = true;
}

function clearStatus() {
  statusBox.hidden = true;
  statusBox.textContent = "";
}

function readParams() {
  const params = new URLSearchParams({ lookup: mode, units: units.value });

  if (mode === "city") {
    params.set("city", document.querySelector("#city").value.trim());
    const country = document.querySelector("#city-country").value.trim();
    if (country) params.set("country", country);
  }

  if (mode === "zip") {
    params.set("zip", document.querySelector("#zip").value.trim());
    const country = document.querySelector("#zip-country").value.trim();
    if (country) params.set("country", country);
  }

  if (mode === "coordinates") {
    params.set("lat", document.querySelector("#lat").value.trim());
    params.set("lon", document.querySelector("#lon").value.trim());
  }

  return params;
}

function formatNumber(value, digits = 0) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return "Unavailable";
  return Number(value).toLocaleString(undefined, { maximumFractionDigits: digits });
}

function formatDate(value) {
  if (!value) return "Unavailable";
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function metric(label, value) {
  const item = document.createElement("div");
  item.className = "metric";
  item.innerHTML = `<span></span><strong></strong>`;
  item.querySelector("span").textContent = label;
  item.querySelector("strong").textContent = value;
  return item;
}

function renderWeather(data) {
  clearStatus();
  emptyState.hidden = true;
  result.hidden = false;
  result.replaceChildren();

  const location = data.location || {};
  const country = location.country ? `, ${location.country}` : "";
  const temperature = data.temperature || {};
  const conditions = data.conditions || {};
  const atmosphere = data.atmosphere || {};
  const wind = data.wind || {};
  const sun = data.sun || {};
  const coordinates = location.coordinates || {};
  const iconUrl = conditions.icon
    ? `https://openweathermap.org/img/wn/${conditions.icon}@2x.png`
    : "";

  const header = document.createElement("div");
  header.className = "result-header";
  header.innerHTML = `
    <div>
      <h2 class="location-name"></h2>
      <p class="observed"></p>
    </div>
  `;
  header.querySelector(".location-name").textContent = `${location.name || "Unknown location"}${country}`;
  header.querySelector(".observed").textContent = `Observed ${formatDate(data.observedAt)}`;

  if (iconUrl) {
    const image = document.createElement("img");
    image.className = "condition-icon";
    image.alt = conditions.summary || "Weather icon";
    image.src = iconUrl;
    header.append(image);
  }

  const temperatureRow = document.createElement("div");
  temperatureRow.className = "temperature-row";
  temperatureRow.innerHTML = `<div class="temperature"></div><div class="condition-copy"></div>`;
  temperatureRow.querySelector(".temperature").textContent =
    `${formatNumber(temperature.current)}°${temperature.unit || ""}`;
  temperatureRow.querySelector(".condition-copy").textContent =
    conditions.description || conditions.summary || "Current conditions";

  const metrics = document.createElement("div");
  metrics.className = "metrics";
  metrics.append(
    metric("Feels like", `${formatNumber(temperature.feelsLike)}°${temperature.unit || ""}`),
    metric("Humidity", `${formatNumber(atmosphere.humidityPercent)}%`),
    metric("Wind", `${formatNumber(wind.speed, 1)} ${wind.unit || ""}`),
    metric("Pressure", `${formatNumber(atmosphere.pressureHpa)} hPa`),
    metric("Cloud cover", `${formatNumber(conditions.cloudCoverPercent)}%`),
    metric("Visibility", `${formatNumber((conditions.visibilityMeters || 0) / 1000, 1)} km`),
    metric("Sunrise", formatDate(sun.sunrise)),
    metric("Sunset", formatDate(sun.sunset)),
    metric("Coordinates", `${formatNumber(coordinates.lat, 3)}, ${formatNumber(coordinates.lon, 3)}`)
  );

  const source = document.createElement("div");
  source.className = "source-row";
  source.innerHTML = "<span></span><span></span>";
  source.children[0].textContent = `Source: ${data.source || "OpenWeatherMap"}`;
  source.children[1].textContent = `Wind direction: ${formatNumber(wind.degrees)}°`;

  result.append(header, temperatureRow, metrics, source);
}

async function fetchWeather() {
  setStatus("Loading current conditions...");
  const params = readParams();
  const response = await fetch(`/api/weather?${params.toString()}`);
  const payload = await response.json();

  if (!response.ok) {
    throw new Error(payload.error || "Weather lookup failed.");
  }

  renderWeather(payload.data);
}

tabs.forEach((tab) => {
  tab.addEventListener("click", () => setMode(tab.dataset.mode));
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await fetchWeather();
  } catch (error) {
    setStatus(error.message, "error");
  }
});

useLocation.addEventListener("click", () => {
  if (!navigator.geolocation) {
    setStatus("Geolocation is not available in this browser.", "error");
    return;
  }

  setStatus("Reading current location...");
  navigator.geolocation.getCurrentPosition(
    async (position) => {
      document.querySelector("#lat").value = position.coords.latitude.toFixed(6);
      document.querySelector("#lon").value = position.coords.longitude.toFixed(6);
      try {
        await fetchWeather();
      } catch (error) {
        setStatus(error.message, "error");
      }
    },
    () => setStatus("Location permission was not granted.", "error"),
    { enableHighAccuracy: true, timeout: 10000 }
  );
});

