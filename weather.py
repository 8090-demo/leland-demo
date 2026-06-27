"""A simple weather fetcher using the Open-Meteo free API (no key required)."""
# comment here
# new comment at 7:44AM Jun27th
# new comment at 10:05AM
import json
import sys
import urllib.request
import urllib.parse


def geocode(city):
    """Look up latitude/longitude for a city name."""
    params = urllib.parse.urlencode({"name": city, "count": 1, "language": "en"})
    url = f"https://geocoding-api.open-meteo.com/v1/search?{params}"
    with urllib.request.urlopen(url) as resp:
        data = json.loads(resp.read())
    if "results" not in data or not data["results"]:
        return None
    result = data["results"][0]
    return {
        "name": result["name"],
        "country": result.get("country", ""),
        "lat": result["latitude"],
        "lon": result["longitude"],
    }


def get_weather(lat, lon):
    """Fetch current weather for given coordinates."""
    params = urllib.parse.urlencode(
        {
            "latitude": lat,
            "longitude": lon,
            "current_weather": "true",
        }
    )
    url = f"https://api.open-meteo.com/v1/forecast?{params}"
    with urllib.request.urlopen(url) as resp:
        data = json.loads(resp.read())
    return data["current_weather"]


def weather_code_to_description(code):
    """Convert WMO weather code to a human-readable description."""
    descriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Foggy",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }
    return descriptions.get(code, f"Unknown ({code})")


def main():
    """Fetch and display weather for a given city."""
    if len(sys.argv) < 2:
        print("Usage: python weather.py <city>")
        print("Example: python weather.py Paris")
        sys.exit(1)

    city = " ".join(sys.argv[1:])
    location = geocode(city)

    if not location:
        print(f"Could not find city: {city}")
        sys.exit(1)

    weather = get_weather(location["lat"], location["lon"])
    description = weather_code_to_description(weather["weathercode"])

    print(f"\n  Weather for {location['name']}, {location['country']}")
    print(f"  {'─' * 35}")
    print(f"  Condition:   {description}")
    print(f"  Temperature: {weather['temperature']}°C")
    print(f"  Wind speed:  {weather['windspeed']} km/h")
    print()


if __name__ == "__main__":
    main()
