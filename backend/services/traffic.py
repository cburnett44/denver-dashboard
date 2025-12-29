"""Traffic data service using TomTom Traffic API."""
from datetime import datetime
from typing import Optional

from config import TOMTOM_API_KEY
from models import TrafficData


def get_traffic_tile_url() -> str:
    """
    Get TomTom traffic flow tiles URL template.
    
    This is the primary traffic display method - tiles overlay traffic colors
    on ALL roads without requiring per-segment API calls.
    
    Benefits:
    - No API calls per road segment (tiles are included in free tier)
    - Shows traffic on entire visible road network
    - Automatically covers I-25, I-70, C-470, and all other roads
    - Updates with each tile request (browser caches appropriately)
    
    Using relative0-dark style which works well on dark base maps:
    - Green = free flow (speed >= 75% of free-flow)
    - Yellow/Orange = moderate congestion (35-75% of free-flow)
    - Red = heavy congestion (15-35% of free-flow)
    - Dark red = near standstill (< 15% of free-flow)
    """
    if TOMTOM_API_KEY:
        # relative0-dark = relative speed coloring optimized for dark maps
        # Note: thickness parameter is NOT supported with relative0/relative0-dark styles
        return f"https://api.tomtom.com/traffic/map/4/tile/flow/relative0-dark/{{z}}/{{x}}/{{y}}.png?key={TOMTOM_API_KEY}"
    return ""


async def fetch_traffic_flow() -> Optional[TrafficData]:
    """
    Return traffic metadata.
    
    Note: Actual traffic visualization is done via tile layers in the frontend,
    not via segment data. This keeps API usage minimal.
    """
    return TrafficData(
        segments=[],  # Traffic is displayed via tiles, not segments
        timestamp=datetime.now(),
        source="tomtom-tiles" if TOMTOM_API_KEY else "none"
    )
