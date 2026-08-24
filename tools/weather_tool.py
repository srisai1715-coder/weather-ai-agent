from tools.geocoding import get_coordinates
from tools.weather import get_current_weather
from tools.weather import get_daily_forecast


# ============================================================
# WEATHER BY VILLAGE / DISTRICT / STATE
# ============================================================

def get_weather(village, district, state, date=None):
    """
    Get weather information using:

    Village + District + State

    This is used for normal typed-location weather requests.

    date must be in YYYY-MM-DD format.
    """

    # --------------------------------------------------------
    # 1. Convert location name into coordinates
    # --------------------------------------------------------

    location = get_coordinates(
        village,
        district,
        state
    )

    # --------------------------------------------------------
    # 2. Use coordinates for weather
    # --------------------------------------------------------

    return get_weather_by_coordinates(
        latitude=location["latitude"],
        longitude=location["longitude"],
        date=date,
        location_info={
            "village": location.get(
                "village",
                village
            ),

            "district": location.get(
                "district",
                district
            ),

            "state": location.get(
                "state",
                state
            ),

            "country": location.get(
                "country",
                "IN"
            )
        }
    )


# ============================================================
# WEATHER BY COORDINATES
# ============================================================

def get_weather_by_coordinates(
    latitude,
    longitude,
    date=None,
    location_info=None
):
    """
    Get weather directly using latitude and longitude.

    This function is used by the MAP LOCATION feature.

    The important difference is:

        Map
          ↓
        Latitude + Longitude
          ↓
        Weather API

    No village-name geocoding is required.
    """

    # --------------------------------------------------------
    # 1. Validate coordinates
    # --------------------------------------------------------

    latitude = float(latitude)
    longitude = float(longitude)

    if not -90 <= latitude <= 90:
        raise ValueError(
            "Invalid latitude."
        )

    if not -180 <= longitude <= 180:
        raise ValueError(
            "Invalid longitude."
        )

    # --------------------------------------------------------
    # 2. Get current weather
    # --------------------------------------------------------

    current_weather = get_current_weather(
        latitude,
        longitude
    )

    # --------------------------------------------------------
    # 3. Get daily forecast
    # --------------------------------------------------------

    forecast = get_daily_forecast(
        latitude,
        longitude
    )

    daily_forecast = forecast.get(
        "daily_forecast",
        []
    )

    # --------------------------------------------------------
    # 4. Select requested date
    # --------------------------------------------------------

    if date is None:

        selected_forecast = daily_forecast

    else:

        selected_forecast = [

            day

            for day in daily_forecast

            if day.get("date") == date
        ]

    # --------------------------------------------------------
    # 5. Location information
    # --------------------------------------------------------

    if location_info is None:

        location_info = {}

    location = {

        "village":
            location_info.get(
                "village",
                "Selected Location"
            ),

        "district":
            location_info.get(
                "district",
                ""
            ),

        "state":
            location_info.get(
                "state",
                ""
            ),

        "country":
            location_info.get(
                "country",
                "IN"
            ),

        "latitude":
            latitude,

        "longitude":
            longitude
    }

    # --------------------------------------------------------
    # 6. Requested date not available
    # --------------------------------------------------------

    if date is not None and not selected_forecast:

        available_dates = [

            day.get("date")

            for day in daily_forecast

            if day.get("date")
        ]

        return {

            "location":
                location,

            "requested_date":
                date,

            "available_dates":
                available_dates,

            "error":
                (
                    "Weather forecast is not "
                    "available for the requested date."
                )
        }

    # --------------------------------------------------------
    # 7. Return weather result
    # --------------------------------------------------------

    return {

        "location":
            location,

        "current_weather":
            current_weather,

        "requested_date":
            date,

        "forecast":
            selected_forecast
    }