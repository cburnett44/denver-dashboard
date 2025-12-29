"""Denver Display Dashboard - Main API Server."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from datetime import datetime
from contextlib import asynccontextmanager
import os

from config import HOST, PORT, DENVER_LAT, DENVER_LON, TOMTOM_API_KEY, OPENWEATHERMAP_API_KEY
from services import (
    fetch_traffic_flow,
    get_traffic_tile_url,
    fetch_weather_data,
    get_radar_tile_url
)
from models import DashboardData, ApiStatus


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    print("Denver Display Dashboard starting...")
    print(f"TomTom API Key: {'configured' if TOMTOM_API_KEY else 'not configured (using mock data)'}")
    print(f"OpenWeatherMap API Key: {'configured' if OPENWEATHERMAP_API_KEY else 'not configured (using mock/free data)'}")
    yield
    print("Denver Display Dashboard shutting down...")


app = FastAPI(
    title="Denver Display Dashboard",
    description="Real-time Denver traffic and weather display",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files - check multiple possible locations
static_path = None
possible_paths = [
    os.path.join(os.path.dirname(__file__), "..", "frontend"),  # Development
    os.path.join(os.path.dirname(__file__), "..", "..", "frontend"),  # Docker (workdir is /app/backend)
    "/app/frontend",  # Docker absolute path
]
for path in possible_paths:
    if os.path.exists(path):
        static_path = os.path.abspath(path)
        break

if static_path:
    app.mount("/static", StaticFiles(directory=static_path), name="static")


@app.get("/")
async def root():
    """Serve the main dashboard page."""
    if static_path:
        index_path = os.path.join(static_path, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
    return {"message": "Denver Display Dashboard API", "docs": "/docs"}


@app.get("/app.js")
async def serve_app_js():
    """Serve the main JavaScript file."""
    if static_path:
        js_path = os.path.join(static_path, "app.js")
        if os.path.exists(js_path):
            return FileResponse(js_path, media_type="application/javascript")
    return {"error": "File not found"}


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "traffic": "available",
            "weather": "available"
        }
    }


@app.get("/api/config")
async def get_config():
    """Get frontend configuration."""
    return {
        "center": [DENVER_LAT, DENVER_LON],
        "zoom": 11,
        "traffic_tile_url": get_traffic_tile_url(),
        "radar_tile_url": get_radar_tile_url(),
        "has_traffic_api": bool(TOMTOM_API_KEY),
        "has_weather_api": bool(OPENWEATHERMAP_API_KEY),
        "refresh_interval": 60000  # 1 minute
    }


@app.get("/api/traffic")
async def get_traffic():
    """Get current traffic data."""
    traffic_data = await fetch_traffic_flow()
    return traffic_data


@app.get("/api/weather")
async def get_weather():
    """Get current weather data."""
    weather_data = await fetch_weather_data()
    return weather_data


@app.get("/api/dashboard")
async def get_dashboard():
    """Get all dashboard data in a single request."""
    traffic = await fetch_traffic_flow()
    weather = await fetch_weather_data()
    
    # Build API status
    traffic_status = "live" if TOMTOM_API_KEY else "mock"
    weather_status = "live" if (weather and weather.source == "live") else "mock"
    
    api_status = ApiStatus(
        traffic_status=traffic_status,
        weather_status=weather_status,
        traffic_source="TomTom" if TOMTOM_API_KEY else "None",
        weather_source="OpenWeatherMap" if OPENWEATHERMAP_API_KEY else "Mock Data",
        last_traffic_update=traffic.timestamp if traffic else None,
        last_weather_update=weather.timestamp if weather else None
    )
    
    return DashboardData(
        traffic=traffic,
        weather=weather,
        api_status=api_status,
        last_updated=datetime.now()
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=HOST, port=PORT)
