
import requests
import os
from dotenv import load_dotenv

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

def get_weather_data(city="London"):
    """
    Fetch weather data from OpenWeather API.
    """
    if not OPENWEATHER_API_KEY:
        # Mock data if no API key
        return {
            "temp": 25.5,
            "humidity": 65,
            "rainfall": 0.5,
            "condition": "Clear",
            "risk_score": "Low Risk",
            "alert": "Weather conditions are stable. No immediate disease risk."
        }

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
    try:
        response = requests.get(url)
        data = response.json()
        
        temp = data['main']['temp']
        humidity = data['main']['humidity']
        condition = data['weather'][0]['main']
        rainfall = data.get('rain', {}).get('1h', 0)
        
        risk_score, alert = calculate_risk_score(temp, humidity, rainfall)
        
        return {
            "temp": temp,
            "humidity": humidity,
            "rainfall": rainfall,
            "condition": condition,
            "risk_score": risk_score,
            "alert": alert
        }
    except Exception as e:
        print(f"Error fetching weather: {e}")
        return None

def calculate_risk_score(temp, humidity, rainfall):
    """
    Calculate disease risk score based on weather parameters.
    """
    if humidity > 85 and temp > 25:
        return "High Risk", "⚠️ High humidity and temperature detected. Risk of Fungal Rust is high!"
    elif humidity > 70 or rainfall > 5:
        return "Medium Risk", "🔔 Moderate moisture levels. Keep an eye on leaf spots."
    else:
        return "Low Risk", "✅ Weather conditions are optimal for crop health."
