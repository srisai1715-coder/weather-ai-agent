import os
import json
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from openai import OpenAI

from tools.weather_tool import (
    get_weather,
    get_weather_by_coordinates
)


# ============================================================
# 1. Load environment variables
# ============================================================

load_dotenv()


# ============================================================
# 2. NVIDIA API Key
# ============================================================

api_key = os.getenv(
    "NVIDIA_API_KEY"
)

if not api_key:

    raise ValueError(
        "NVIDIA_API_KEY is not configured."
    )


# ============================================================
# 3. Create NVIDIA Client
# ============================================================

client = OpenAI(

    base_url=
        "https://integrate.api.nvidia.com/v1",

    api_key=api_key
)


# ============================================================
# 4. Get Current Indian Date
# ============================================================

def get_india_date():

    india_now = datetime.now(
        ZoneInfo("Asia/Kolkata")
    )

    return india_now.strftime(
        "%Y-%m-%d"
    )


# ============================================================
# 5. Typed Location Weather Tool
# ============================================================

def create_weather_tool():

    current_date = get_india_date()

    current_year = datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).year

    return {

        "type": "function",

        "function": {

            "name": "get_weather",

            "description": (

                "Get weather information for "
                "a specific village, district, "
                "state and date in India. "

                "Use this tool when the user provides "
                "a named location."

            ),

            "parameters": {

                "type": "object",

                "properties": {

                    "village": {

                        "type": "string",

                        "description": (
                            "Village, city or locality name."
                        )

                    },

                    "district": {

                        "type": "string",

                        "description": (
                            "District containing "
                            "the location."
                        )

                    },

                    "state": {

                        "type": "string",

                        "description": (
                            "Indian state containing "
                            "the location."
                        )

                    },

                    "date": {

                        "type": "string",

                        "description": (

                            f"Requested date in "
                            f"YYYY-MM-DD format. "

                            f"Current date is "
                            f"{current_date}. "

                            f"If the user gives only "
                            f"month and day, use "
                            f"{current_year}."

                        )

                    }

                },

                "required": [

                    "village",
                    "district",
                    "state",
                    "date"

                ]

            }

        }

    }


# ============================================================
# 6. Coordinate Weather Tool
# ============================================================

def create_coordinate_weather_tool():

    current_date = get_india_date()

    current_year = datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).year

    return {

        "type": "function",

        "function": {

            "name":
                "get_weather_by_coordinates",

            "description": (

                "Get weather information directly "
                "from latitude and longitude. "

                "Use this tool when the application "
                "provides a LOCKED MAP LOCATION. "

                "Do not try to convert the coordinates "
                "back into a village name."

            ),

            "parameters": {

                "type": "object",

                "properties": {

                    "latitude": {

                        "type": "number",

                        "description": (
                            "Latitude of the locked "
                            "map location."
                        )

                    },

                    "longitude": {

                        "type": "number",

                        "description": (
                            "Longitude of the locked "
                            "map location."
                        )

                    },

                    "date": {

                        "type": "string",

                        "description": (

                            f"Requested date in "
                            f"YYYY-MM-DD format. "

                            f"Current date is "
                            f"{current_date}. "

                            f"If the user gives only "
                            f"month and day, use "
                            f"{current_year}."

                        )

                    }

                },

                "required": [

                    "latitude",
                    "longitude",
                    "date"

                ]

            }

        }

    }


# ============================================================
# 7. System Instructions
# ============================================================

def create_system_instruction(
    locked_location=None
):

    current_date = get_india_date()

    current_year = datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).year


    # --------------------------------------------------------
    # Locked map location information
    # --------------------------------------------------------

    locked_location_text = ""

    if locked_location:

        locked_location_text = f"""

============================================================
LOCKED MAP LOCATION
============================================================

The user has selected and LOCKED a location on the map.

Use this location as the user's active location.

Location name:

Village:
{locked_location.get("village", "Selected Location")}

District:
{locked_location.get("district", "")}

State:
{locked_location.get("state", "")}

Country:
{locked_location.get("country", "IN")}

Latitude:
{locked_location.get("latitude")}

Longitude:
{locked_location.get("longitude")}

IMPORTANT:

When the user asks about weather for
"this location", "this place", "my location",
or asks a weather question without specifying
another location:

USE THE LOCKED MAP LOCATION.

Use:

latitude =
{locked_location.get("latitude")}

longitude =
{locked_location.get("longitude")}

Do NOT try to guess another location.

Do NOT replace the locked coordinates
with a different village.

Do NOT use a different location name.
"""


    return f"""
You are a Weather AI Agent for India.

Today's date in India:

{current_date}

Current year:

{current_year}

{locked_location_text}


============================================================
LOCATION RULES
============================================================

There are TWO ways the application can provide
a weather location.

1. TYPED LOCATION

The user may provide:

Village + District + State

For example:

Koyalagudem, Choutuppal,
Yadadri Bhuvanagiri, Telangana

Use the get_weather tool for this case.


2. LOCKED MAP LOCATION

The application may provide:

Latitude + Longitude

Use the get_weather_by_coordinates tool
for this case.

The map coordinates are the source of truth.

Never try to guess coordinates.


============================================================
WHICH TOOL TO USE
============================================================

If a LOCKED MAP LOCATION is supplied by the application:

Use:

get_weather_by_coordinates

when the user asks about that locked location.

If the user explicitly gives another named location:

Use:

get_weather

for that named location.


============================================================
DATE
============================================================

The weather tools require:

YYYY-MM-DD

Today's date is:

{current_date}


If the user says:

"today"

use today's date.


If the user says:

"tomorrow"

use tomorrow's date.


If the user says:

"day after tomorrow"

use the date two days from today.


If the user says:

"August 23"

use:

{current_year}-08-23


If the user gives another month and day,
use the current year unless the user
explicitly provides another year.


Always send the requested date to the
weather tool in YYYY-MM-DD format.


============================================================
WEATHER TOOL
============================================================

When the user asks about weather:

ALWAYS use the appropriate weather tool.

Never invent weather information.

The weather tool is the source of truth.


After the tool returns weather data:

Use ONLY the values returned by the tool.


============================================================
WEATHER DATA ACCURACY
============================================================

DO NOT change, reinterpret,
or invent weather values.


If the weather tool returns:

condition = "light rain"

you MUST say:

"light rain"


Do NOT change it to:

"partly cloudy"

"cloudy"

"overcast"

or any other condition.


Use the exact returned weather condition.


============================================================
TEMPERATURE
============================================================

Use the exact temperature values returned
by the weather tool.

Do not invent another temperature.


If the forecast contains:

min_temperature

and

max_temperature

use those exact values.


============================================================
RAIN PROBABILITY
============================================================

Use the exact rain probability returned
by the weather tool.

For example:

20.0

must be presented as:

20%


Do not change the value.


============================================================
HUMIDITY
============================================================

Use the exact humidity value returned
by the weather tool.

Do not invent or estimate humidity.


============================================================
WIND SPEED
============================================================

IMPORTANT:

The weather tool returns wind speed in:

METERS PER SECOND (m/s)


For example:

8.9 m/s

means:

8.9 meters per second.


NEVER call:

8.9 m/s

"8.9 km/h".


Do NOT change the number.


If you mention wind speed,
use the original m/s value.


If you provide a km/h conversion,
calculate:

m/s × 3.6 = km/h


But prefer the original m/s value.


============================================================
WEATHER CONDITION
============================================================

The weather condition must come directly
from the weather tool.


Examples:

"light rain"
→ say "light rain"


"broken clouds"
→ say "broken clouds"


"overcast clouds"
→ say "overcast clouds"


"clear sky"
→ say "clear sky"


Never replace one condition with another.


============================================================
AI WEATHER ANALYSIS
============================================================

After receiving the weather data,
provide a short natural-language explanation.


Include the relevant:

- Location
- Date
- Maximum temperature
- Minimum temperature
- Rain probability
- Exact weather condition
- Humidity
- Wind speed in m/s


Keep the explanation easy to understand.


Example:

"Tomorrow in Choutuppal, Telangana,
the maximum temperature will be 32.7°C
and the minimum temperature will be 25.6°C.

The forecast indicates light rain with a
20% chance of rain. Humidity will be around
57% and wind speed will be 8.9 m/s.

It would be a good idea to carry an umbrella
because light rain is possible."


============================================================
PRACTICAL ADVICE
============================================================

Give practical advice based ONLY on
the actual weather data.


If rain probability is high:

recommend an umbrella or raincoat.


If rain probability is low but the condition
is light rain:

say that light rain is still possible.


If temperature is very high:

recommend hydration and limiting
long outdoor exposure.


If wind speed is strong:

mention that outdoor activities
may feel uncomfortable.


Cloudy weather does NOT automatically
mean rain.


============================================================
FINAL ACCURACY RULE
============================================================

The weather tool is the source of truth.

Once weather data has been retrieved for the requested
location and date, use that existing weather data.
Do not request the same location and date again.

Never contradict the weather tool.

Never invent values.

Never replace the weather condition.

Never incorrectly change m/s into km/h.

Use the exact values returned by
the weather tool.

Keep the final answer clear,
short and easy to understand.
"""


# ============================================================
# 8. Ask Weather Agent
# ============================================================

def ask_weather(
    user_question,
    locked_location=None
):

    weather_tool = create_weather_tool()

    coordinate_tool = (
        create_coordinate_weather_tool()
    )

    system_instruction = (
        create_system_instruction(
            locked_location
        )
    )


    # --------------------------------------------------------
    # Conversation
    # --------------------------------------------------------

    messages = [

        {
            "role": "system",

            "content":
                system_instruction
        },

        {
            "role": "user",

            "content":
                user_question
        }

    ]


    # --------------------------------------------------------
    # Store weather result
    # --------------------------------------------------------

    weather_result = None

    # Keep track of weather requests already executed during
    # this conversation turn. This prevents the model from
    # calling the same weather tool twice.
    executed_weather_requests = set()


    # --------------------------------------------------------
    # First NVIDIA request
    # --------------------------------------------------------

    response = client.chat.completions.create(

        model=
            "meta/llama-3.1-8b-instruct",

        messages=
            messages,

        tools=[
            weather_tool,
            coordinate_tool
        ],

        tool_choice=
            "auto",

        temperature=
            0.1,

        max_tokens=
            1024
    )


    # ========================================================
    # HANDLE TOOL CALLS
    # ========================================================

    while response.choices[0].message.tool_calls:

        assistant_message = (
            response.choices[0].message
        )


        # ----------------------------------------------------
        # Add NVIDIA response
        # ----------------------------------------------------

        messages.append(
            assistant_message
        )


        # ----------------------------------------------------
        # Execute each tool call
        # ----------------------------------------------------

        for tool_call in (
            assistant_message.tool_calls
        ):

            tool_name = (
                tool_call.function.name
            )


            # =================================================
            # TYPED LOCATION WEATHER
            # =================================================

            if tool_name == "get_weather":

                try:

                    arguments = json.loads(
                        tool_call.function.arguments
                    )

                except json.JSONDecodeError:

                    raise ValueError(
                        "NVIDIA returned invalid "
                        "weather tool arguments."
                    )


                village = arguments.get(
                    "village"
                )

                district = arguments.get(
                    "district"
                )

                state = arguments.get(
                    "state"
                )

                date = arguments.get(
                    "date"
                )


                if not village:

                    raise ValueError(
                        "Village/locality is missing."
                    )

                if not district:

                    raise ValueError(
                        "District is missing."
                    )

                if not state:

                    raise ValueError(
                        "State is missing."
                    )

                if not date:

                    raise ValueError(
                        "Requested date is missing."
                    )


                print(
                    f"\nGetting weather for "
                    f"{village}, "
                    f"{district}, "
                    f"{state}..."
                )


                print(
                    f"Requested date: {date}"
                )


                # ---------------------------------------------
                # Prevent duplicate weather requests
                # ---------------------------------------------

                request_key = (
                    "named",
                    str(village).strip().lower(),
                    str(district).strip().lower(),
                    str(state).strip().lower(),
                    str(date).strip()
                )


                if request_key in executed_weather_requests:

                    print(
                        "\nDuplicate weather request detected."
                    )

                    print(
                        "Using the weather data already retrieved."
                    )

                    duplicate_result = weather_result

                else:

                    print(
                        "\nExecuting weather tool..."
                    )

                    weather_result = get_weather(

                        village,

                        district,

                        state,

                        date

                    )

                    executed_weather_requests.add(
                        request_key
                    )


                    print(
                        "\nWeather data received:"
                    )


                    print(
                        json.dumps(
                            weather_result,
                            indent=2
                        )
                    )


                    duplicate_result = weather_result


                # ---------------------------------------------
                # Always return a tool result to NVIDIA.
                # If it asked for the same request again,
                # return the already retrieved weather data
                # instead of calling the API again.
                # ---------------------------------------------

                messages.append({

                    "role":
                        "tool",

                    "tool_call_id":
                        tool_call.id,

                    "content":
                        json.dumps(
                            duplicate_result
                        )

                })


            # =================================================
            # LOCKED MAP COORDINATE WEATHER
            # =================================================

            elif (
                tool_name ==
                "get_weather_by_coordinates"
            ):

                try:

                    arguments = json.loads(
                        tool_call.function.arguments
                    )

                except json.JSONDecodeError:

                    raise ValueError(
                        "NVIDIA returned invalid "
                        "coordinate tool arguments."
                    )


                latitude = arguments.get(
                    "latitude"
                )

                longitude = arguments.get(
                    "longitude"
                )

                date = arguments.get(
                    "date"
                )


                if latitude is None:

                    raise ValueError(
                        "Latitude is missing "
                        "for locked location."
                    )


                if longitude is None:

                    raise ValueError(
                        "Longitude is missing "
                        "for locked location."
                    )


                if not date:

                    raise ValueError(
                        "Requested date is missing."
                    )


                print(
                    "\nGetting weather using "
                    "LOCKED MAP LOCATION..."
                )


                print(
                    f"Latitude: {latitude}"
                )


                print(
                    f"Longitude: {longitude}"
                )


                print(
                    f"Requested date: {date}"
                )


                # ---------------------------------------------
                # Prevent duplicate coordinate requests
                # ---------------------------------------------

                request_key = (
                    "coordinates",
                    round(float(latitude), 6),
                    round(float(longitude), 6),
                    str(date).strip()
                )


                if request_key in executed_weather_requests:

                    print(
                        "\nDuplicate coordinate weather request detected."
                    )

                    print(
                        "Using the weather data already retrieved."
                    )

                    duplicate_result = weather_result

                else:

                    print(
                        "\nExecuting coordinate weather tool..."
                    )

                    location_info = (
                        locked_location
                        if locked_location
                        else {}
                    )


                    weather_result = (
                        get_weather_by_coordinates(

                            latitude=
                                latitude,

                            longitude=
                                longitude,

                            date=
                                date,

                            location_info=
                                location_info

                        )
                    )


                    executed_weather_requests.add(
                        request_key
                    )


                    print(
                        "\nWeather data received:"
                    )


                    print(
                        json.dumps(
                            weather_result,
                            indent=2
                        )
                    )


                    duplicate_result = weather_result


                # ---------------------------------------------
                # Always return a tool result to NVIDIA.
                # Duplicate calls reuse the existing result.
                # ---------------------------------------------

                messages.append({

                    "role":
                        "tool",

                    "tool_call_id":
                        tool_call.id,

                    "content":
                        json.dumps(
                            duplicate_result
                        )

                })


        # ====================================================
        # Ask NVIDIA for final response
        # ====================================================

        response = client.chat.completions.create(

            model=
                "meta/llama-3.1-8b-instruct",

            messages=
                messages,

            tools=[
                weather_tool,
                coordinate_tool
            ],

            tool_choice=
                "auto",

            temperature=
                0.1,

            max_tokens=
                1024

        )


    # ========================================================
    # FINAL AI RESPONSE
    # ========================================================

    final_message = (
        response.choices[0].message
    )


    final_answer = (
        final_message.content
    )


    if not final_answer:

        final_answer = (
            "Sorry, I could not generate "
            "the weather analysis."
        )


    # ========================================================
    # RETURN BOTH:
    #
    # 1. AI answer
    # 2. Weather data
    # ========================================================

    return {

        "answer":
            final_answer.strip(),

        "weather":
            weather_result

    }
