"""Configuration settings for Denver Display dashboard."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root (parent of backend/)
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

# Denver coordinates
DENVER_LAT = 39.7392
DENVER_LON = -104.9903
DENVER_BOUNDS = {
    "north": 40.0,
    "south": 39.5,
    "east": -104.6,
    "west": -105.3
}

# API Keys (set these in .env file)
OPENWEATHERMAP_API_KEY = os.getenv("OPENWEATHERMAP_API_KEY", "")
TOMTOM_API_KEY = os.getenv("TOMTOM_API_KEY", "")

# Cache settings (in seconds)
TRAFFIC_CACHE_TTL = 300  # 5 minutes
WEATHER_CACHE_TTL = 600  # 10 minutes

# Update intervals (in seconds)
TRAFFIC_UPDATE_INTERVAL = 300
WEATHER_UPDATE_INTERVAL = 600

# Server settings
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))
