import requests


class WeatherTool:
    GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
    WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
    WEATHER_CODES = {
        0: "Clear sky",
        1: "Mostly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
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
        81: "Moderate rain showers",
        82: "Heavy rain showers",
        95: "Thunderstorm",
        96: "Thunderstorm with light hail",
        99: "Thunderstorm with heavy hail",
    }

    def get_current(self, city: str) -> dict:
        if not city.strip():
            raise ValueError("City name is required.")
        geo = requests.get(
            self.GEO_URL,
            params={"name": city.strip(), "count": 1, "language": "en", "format": "json"},
            timeout=15,
        )
        geo.raise_for_status()
        locations = geo.json().get("results") or []
        if not locations:
            raise LookupError(f"No location found for '{city}'.")
        location = locations[0]
        weather = requests.get(
            self.WEBSITE_URL if hasattr(self, "WEBSITE_URL") else self.WEATHER_URL,
            params={
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "weather_code,wind_speed_10m",
                "timezone": "auto",
            },
            timeout=15,
        )
        weather.raise_for_status()
        current = weather.json()["current"]
        code = int(current.get("weather_code", -1))
        return {
            "city": location["name"],
            "country": location.get("country", ""),
            "temperature_c": current.get("temperature_2m"),
            "feels_like_c": current.get("apparent_temperature"),
            "humidity_percent": current.get("relative_humidity_2m"),
            "wind_kph": current.get("wind_speed_10m"),
            "condition": self.WEATHER_CODES.get(code, "Condition unavailable"),
        }
