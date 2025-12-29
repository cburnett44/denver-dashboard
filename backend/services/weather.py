"""Weather data service using OpenWeatherMap and NWS APIs."""
import httpx
from datetime import datetime
from typing import Optional, List
from cachetools import TTLCache

from config import (
    OPENWEATHERMAP_API_KEY,
    DENVER_LAT,
    DENVER_LON,
    WEATHER_CACHE_TTL
)
from models import WeatherData, WeatherCondition, WeatherAlert, RadarTile, HourlyForecast


# Cache for weather data
weather_cache = TTLCache(maxsize=10, ttl=WEATHER_CACHE_TTL)


async def fetch_current_weather() -> Optional[WeatherCondition]:
    """Fetch current weather conditions from OpenWeatherMap."""
    if not OPENWEATHERMAP_API_KEY:
        print("No OpenWeatherMap API key, using mock data")
        return get_mock_weather_condition()
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={
                    "lat": DENVER_LAT,
                    "lon": DENVER_LON,
                    "appid": OPENWEATHERMAP_API_KEY,
                    "units": "imperial"
                },
                timeout=10.0
            )
            
            print(f"OpenWeatherMap response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                return WeatherCondition(
                    temperature=data["main"]["temp"],
                    feels_like=data["main"]["feels_like"],
                    humidity=data["main"]["humidity"],
                    wind_speed=data["wind"]["speed"],
                    wind_direction=data["wind"].get("deg", 0),
                    description=data["weather"][0]["description"],
                    icon=data["weather"][0]["icon"],
                    visibility=data.get("visibility", 10000) / 1609.34  # Convert to miles
                )
            else:
                print(f"OpenWeatherMap error response: {response.text}")
    except Exception as e:
        print(f"Error fetching weather: {e}")
    
    return get_mock_weather_condition()


async def fetch_weather_alerts() -> List[WeatherAlert]:
    """Fetch weather alerts from NWS API."""
    alerts = []
    
    try:
        async with httpx.AsyncClient() as client:
            # NWS alerts for Denver area
            response = await client.get(
                f"https://api.weather.gov/alerts/active",
                params={
                    "point": f"{DENVER_LAT},{DENVER_LON}"
                },
                headers={
                    "User-Agent": "DenverDisplay/1.0 (contact@example.com)"
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                
                for feature in data.get("features", []):
                    props = feature.get("properties", {})
                    
                    try:
                        alert = WeatherAlert(
                            event=props.get("event", "Unknown"),
                            headline=props.get("headline", ""),
                            description=props.get("description", ""),
                            severity=props.get("severity", "Unknown"),
                            start=datetime.fromisoformat(props["effective"].replace("Z", "+00:00")),
                            end=datetime.fromisoformat(props["expires"].replace("Z", "+00:00"))
                        )
                        alerts.append(alert)
                    except Exception:
                        continue
                        
    except Exception as e:
        print(f"Error fetching weather alerts: {e}")
    
    return alerts


def get_radar_tile_url() -> str:
    """Get OpenWeatherMap radar tile URL template."""
    if OPENWEATHERMAP_API_KEY:
        return f"https://tile.openweathermap.org/map/precipitation_new/{{z}}/{{x}}/{{y}}.png?appid={OPENWEATHERMAP_API_KEY}"
    # Use RainViewer as free alternative
    return "https://tilecache.rainviewer.com/v2/radar/{timestamp}/256/{z}/{x}/{y}/2/1_1.png"


async def fetch_rainviewer_timestamps() -> List[dict]:
    """Fetch available radar timestamps from RainViewer."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.rainviewer.com/public/weather-maps.json",
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("radar", {}).get("past", [])
    except Exception as e:
        print(f"Error fetching RainViewer timestamps: {e}")
    
    return []


async def fetch_hourly_forecast() -> List[HourlyForecast]:
    """Fetch 24-hour hourly forecast from OpenWeatherMap."""
    if not OPENWEATHERMAP_API_KEY:
        print("No OpenWeatherMap API key, using mock hourly data")
        return get_mock_hourly_forecast()
    
    try:
        async with httpx.AsyncClient() as client:
            # Use 3.0 One Call API or fall back to 2.5 forecast
            response = await client.get(
                "https://api.openweathermap.org/data/2.5/forecast",
                params={
                    "lat": DENVER_LAT,
                    "lon": DENVER_LON,
                    "appid": OPENWEATHERMAP_API_KEY,
                    "units": "imperial",
                    "cnt": 8  # 8 x 3-hour periods = 24 hours
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                hourly = []
                
                for item in data.get("list", [])[:8]:
                    hourly.append(HourlyForecast(
                        time=datetime.fromtimestamp(item["dt"]),
                        temperature=item["main"]["temp"],
                        feels_like=item["main"]["feels_like"],
                        description=item["weather"][0]["description"],
                        icon=item["weather"][0]["icon"],
                        precipitation_chance=int(item.get("pop", 0) * 100),
                        wind_speed=item["wind"]["speed"]
                    ))
                
                return hourly
            else:
                print(f"OpenWeatherMap forecast error: {response.status_code}")
    except Exception as e:
        print(f"Error fetching hourly forecast: {e}")
    
    return get_mock_hourly_forecast()


def get_mock_hourly_forecast() -> List[HourlyForecast]:
    """Return mock hourly forecast data."""
    now = datetime.now()
    hourly = []
    temps = [42, 44, 46, 48, 47, 45, 43, 41]
    descs = ["partly cloudy", "cloudy", "light snow", "snow", "snow", "cloudy", "partly cloudy", "clear"]
    icons = ["02d", "04d", "13d", "13d", "13n", "04n", "02n", "01n"]
    
    for i in range(8):
        hourly.append(HourlyForecast(
            time=datetime.fromtimestamp(now.timestamp() + i * 3 * 3600),
            temperature=temps[i],
            feels_like=temps[i] - 4,
            description=descs[i],
            icon=icons[i],
            precipitation_chance=20 if "snow" in descs[i] else 5,
            wind_speed=8.0 + i
        ))
    
    return hourly


async def fetch_weather_data() -> Optional[WeatherData]:
    """Fetch complete weather data."""
    cache_key = "weather_data"
    
    if cache_key in weather_cache:
        return weather_cache[cache_key]
    
    current = await fetch_current_weather()
    alerts = await fetch_weather_alerts()
    hourly = await fetch_hourly_forecast()
    
    # Determine if we're using live or mock data
    is_live = OPENWEATHERMAP_API_KEY and current is not None
    source = "live" if is_live else "mock"
    
    # Get radar tile info
    radar_tiles = []
    if not OPENWEATHERMAP_API_KEY:
        # Use RainViewer for free radar
        timestamps = await fetch_rainviewer_timestamps()
        for ts in timestamps[-6:]:  # Last 6 frames
            radar_tiles.append(RadarTile(
                timestamp=datetime.fromtimestamp(ts["time"]),
                url_template=f"https://tilecache.rainviewer.com/v2/radar/{ts['path']}/256/{{z}}/{{x}}/{{y}}/2/1_1.png"
            ))
    
    weather_data = WeatherData(
        current=current,
        hourly=hourly,
        alerts=alerts,
        radar_tiles=radar_tiles,
        timestamp=datetime.now(),
        source=source
    )
    
    weather_cache[cache_key] = weather_data
    return weather_data


def get_mock_weather_condition() -> WeatherCondition:
    """Return mock weather data for testing."""
    return WeatherCondition(
        temperature=42.0,
        feels_like=38.0,
        humidity=45,
        wind_speed=8.5,
        wind_direction=270,
        description="partly cloudy",
        icon="02d",
        visibility=10.0
    )
