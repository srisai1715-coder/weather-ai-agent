# 🌦️ Weather AI Agent

An AI-powered weather assistant that lets users **select an exact location on an interactive map, lock that location, and ask natural-language weather questions**.

The application combines a Flask backend, an NVIDIA-hosted LLM, OpenWeather weather data, Nominatim/OpenStreetMap geocoding, and a browser-based interactive map.

---

## 📌 Project Overview

Finding weather information for a small village can be difficult when a weather service does not reliably recognize the village name.

This project solves that problem by allowing the user to select the exact location on a map.

### Core workflow

```text
Weather AI
    ↓
🗺️ Select Location on Map
    ↓
📍 Select a point
    ↓
🔒 Lock This Location
    ↓
Location saved
    ↓
Ask a natural-language question
    ↓
"What will the temperature be tomorrow?"
    ↓
🌦️ Weather API uses the locked coordinates
    ↓
📊 Weather data
    ↓
🤖 NVIDIA LLM analyzes the data
    ↓
🌡️ Weather Cards
    +
🤖 AI Weather Analysis
    +
💡 Practical Advice
```

---

## 📸 Project Screenshots

### 🏠 Main Interface

![Weather AI Agent Main Interface](screenshots/01-home-interface.png)

### 🗺️ Select Location on Map

![Map Location Selection](screenshots/02-map-selection.png)

### 🔒 Location Locked

![Locked Location](screenshots/03-location-locked.png)

### 🤖 AI Weather Analysis and Practical Advice

![AI Weather Analysis](screenshots/04-ai-weather-analysis.png)

---

## 🏗️ System Architecture

![Weather AI Agent Architecture](docs/architecture.png)

The architecture shows the complete flow from the frontend and map selection to Flask, the AI agent, weather tools, external services, and the final weather response.

---

## 🎯 Main Objective

The main objective is to build an **AI-powered weather agent that understands natural-language questions and retrieves weather information for an exact user-selected location**.

Instead of depending only on village-name search, the project can use the selected **latitude and longitude** as the primary weather location.

---

## ✨ Features

### 🗺️ Interactive Map Location Selection

The user can search for a place or click directly on the interactive map.

The selected point provides:

- Latitude
- Longitude
- Village or locality when available
- District or mandal when available
- State
- Country

### 🔒 Location Lock

The user can click:

**Lock This Location**

The selected coordinates become the active weather location for subsequent questions.

### 📍 Current Location

The browser can provide the user's current coordinates through browser geolocation.

The application then uses reverse geocoding to display the identified location.

### 💬 Natural-Language Questions

The user can ask questions such as:

```text
What is the temperature today?
```

```text
What will the weather be tomorrow?
```

```text
Will it rain tomorrow?
```

```text
What will the weather be day after tomorrow?
```

```text
What will be the weather on August 28?
```

```text
Will tomorrow be suitable for an outdoor activity?
```

### 🌡️ Weather Information

The weather result includes information such as:

- Minimum temperature
- Maximum temperature
- Rain probability
- Weather condition
- Humidity
- Wind speed
- Forecast date
- Current weather information

### 🤖 AI Weather Analysis

The NVIDIA-hosted LLM receives the weather data from the tool and produces a natural-language explanation.

The AI is instructed to use the returned weather values as the source of truth.

### 💡 Practical Advice

The application provides simple recommendations based on actual weather information, such as:

- Carrying an umbrella when rain is likely
- Staying hydrated during high temperatures
- Being cautious with strong winds
- Considering forecast conditions before outdoor activities

---

# 🧠 How the AI Agent Works

The project is different from a simple weather API application because the LLM acts as the reasoning layer.

### Step 1: Understand the user question

Example:

```text
What will the weather be tomorrow?
```

The LLM interprets the request and determines the required forecast date.

### Step 2: Select the correct tool

There are two main weather paths.

#### Named location

For a location provided by name:

```text
Village + District + State
        ↓
Geocoding
        ↓
Latitude + Longitude
        ↓
Weather API
```

#### Locked map location

For a map-selected location:

```text
Latitude + Longitude
        ↓
Weather API
```

The coordinate-based path avoids depending on whether a particular village name can be resolved by a text geocoder.

### Step 3: Retrieve weather data

The weather tool requests the relevant data from OpenWeather.

### Step 4: Send the data back to the LLM

The actual weather data is returned to the NVIDIA LLM.

### Step 5: Generate the final response

The LLM converts the structured weather information into a clear explanation for the user.

---

# 🔄 Complete Data Flow

```text
User
  ↓
Frontend (HTML/CSS/JavaScript)
  ↓
Interactive Map
  ↓
Select Location
  ↓
Lock Location
  ↓
Latitude + Longitude
  ↓
Flask Backend (app.py)
  ↓
Agent Service (agent_service.py)
  ↓
NVIDIA LLM
  ↓
Weather Tool
  ↓
OpenWeather API
  ↓
Weather Data
  ↓
NVIDIA LLM
  ↓
AI Analysis
  ↓
Frontend
  ├── Temperature
  ├── Rain Probability
  ├── Weather Condition
  ├── Humidity
  ├── Wind Speed
  ├── Forecast Date
  └── Practical Advice
```

---

# 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application and backend logic |
| Flask | Web backend |
| HTML5 | Frontend structure |
| CSS3 | Frontend styling |
| JavaScript | Frontend interaction |
| Leaflet | Interactive map |
| OpenStreetMap | Map data |
| Nominatim | Reverse geocoding and map search |
| OpenWeather API | Current weather and forecast |
| NVIDIA API | LLM access |
| Llama | Natural-language weather reasoning |
| python-dotenv | Environment variable management |
| Requests | HTTP API requests |

---

# 📁 Project Structure

```text
weather_ai_agent/
│
├── app.py
├── agent_service.py
├── requirements.txt
├── README.md
├── .env
│
├── tools/
│   ├── __init__.py
│   ├── geocoding.py
│   ├── weather.py
│   └── weather_tool.py
│
├── templates/
│   └── index.html
│
├── screenshots/
│   ├── 01-home-interface.png
│   ├── 02-map-selection.png
│   ├── 03-location-locked.png
│   └── 04-ai-weather-analysis.png
│
└── docs/
    └── architecture.png
```

---

# 📄 Main Files

## `app.py`

The Flask application.

It handles:

- Serving the frontend
- Receiving weather questions
- Locking map locations
- Current-location requests
- Managing the saved location
- Calling the AI agent
- Returning weather data and AI responses

### Main location-related endpoints

```text
POST /
POST /lock-location
POST /current-location
GET /get-location
POST /clear-location
```

---

## `agent_service.py`

The AI agent layer.

It is responsible for:

- Connecting to the NVIDIA API
- Understanding user questions
- Handling date expressions
- Selecting the appropriate weather tool
- Handling named locations
- Handling locked coordinates
- Sending weather data back to the LLM
- Generating the final AI response

---

## `tools/weather_tool.py`

The main weather-tool interface.

It supports:

```text
get_weather()
```

for named locations.

And:

```text
get_weather_by_coordinates()
```

for map-selected coordinates.

This coordinate-based function is the important part of the map workflow.

---

## `tools/geocoding.py`

Handles geocoding and reverse geocoding.

It helps convert between:

```text
Location name
       ↔
Coordinates
```

and can identify location details such as village/locality, district, state, and country.

---

## `tools/weather.py`

Handles the actual OpenWeather requests.

It retrieves:

- Current weather
- Daily forecast

---

## `templates/index.html`

The frontend UI.

It contains:

- Weather AI interface
- Natural-language question box
- Interactive map
- Location search
- Location marker
- Lock Location button
- Current Location button
- Weather cards
- AI Weather Analysis
- Practical Advice

---

# 📅 Date Understanding

The agent supports natural-language date expressions such as:

```text
today
```

```text
tomorrow
```

```text
day after tomorrow
```

and specific dates such as:

```text
August 28
```

The request is converted into the required:

```text
YYYY-MM-DD
```

format before the weather tool is called.

---

# 🌬️ Wind Speed Accuracy

The weather tool returns wind speed in:

```text
m/s
```

For example:

```text
8.9 m/s
```

The AI is explicitly instructed not to describe `8.9 m/s` as `8.9 km/h`.

When a conversion is required:

```text
km/h = m/s × 3.6
```

So:

```text
8.9 m/s × 3.6 = 32.04 km/h
```

The original `m/s` value remains the preferred representation.

---

# 🌦️ Weather Condition Accuracy

The weather data is treated as the source of truth.

For example, if the weather API returns:

```text
light rain
```

the AI should not replace it with:

```text
partly cloudy
```

or:

```text
cloudy
```

The returned condition should remain consistent throughout the application.

---

# 🧪 Testing

The project was tested using different map locations and weather questions.

Example locations tested during development included:

```text
Choutuppal
Koyalagudem
Narkatpalli
Hyderabad
Chityal
Khammam
```

The map-based architecture also allows weather retrieval from coordinates even when a locality name is not returned perfectly by reverse geocoding.

### Example test question

```text
What will the weather be tomorrow?
```

### Example structured forecast

```text
Minimum temperature: 24.1°C
Maximum temperature: 30.9°C
Rain probability: 100%
Condition: light rain
Humidity: 65%
Wind speed: 6.5 m/s
```

The AI then generates an explanation and practical advice from those values.

---

# 🚀 Installation

## 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd weather-ai-agent
```

## 2. Create a virtual environment

### Windows

```powershell
python -m venv venv
venv\Scripts\activate
```

### Linux/macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

# 🔑 Environment Variables

Create a `.env` file in the project root:

```env
OPENWEATHER_API_KEY=your_openweather_api_key
NVIDIA_API_KEY=your_nvidia_api_key
```

Do not publish the `.env` file to GitHub.

Add:

```gitignore
.env
venv/
__pycache__/
*.pyc
```

to `.gitignore`.

---

# ▶️ Run the Project

Activate the virtual environment:

```powershell
venv\Scripts\activate
```

Run the Flask application:

```powershell
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

# 💬 Example Questions

After locking a location, try:

```text
What is the temperature today?
```

```text
What will the weather be tomorrow?
```

```text
Will it rain tomorrow?
```

```text
What will the weather be day after tomorrow?
```

```text
What will be the minimum and maximum temperature tomorrow?
```

```text
Compare today's weather with tomorrow's weather.
```

```text
Will tomorrow be suitable for an outdoor activity?
```

```text
What will the humidity and wind speed be tomorrow?
```

---

# 🎯 Why the Map-Based Approach Matters

A text-only approach depends heavily on whether a place name can be recognized correctly.

For smaller villages, that can be unreliable.

The map-based workflow instead uses:

```text
Exact selected coordinates
        ↓
Weather API
```

The location name is still useful for displaying the selected place, but the coordinates are the primary input for the weather request.

This makes the project more flexible for small villages and less common locations.

---

# ⚠️ Limitations

- Weather accuracy depends on the external weather service.
- Reverse geocoding may not always return a village name.
- Some coordinates may only return a district, mandal, municipality, or nearby locality.
- Forecast availability depends on the weather API.
- Browser current-location access requires permission.
- Internet access is required for the external services.
- API keys are required.

---

# 🔮 Future Enhancements

Possible future improvements include:

- Hourly forecast
- Multi-day forecast charts
- Temperature graphs
- Rainfall graphs
- Weather alerts
- Severe weather warnings
- Sunrise and sunset information
- Air-quality information
- Voice-based weather questions
- Saved favourite locations
- Weather history
- Mobile application
- Cloud deployment
- Notifications

---

# 📚 Key Learning Outcomes

This project provides hands-on experience with:

- Python
- Flask
- REST APIs
- JSON
- Geolocation
- Reverse geocoding
- Interactive maps
- Leaflet
- OpenStreetMap
- OpenWeather
- NVIDIA LLM integration
- Tool calling
- Agentic workflows
- Prompt design
- Frontend/backend integration
- Session-based location handling
- API error handling

---

# 🤖 Why This Is an AI Agent

A traditional weather application might simply do:

```text
Location
   ↓
Weather API
   ↓
Weather Result
```

This project adds an AI reasoning layer:

```text
Natural-language question
        ↓
NVIDIA LLM
        ↓
Understand intent and date
        ↓
Choose weather tool
        ↓
Weather API
        ↓
Actual weather data
        ↓
NVIDIA LLM
        ↓
Natural-language explanation
```

The user can therefore communicate with the application using normal language instead of fixed commands.

---

# 📌 Project Highlights

- ✅ Map-based exact location selection
- ✅ Location locking
- ✅ Current browser location
- ✅ Coordinate-based weather retrieval
- ✅ Natural-language questions
- ✅ NVIDIA LLM tool calling
- ✅ Real weather data
- ✅ Weather cards
- ✅ AI weather analysis
- ✅ Practical advice
- ✅ Support for small/local places

---

# 👨‍💻 Author

**Sai**

Built as an AI/Agentic AI project using Python, Flask, OpenWeather, OpenStreetMap/Nominatim, Leaflet, and NVIDIA LLM services.

---

# 📜 License

This project can be released under the MIT License.

```text
MIT License

Copyright (c) 2026 Sai

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files, to deal in the Software
without restriction, including without limitation the rights to use, copy,
modify, merge, publish, distribute, sublicense, and/or sell copies of the
Software, and to permit persons to whom the Software is furnished to do so,
subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
