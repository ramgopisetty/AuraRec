"""Location-aware weather & climate context using Open-Meteo (with fast deterministic fallback)."""
from __future__ import annotations

import math
from datetime import datetime, timezone
import httpx

from app.config import get_settings
from app.models import WeatherContext

HUB_CITIES = [
    ("Austin, TX", 30.2672, -97.7431, 14.0),
    ("San Francisco, CA", 37.7749, -122.4194, 12.5),
    ("New York, NY", 40.7128, -74.0060, 4.0),
    ("Miami, FL", 25.7617, -80.1918, 23.5),
    ("Seattle, WA", 47.6062, -122.3321, 7.5),
    ("Chicago, IL", 41.8781, -87.6298, 0.5),
]

WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Light rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Light snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    95: "Thunderstorm",
}


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def nearest_hub_city(lat: float, lon: float) -> tuple[str, float]:
    best_name, best_dist, best_dec_temp = HUB_CITIES[0][0], 1e9, 14.0
    for name, clat, clon, dec_temp in HUB_CITIES:
        d = _haversine_km(lat, lon, clat, clon)
        if d < best_dist:
            best_name, best_dist, best_dec_temp = name, d, dec_temp
    return best_name, best_dec_temp


def _derive_season(lat: float, month: int) -> str:
    if lat >= 0:
        if month in (12, 1, 2):
            return "winter"
        if month in (3, 4, 5):
            return "spring"
        if month in (6, 7, 8):
            return "summer"
        return "fall"
    else:
        if month in (12, 1, 2):
            return "summer"
        if month in (3, 4, 5):
            return "fall"
        if month in (6, 7, 8):
            return "winter"
        return "spring"


def _climate_band_and_cue(temp_c: float, condition: str) -> tuple[str, str]:
    wet = any(w in condition.lower() for w in ("rain", "drizzle", "shower", "snow", "storm"))
    rain_note = " Include a weather-resistant outer layer and closed-toe shoes." if wet else ""
    if temp_c < 7:
        return "cold", f"Insulated wool coats, cashmere knits, warm layering, and comforting hot dishes.{rain_note}"
    if temp_c < 15:
        return "cool", f"Light tailored layers, blazers or knitwear, boots/loafers, and hearty aromatic meals.{rain_note}"
    if temp_c < 22:
        return "mild", f"Versatile transitional fabrics (cotton twill, silk, light denim) and patio-friendly dining.{rain_note}"
    if temp_c < 29:
        return "warm", f"Breathable linen, poplin, airy silhouettes, and vibrant fresh or citrus-forward cuisines.{rain_note}"
    return "hot", f"Ultra-lightweight loose fabrics, moisture-wicking weaves, sun protection, and refreshing cold/light dishes.{rain_note}"


async def get_weather_context(lat: float, lon: float, city_hint: str | None = None) -> WeatherContext:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    season = _derive_season(lat, now.month)
    hub_name, fallback_temp = nearest_hub_city(lat, lon)

    # Adjust fallback by latitude if far from US hubs
    if abs(lat) < 23.5:
        fallback_temp = 27.0
    elif abs(lat) > 55:
        fallback_temp = 2.0

    if settings.enable_live_weather:
        try:
            url = (
                "https://api.open-meteo.com/v1/forecast"
                f"?latitude={lat:.4f}&longitude={lon:.4f}"
                "&current=temperature_2m,relative_humidity_2m,weather_code"
            )
            async with httpx.AsyncClient(timeout=2.5) as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    cur = resp.json().get("current", {})
                    if "temperature_2m" in cur:
                        temp_c = float(cur["temperature_2m"])
                        humidity = int(cur.get("relative_humidity_2m", 55))
                        code = int(cur.get("weather_code", 1))
                        cond = WMO_CODES.get(code, "Partly cloudy")
                        band, cue = _climate_band_and_cue(temp_c, cond)
                        return WeatherContext(
                            source="open_meteo_live",
                            nearest_hub_city=city_hint or hub_name,
                            temperature_c=round(temp_c, 1),
                            temperature_f=round(temp_c * 9 / 5 + 32, 1),
                            condition=cond,
                            season=season,
                            climate_band=band,
                            humidity_pct=humidity,
                            styling_cue=cue,
                        )
        except Exception:
            pass

    cond = "Mild seasonal weather" if fallback_temp >= 15 else "Crisp seasonal air"
    band, cue = _climate_band_and_cue(fallback_temp, cond)
    return WeatherContext(
        source="seasonal_estimate",
        nearest_hub_city=city_hint or hub_name,
        temperature_c=round(fallback_temp, 1),
        temperature_f=round(fallback_temp * 9 / 5 + 32, 1),
        condition=cond,
        season=season,
        climate_band=band,
        humidity_pct=52,
        styling_cue=cue,
    )


# Monthly average daytime temperatures (°C) for hub cities + popular travel destinations
DESTINATION_CATALOG: list[dict] = [
    {"city": "Austin, TX", "lat": 30.2672, "lon": -97.7431, "hub": "Austin, TX", "monthly_c": [12, 15, 19, 23, 27, 31, 33, 33, 29, 24, 17, 13]},
    {"city": "Miami, FL", "lat": 25.7617, "lon": -80.1918, "hub": "Miami, FL", "monthly_c": [23, 24, 25, 27, 29, 31, 31, 32, 31, 29, 26, 24]},
    {"city": "New York, NY", "lat": 40.7128, "lon": -74.0060, "hub": "New York, NY", "monthly_c": [2, 3, 8, 14, 20, 25, 28, 27, 23, 16, 10, 4]},
    {"city": "San Francisco, CA", "lat": 37.7749, "lon": -122.4194, "hub": "San Francisco, CA", "monthly_c": [12, 14, 15, 16, 17, 18, 18, 19, 20, 19, 15, 12]},
    {"city": "Seattle, WA", "lat": 47.6062, "lon": -122.3321, "hub": "Seattle, WA", "monthly_c": [6, 8, 10, 13, 17, 20, 23, 23, 19, 13, 9, 6]},
    {"city": "Chicago, IL", "lat": 41.8781, "lon": -87.6298, "hub": "Chicago, IL", "monthly_c": [-3, -1, 5, 12, 18, 24, 27, 26, 21, 14, 6, 0]},
    {"city": "Los Angeles, CA", "lat": 34.0522, "lon": -118.2437, "hub": "San Francisco, CA", "monthly_c": [18, 18, 19, 20, 21, 23, 26, 27, 26, 23, 20, 18]},
    {"city": "Denver, CO", "lat": 39.7392, "lon": -104.9903, "hub": "Austin, TX", "monthly_c": [3, 5, 10, 14, 20, 26, 30, 29, 24, 16, 9, 3]},
    {"city": "Honolulu, HI", "lat": 21.3069, "lon": -157.8583, "hub": "Miami, FL", "monthly_c": [25, 25, 26, 26, 27, 28, 29, 29, 29, 28, 27, 26]},
    {"city": "London, UK", "lat": 51.5072, "lon": -0.1276, "hub": "Seattle, WA", "monthly_c": [7, 7, 10, 13, 17, 20, 22, 22, 19, 14, 10, 7]},
    {"city": "Paris, France", "lat": 48.8566, "lon": 2.3522, "hub": "New York, NY", "monthly_c": [6, 7, 11, 15, 19, 22, 25, 25, 21, 15, 9, 6]},
    {"city": "Tokyo, Japan", "lat": 35.6762, "lon": 139.6503, "hub": "San Francisco, CA", "monthly_c": [8, 9, 13, 18, 22, 25, 29, 31, 27, 21, 15, 10]},
    {"city": "Hyderabad, India", "lat": 17.3850, "lon": 78.4867, "hub": "Miami, FL", "monthly_c": [26, 29, 33, 36, 38, 33, 29, 28, 29, 29, 27, 25]},
]


async def get_travel_weather_context(
    lat: float,
    lon: float,
    city_hint: str | None = None,
    travel_start_date: str | None = None,
) -> tuple[WeatherContext, str]:
    """Return (WeatherContext, nearest_hub_city) for either current location or a future travel date.

    - No travel date (or today): live Open-Meteo current weather.
    - 1-14 days out: Open-Meteo daily forecast for that date.
    - 15+ days out: accurate seasonal climate projection for that city & travel month.
    """
    hub_name, _ = nearest_hub_city(lat, lon)
    city_clean = (city_hint or hub_name).strip()
    matched = next((d for d in DESTINATION_CATALOG if d["city"].lower() == city_clean.lower()), None)
    if matched:
        hub_name = matched["hub"]

    if not travel_start_date:
        w = await get_weather_context(lat, lon, city_hint=city_clean)
        return w, hub_name

    try:
        target_dt = datetime.strptime(travel_start_date[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        w = await get_weather_context(lat, lon, city_hint=city_clean)
        return w, hub_name

    now = datetime.now(timezone.utc)
    days_ahead = (target_dt.date() - now.date()).days
    season = _derive_season(lat, target_dt.month)

    if days_ahead <= 0:
        w = await get_weather_context(lat, lon, city_hint=city_clean)
        return w, hub_name

    settings = get_settings()
    if settings.enable_live_weather and 1 <= days_ahead <= 14:
        try:
            dstr = target_dt.strftime("%Y-%m-%d")
            url = (
                "https://api.open-meteo.com/v1/forecast"
                f"?latitude={lat:.4f}&longitude={lon:.4f}"
                f"&daily=temperature_2m_max,temperature_2m_min,weather_code"
                f"&start_date={dstr}&end_date={dstr}&timezone=auto"
            )
            async with httpx.AsyncClient(timeout=2.5) as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    daily = resp.json().get("daily", {})
                    tmax = (daily.get("temperature_2m_max") or [None])[0]
                    tmin = (daily.get("temperature_2m_min") or [None])[0]
                    if tmax is not None and tmin is not None:
                        temp_c = (float(tmax) + float(tmin)) / 2.0
                        code = int((daily.get("weather_code") or [1])[0] or 1)
                        cond = f"Forecast: {WMO_CODES.get(code, 'Partly cloudy')}"
                        band, cue = _climate_band_and_cue(temp_c, cond)
                        return WeatherContext(
                            source="open_meteo_forecast",
                            nearest_hub_city=city_clean,
                            temperature_c=round(temp_c, 1),
                            temperature_f=round(temp_c * 9 / 5 + 32, 1),
                            condition=cond,
                            season=season,
                            climate_band=band,
                            humidity_pct=55,
                            styling_cue=cue,
                        ), hub_name
        except Exception:
            pass

    # Seasonal projection for future trip date (month-specific)
    if matched:
        temp_c = float(matched["monthly_c"][target_dt.month - 1])
    else:
        hub_rec = next((d for d in DESTINATION_CATALOG if d["city"] == hub_name), None)
        if abs(lat) < 23.5:
            temp_c = 28.0
        elif hub_rec:
            temp_c = float(hub_rec["monthly_c"][target_dt.month - 1])
        else:
            temp_c = {"winter": 6.0, "spring": 16.0, "summer": 26.0, "fall": 15.0}.get(season, 17.0)

    month_name = target_dt.strftime("%B")
    if "seattle" in city_clean.lower() or "london" in city_clean.lower():
        cond = f"Typical {month_name} light rain & coastal breeze" if season in ("winter", "fall", "spring") else f"Typical {month_name} bright mild sun"
    elif temp_c >= 26:
        cond = f"Typical {month_name} warm sunny skies"
    elif temp_c >= 16:
        cond = f"Typical {month_name} pleasant mild weather"
    elif temp_c >= 7:
        cond = f"Typical {month_name} crisp cool air"
    else:
        cond = f"Typical {month_name} cold winter chill"

    band, cue = _climate_band_and_cue(temp_c, cond)
    return WeatherContext(
        source="seasonal_climate_projection",
        nearest_hub_city=city_clean,
        temperature_c=round(temp_c, 1),
        temperature_f=round(temp_c * 9 / 5 + 32, 1),
        condition=cond,
        season=season,
        climate_band=band,
        humidity_pct=58 if "rain" in cond.lower() or temp_c >= 24 else 48,
        styling_cue=cue,
    ), hub_name
