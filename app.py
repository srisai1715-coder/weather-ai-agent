from flask import Flask, render_template, request, jsonify, session

from agent_service import ask_weather

from tools.geocoding import (
    get_location_from_coordinates
)


# ============================================================
# Flask Application
# ============================================================

app = Flask(__name__)

app.secret_key = "weather-ai-agent-secret-key"


# ============================================================
# HOME PAGE
# ============================================================

@app.route("/", methods=["GET", "POST"])
def home():

    answer = None

    weather = None

    error = None

    question = ""

    # --------------------------------------------------------
    # Get saved location
    #
    # This can be:
    #
    # 1. Current GPS location
    # 2. Locked map location
    #
    # --------------------------------------------------------

    saved_location = session.get(
        "current_location"
    )


    if request.method == "POST":

        question = request.form.get(
            "question",
            ""
        ).strip()


        # ----------------------------------------------------
        # Validate question
        # ----------------------------------------------------

        if not question:

            error = (
                "Please enter a weather question."
            )


        else:

            print("\n" + "=" * 60)

            print(
                "WEATHER AI REQUEST"
            )

            print("=" * 60)

            print(
                "Question:",
                question
            )


            try:

                # ------------------------------------------------
                # Check whether the question refers to the
                # saved current/map location.
                # ------------------------------------------------

                lower_question = (
                    question.lower()
                )


                current_location_phrases = [

                    "my location",

                    "my current location",

                    "current location",

                    "where i am",

                    "where i am now",

                    "this location",

                    "this place"

                ]


                uses_saved_location = any(

                    phrase in lower_question

                    for phrase in
                    current_location_phrases

                )


                # ------------------------------------------------
                # If user refers to saved location, make sure
                # a location actually exists.
                # ------------------------------------------------

                if uses_saved_location:

                    if not saved_location:

                        error = (
                            "No location is locked yet. "
                            "Please select and lock a location "
                            "on the map first."
                        )


                        return render_template(

                            "index.html",

                            answer=None,

                            weather=None,

                            error=error,

                            question=question,

                            current_location=None

                        )


                    print(
                        "\nUsing saved location:"
                    )


                    print(
                        "Village:",
                        saved_location.get(
                            "village",
                            ""
                        )
                    )


                    print(
                        "District:",
                        saved_location.get(
                            "district",
                            ""
                        )
                    )


                    print(
                        "State:",
                        saved_location.get(
                            "state",
                            ""
                        )
                    )


                    print(
                        "Latitude:",
                        saved_location.get(
                            "latitude"
                        )
                    )


                    print(
                        "Longitude:",
                        saved_location.get(
                            "longitude"
                        )
                    )


                # ------------------------------------------------
                # If a saved location exists, pass it to the
                # agent.
                #
                # The agent can now use the coordinates directly.
                # ------------------------------------------------

                result = ask_weather(

                    question,

                    locked_location=
                        saved_location

                )


                print(
                    "\nResult type:",
                    type(result)
                )


                # ------------------------------------------------
                # Expected result:
                #
                # {
                #     "answer": "...",
                #     "weather": {...}
                # }
                # ------------------------------------------------

                if isinstance(
                    result,
                    dict
                ):

                    answer = result.get(
                        "answer"
                    )


                    weather = result.get(
                        "weather"
                    )


                    # --------------------------------------------
                    # Weather result contains an API error
                    # --------------------------------------------

                    if (

                        isinstance(
                            weather,
                            dict
                        )

                        and weather.get(
                            "error"
                        )

                    ):

                        error = weather.get(
                            "error"
                        )


                    # --------------------------------------------
                    # Nothing returned
                    # --------------------------------------------

                    elif (
                        not weather
                        and not answer
                    ):

                        error = (
                            "The weather agent did not "
                            "return any information. "
                            "Please try again."
                        )


                    # --------------------------------------------
                    # AI answered but no weather data
                    # --------------------------------------------

                    elif (
                        not weather
                        and answer
                    ):

                        print(
                            "AI returned an answer "
                            "without weather data."
                        )


                # ------------------------------------------------
                # Backward compatibility
                # ------------------------------------------------

                else:

                    answer = str(
                        result
                    )


                    if not answer.strip():

                        error = (
                            "The weather agent "
                            "returned an empty response."
                        )


                print(
                    "\nWeather request completed."
                )


                if weather:

                    print(
                        "Weather data successfully "
                        "passed to frontend."
                    )


                elif error:

                    print(
                        "ERROR SHOWN TO USER:",
                        error
                    )


                else:

                    print(
                        "AI answer:",
                        answer
                    )


            # ----------------------------------------------------
            # Known value error
            # ----------------------------------------------------

            except ValueError as e:

                print(
                    "\nWEATHER VALUE ERROR:",
                    str(e)
                )


                error = str(e)


            # ----------------------------------------------------
            # Unexpected error
            # ----------------------------------------------------

            except Exception as e:

                print(
                    "\nFLASK WEATHER ERROR:"
                )

                print(
                    "Error type:",
                    type(e).__name__
                )

                print(
                    "Error:",
                    str(e)
                )


                error = (
                    "Unable to get weather information "
                    "right now. Please check the location "
                    "and try again."
                )


    # ========================================================
    # Render Home Page
    # ========================================================

    return render_template(

        "index.html",

        answer=answer,

        weather=weather,

        error=error,

        question=question,

        current_location=saved_location

    )


# ============================================================
# CURRENT LOCATION
# ============================================================

@app.route(
    "/current-location",
    methods=["POST"]
)
def current_location():

    try:

        data = request.get_json()


        # ----------------------------------------------------
        # Check request body
        # ----------------------------------------------------

        if not data:

            return jsonify({

                "success":
                    False,

                "error":
                    "No location data received."

            }), 400


        latitude = data.get(
            "latitude"
        )


        longitude = data.get(
            "longitude"
        )


        # ----------------------------------------------------
        # Check coordinates
        # ----------------------------------------------------

        if (
            latitude is None
            or
            longitude is None
        ):

            return jsonify({

                "success":
                    False,

                "error":
                    "Latitude and longitude are required."

            }), 400


        # ----------------------------------------------------
        # Convert to numbers
        # ----------------------------------------------------

        latitude = float(
            latitude
        )


        longitude = float(
            longitude
        )


        # ----------------------------------------------------
        # Validate coordinates
        # ----------------------------------------------------

        if not (
            -90 <= latitude <= 90
        ):

            return jsonify({

                "success":
                    False,

                "error":
                    "Invalid latitude."

            }), 400


        if not (
            -180 <= longitude <= 180
        ):

            return jsonify({

                "success":
                    False,

                "error":
                    "Invalid longitude."

            }), 400


        print("\n" + "=" * 60)

        print(
            "CURRENT LOCATION REQUEST"
        )

        print("=" * 60)


        print(
            "Latitude:",
            latitude
        )


        print(
            "Longitude:",
            longitude
        )


        # ----------------------------------------------------
        # Reverse geocoding
        # ----------------------------------------------------

        location = (
            get_location_from_coordinates(

                latitude,

                longitude

            )
        )


        # ----------------------------------------------------
        # Extract location details
        # ----------------------------------------------------

        village = location.get(
            "village",
            ""
        )


        district = location.get(
            "district",
            ""
        )


        state = location.get(
            "state",
            ""
        )


        country = location.get(
            "country",
            "IN"
        )


        print(
            "\nLocation identified:"
        )


        print(
            "Village:",
            village
        )


        print(
            "District:",
            district
        )


        print(
            "State:",
            state
        )


        print(
            "Country:",
            country
        )


        # ----------------------------------------------------
        # Create saved location
        # ----------------------------------------------------

        saved_location = {

            "village":
                village,

            "district":
                district,

            "state":
                state,

            "country":
                country,

            "latitude":
                location.get(
                    "latitude",
                    latitude
                ),

            "longitude":
                location.get(
                    "longitude",
                    longitude
                )

        }


        # ----------------------------------------------------
        # Save location in Flask session
        # ----------------------------------------------------

        session[
            "current_location"
        ] = saved_location


        # ----------------------------------------------------
        # Return to browser
        # ----------------------------------------------------

        return jsonify({

            "success":
                True,

            "message":
                "Current location identified successfully.",

            "location":
                saved_location

        })


    # ========================================================
    # Value Error
    # ========================================================

    except ValueError as e:

        print(
            "LOCATION VALUE ERROR:",
            str(e)
        )


        return jsonify({

            "success":
                False,

            "error":
                str(e)

        }), 400


    # ========================================================
    # Other Error
    # ========================================================

    except Exception as e:

        print(
            "LOCATION ERROR:",
            type(e).__name__,
            str(e)
        )


        return jsonify({

            "success":
                False,

            "error":
                "Unable to identify your current location."

        }), 500


# ============================================================
# LOCK MAP LOCATION
# ============================================================

@app.route(
    "/lock-location",
    methods=["POST"]
)
def lock_location():

    try:

        data = request.get_json()


        # ----------------------------------------------------
        # Validate request
        # ----------------------------------------------------

        if not data:

            return jsonify({

                "success":
                    False,

                "error":
                    "No location data received."

            }), 400


        latitude = data.get(
            "latitude"
        )


        longitude = data.get(
            "longitude"
        )


        if (
            latitude is None
            or
            longitude is None
        ):

            return jsonify({

                "success":
                    False,

                "error":
                    "Latitude and longitude are required."

            }), 400


        # ----------------------------------------------------
        # Convert coordinates
        # ----------------------------------------------------

        latitude = float(
            latitude
        )


        longitude = float(
            longitude
        )


        # ----------------------------------------------------
        # Validate coordinates
        # ----------------------------------------------------

        if not (
            -90 <= latitude <= 90
        ):

            return jsonify({

                "success":
                    False,

                "error":
                    "Invalid latitude."

            }), 400


        if not (
            -180 <= longitude <= 180
        ):

            return jsonify({

                "success":
                    False,

                "error":
                    "Invalid longitude."

            }), 400


        print("\n" + "=" * 60)

        print(
            "MAP LOCATION LOCK REQUEST"
        )

        print("=" * 60)


        print(
            "Latitude:",
            latitude
        )


        print(
            "Longitude:",
            longitude
        )


        # ----------------------------------------------------
        # Reverse geocode the selected map point
        #
        # This is ONLY for displaying the location name.
        #
        # Weather will use the coordinates directly.
        # ----------------------------------------------------

        location = (
            get_location_from_coordinates(

                latitude,

                longitude

            )
        )


        village = location.get(
            "village",
            ""
        )


        district = location.get(
            "district",
            ""
        )


        state = location.get(
            "state",
            ""
        )


        country = location.get(
            "country",
            "IN"
        )


        # ----------------------------------------------------
        # Save locked location
        # ----------------------------------------------------

        locked_location = {

            "village":
                village,

            "district":
                district,

            "state":
                state,

            "country":
                country,

            "latitude":
                latitude,

            "longitude":
                longitude

        }


        session[
            "current_location"
        ] = locked_location


        print(
            "\nMAP LOCATION LOCKED:"
        )


        print(
            "Village:",
            village
        )


        print(
            "District:",
            district
        )


        print(
            "State:",
            state
        )


        print(
            "Latitude:",
            latitude
        )


        print(
            "Longitude:",
            longitude
        )


        # ----------------------------------------------------
        # Send result to frontend
        # ----------------------------------------------------

        return jsonify({

            "success":
                True,

            "message":
                "Location locked successfully.",

            "location":
                locked_location

        })


    # ========================================================
    # Value Error
    # ========================================================

    except ValueError as e:

        print(
            "MAP LOCATION VALUE ERROR:",
            str(e)
        )


        return jsonify({

            "success":
                False,

            "error":
                str(e)

        }), 400


    # ========================================================
    # Other Error
    # ========================================================

    except Exception as e:

        print(
            "MAP LOCATION ERROR:",
            type(e).__name__,
            str(e)
        )


        return jsonify({

            "success":
                False,

            "error":
                "Unable to lock this map location."

        }), 500


# ============================================================
# GET SAVED LOCATION
# ============================================================

@app.route(
    "/get-location",
    methods=["GET"]
)
def get_location():

    saved_location = session.get(
        "current_location"
    )


    if not saved_location:

        return jsonify({

            "success":
                False,

            "error":
                "No location is currently locked."

        }), 404


    return jsonify({

        "success":
            True,

        "location":
            saved_location

    })


# ============================================================
# CLEAR LOCATION
# ============================================================

@app.route(
    "/clear-location",
    methods=["POST"]
)
def clear_location():

    session.pop(
        "current_location",
        None
    )


    print(
        "\nSaved location cleared."
    )


    return jsonify({

        "success":
            True,

        "message":
            "Location cleared successfully."

    })


# ============================================================
# RUN FLASK
# ============================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )