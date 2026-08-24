import os
import requests
from collections import defaultdict
from dotenv import load_dotenv

load_dotenv()


def get_current_weather(latitude, longitude):
    """
    Get current weather using latitude and longitude.
    """

    api_key = os.getenv("OPENWEATHER_API_KEY")

    if not api_key:
        raise ValueError("OPENWEATHER_API_KEY is not configured.")

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "lat": latitude,
        "lon": longitude,
        "appid": api_key,
        "units": "metric"
    }

    response = requests.get(
        url,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    weather = {
        "temperature": data["main"]["temp"],
        "feels_like": data["main"]["feels_like"],
        "humidity": data["main"]["humidity"],
        "pressure": data["main"]["pressure"],
        "condition": data["weather"][0]["main"],
        "description": data["weather"][0]["description"],
        "wind_speed": data["wind"]["speed"],
        "wind_direction": data["wind"]["deg"],
        "cloudiness": data["clouds"]["all"],
        "visibility": data.get("visibility"),
    }

    if "rain" in data:
        weather["rain_last_1h"] = data["rain"].get("1h", 0)
    else:
        weather["rain_last_1h"] = 0

    return weather


def get_forecast(latitude, longitude):
    """
    Get 5-day weather forecast with 3-hour intervals.
    """

    api_key = os.getenv("OPENWEATHER_API_KEY")

    if not api_key:
        raise ValueError("OPENWEATHER_API_KEY is not configured.")

    url = "https://api.openweathermap.org/data/2.5/forecast"

    params = {
        "lat": latitude,
        "lon": longitude,
        "appid": api_key,
        "units": "metric"
    }

    response = requests.get(
        url,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    forecast = []

    for item in data["list"]:
        forecast_item = {
            "datetime": item["dt_txt"],
            "temperature": item["main"]["temp"],
            "feels_like": item["main"]["feels_like"],
            "humidity": item["main"]["humidity"],
            "condition": item["weather"][0]["main"],
            "description": item["weather"][0]["description"],
            "wind_speed": item["wind"]["speed"],
            "cloudiness": item["clouds"]["all"],
            "rain_probability": item.get("pop", 0) * 100
        }

        forecast.append(forecast_item)

    return {
        "city": data["city"]["name"],
        "country": data["city"]["country"],
        "forecast": forecast
    }


# ADD THE NEW FUNCTION HERE
def get_daily_forecast(latitude, longitude):
    """
    Convert 3-hour forecast data into daily summaries.
    """

    forecast_data = get_forecast(latitude, longitude)

    daily_data = defaultdict(list)

    # Group forecast records by date
    for item in forecast_data["forecast"]:
        date = item["datetime"].split(" ")[0]
        daily_data[date].append(item)

    daily_forecast = []

    for date, items in daily_data.items():

        temperatures = [
            item["temperature"]
            for item in items
        ]

        rain_probabilities = [
            item["rain_probability"]
            for item in items
        ]

        humidities = [
            item["humidity"]
            for item in items
        ]

        wind_speeds = [
            item["wind_speed"]
            for item in items
        ]

        # Use the forecast point with the highest rain probability
        rain_index = rain_probabilities.index(
            max(rain_probabilities)
        )

        daily_summary = {
            "date": date,
            "min_temperature": round(min(temperatures), 1),
            "max_temperature": round(max(temperatures), 1),
            "rain_probability": round(
                max(rain_probabilities), 1
            ),
            "condition": items[rain_index]["description"],
            "humidity": round(
                sum(humidities) / len(humidities)
            ),
            "wind_speed": round(
                max(wind_speeds), 1
            )
        }

        daily_forecast.append(daily_summary)

    return {
        "city": forecast_data["city"],
        "country": forecast_data["country"],
        "daily_forecast": daily_forecast
    }