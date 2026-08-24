import os
import requests
from dotenv import load_dotenv

load_dotenv()


# ============================================================
# OPENWEATHER: VILLAGE -> COORDINATES
# ============================================================

def get_coordinates(village, district, state):
    """
    Convert village + district + state
    into latitude and longitude using OpenWeather.
    """

    api_key = os.getenv(
        "OPENWEATHER_API_KEY"
    )

    if not api_key:
        raise ValueError(
            "OPENWEATHER_API_KEY is not configured."
        )

    url = (
        "https://api.openweathermap.org/"
        "geo/1.0/direct"
    )

    query = (
        f"{village}, {state}, India"
    )

    params = {
        "q": query,
        "limit": 5,
        "appid": api_key
    }

    response = requests.get(
        url,
        params=params,
        timeout=10
    )

    if response.status_code != 200:
        raise ValueError(
            "OpenWeather geocoding failed: "
            f"{response.status_code} - "
            f"{response.text}"
        )

    locations = response.json()

    if not locations:
        raise ValueError(
            f"Location not found: "
            f"{village}, {district}, {state}"
        )

    indian_locations = [
        location
        for location in locations
        if location.get("country") == "IN"
    ]

    if not indian_locations:
        raise ValueError(
            f"No Indian location found for: "
            f"{village}, {state}"
        )

    location = indian_locations[0]

    return {
        "village": village,
        "district": district,
        "state": (
            location.get("state")
            or state
        ),
        "country": location.get(
            "country"
        ),
        "latitude": location.get(
            "lat"
        ),
        "longitude": location.get(
            "lon"
        ),
        "matched_name": location.get(
            "name"
        )
    }


# ============================================================
# NOMINATIM: COORDINATES -> LOCATION
# ============================================================

def get_location_from_coordinates(
    latitude,
    longitude
):
    """
    Convert GPS coordinates into
    village/locality, district and state.

    Uses OpenStreetMap Nominatim.
    """

    url = (
        "https://nominatim.openstreetmap.org/"
        "reverse"
    )

    params = {

        "lat": latitude,

        "lon": longitude,

        "format": "jsonv2",

        "zoom": 18,

        "addressdetails": 1

    }

    headers = {

        "User-Agent":
            "WeatherAI-Agent/1.0"

    }

    response = requests.get(

        url,

        params=params,

        headers=headers,

        timeout=15

    )

    if response.status_code != 200:

        raise ValueError(

            "Nominatim reverse geocoding failed: "

            f"{response.status_code} - "
            f"{response.text}"

        )

    data = response.json()


    address = data.get(
        "address",
        {}
    )


    # --------------------------------------------------------
    # Find village/locality
    # --------------------------------------------------------

    village = (

        address.get("village")

        or address.get("town")

        or address.get("city")

        or address.get("municipality")

        or address.get("suburb")

        or address.get("locality")

        or data.get("name")

        or ""

    )


    # --------------------------------------------------------
    # Find district
    # --------------------------------------------------------

    district = (

        address.get("county")

        or address.get("state_district")

        or address.get("district")

        or ""

    )


    # --------------------------------------------------------
    # Find state
    # --------------------------------------------------------

    state = address.get(
        "state",
        ""
    )


    # --------------------------------------------------------
    # Country
    # --------------------------------------------------------

    country = address.get(
        "country_code",
        ""
    ).upper()


    result = {

        "village": village,

        "district": district,

        "state": state,

        "country": country,

        "latitude": latitude,

        "longitude": longitude

    }


    print(
        "\nNominatim reverse geocoding result:"
    )

    print(
        f"Village: {result['village']}"
    )

    print(
        f"District: {result['district']}"
    )

    print(
        f"State: {result['state']}"
    )

    print(
        f"Country: {result['country']}"
    )

    print(
        f"Latitude: {result['latitude']}"
    )

    print(
        f"Longitude: {result['longitude']}"
    )


    return result