
import os
import requests
from dotenv import load_dotenv

load_dotenv()


def search_travel_options(origin, destination, travel_date):
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        return {
            "success": False,
            "results": [],
            "message": "Travel search is unavailable. TAVILY_API_KEY is not configured."
        }

    query = (
        f"Travel options from {origin} to {destination} "
        f"on {travel_date}. Include bus, train and flight options "
        f"with prices and journey duration."
    )

    try:
        response = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key": api_key,
                "query": query,
                "search_depth": "basic",
                "max_results": 5
            },
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        return {
            "success": True,
            "results": data.get("results", []),
            "message": "Search completed. Verify prices and availability with providers."
        }

    except requests.RequestException as error:
        return {
            "success": False,
            "results": [],
            "message": f"Travel search failed: {error}"
        }


def search_stays(destination, check_in, check_out):
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        return {
            "success": False,
            "results": [],
            "message": "Stay search is unavailable. TAVILY_API_KEY is not configured."
        }

    query = (
        f"Hotels and accommodation in {destination} "
        f"from {check_in} to {check_out}. Include approximate prices."
    )

    try:
        response = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key": api_key,
                "query": query,
                "search_depth": "basic",
                "max_results": 5
            },
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        return {
            "success": True,
            "results": data.get("results", []),
            "message": "Search completed. Verify prices and availability with providers."
        }

    except requests.RequestException as error:
        return {
            "success": False,
            "results": [],
            "message": f"Stay search failed: {error}"
        }
