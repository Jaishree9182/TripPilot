
import requests


def get_coordinates(destination):
    url = "https://geocoding-api.open-meteo.com/v1/search"

    try:
        response = requests.get(
            url,
            params={
                "name": f"{destination}, India",
                "count": 10,
                "language": "en",
                "format": "json",
                "countryCode": "IN" 
            },
            timeout=15
        )

        response.raise_for_status()
        results = response.json().get("results", [])

        if not results:
            return None

        return {
            "latitude": results[0]["latitude"],
            "longitude": results[0]["longitude"],
            "name": results[0]["name"]
        }

    except requests.RequestException:
        return None


def get_weather(latitude, longitude, start_date, end_date):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "auto",
        "start_date": start_date,
        "end_date": end_date
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        return {
            "success": True,
            "weather": data.get("daily", {}),
            "message": "Weather forecast retrieved successfully."
        }

    except requests.RequestException as error:
        return {
            "success": False,
            "weather": {},
            "message": f"Weather forecast unavailable: {error}"
        }


def get_weather_for_destination(destination, start_date, end_date):
    coordinates = get_coordinates(destination)

    if not coordinates:
        return {
            "success": False,
            "weather": {},
            "message": f"Could not find location: {destination}"
        }

    result = get_weather(
        coordinates["latitude"],
        coordinates["longitude"],
        start_date,
        end_date
    )

    result["location"] = coordinates["name"]

    return result
