"""Data models for Denver Display dashboard."""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class TrafficSegment(BaseModel):
    """Represents a traffic segment on the map."""
    coordinates: List[List[float]]  # [[lon, lat], ...]
    speed: float  # Current speed in mph
    free_flow_speed: float  # Free flow speed in mph
    travel_time: float  # Current travel time in seconds
    delay: float  # Delay in seconds
    road_name: Optional[str] = None
    congestion_level: str  # "free", "light", "moderate", "heavy", "severe"


class TrafficData(BaseModel):
    """Traffic data for the Denver metro area."""
    segments: List[TrafficSegment]
    timestamp: datetime
    source: str = "tomtom"


class WeatherCondition(BaseModel):
    """Current weather conditions."""
    temperature: float  # Fahrenheit
    feels_like: float
    humidity: int
    wind_speed: float
    wind_direction: int
    description: str
    icon: str
    visibility: float


class HourlyForecast(BaseModel):
    """Hourly weather forecast."""
    time: datetime
    temperature: float
    feels_like: float
    description: str
    icon: str
    precipitation_chance: int  # Percentage
    wind_speed: float


class WeatherAlert(BaseModel):
    """Weather alert/warning."""
    event: str
    headline: str
    description: str
    severity: str
    start: datetime
    end: datetime


class RadarTile(BaseModel):
    """Weather radar tile information."""
    timestamp: datetime
    url_template: str


class WeatherData(BaseModel):
    """Weather data including current conditions and radar."""
    current: WeatherCondition
    hourly: List[HourlyForecast] = []
    alerts: List[WeatherAlert] = []
    radar_tiles: List[RadarTile] = []
    timestamp: datetime
    source: str = "live"  # "live" or "mock"


class ApiStatus(BaseModel):
    """API health and status information."""
    traffic_status: str  # "live", "mock", "error"
    weather_status: str  # "live", "mock", "error"
    traffic_source: str
    weather_source: str
    last_traffic_update: Optional[datetime] = None
    last_weather_update: Optional[datetime] = None


class DashboardData(BaseModel):
    """Combined dashboard data."""
    traffic: Optional[TrafficData] = None
    weather: Optional[WeatherData] = None
    api_status: Optional[ApiStatus] = None
    last_updated: datetime
