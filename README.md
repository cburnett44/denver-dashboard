# Denver Display Dashboard

A real-time dashboard for Denver, Colorado displaying traffic conditions, weather radar, and airport delays. Designed to run on a Raspberry Pi Zero 2 W in a containerized environment.

![Dashboard Preview](docs/preview.png)

## Features

- 🚗 **Live Traffic Overlay** - Real-time traffic conditions on major Denver highways (I-25, I-70, I-225, US-36, C-470)
- 🌧️ **Weather Radar** - Animated precipitation radar overlay using RainViewer (free) or OpenWeatherMap
- ✈️ **Airport Delays** - DEN (Denver International) arrival and departure delay information
- 🌡️ **Current Weather** - Temperature, humidity, wind, and visibility
- ⚠️ **Weather Alerts** - NWS weather warnings and advisories
- 📱 **Responsive Design** - Works on displays of all sizes
- 🐳 **Docker Ready** - Optimized for Raspberry Pi Zero 2 W

## Quick Start

### Using Docker (Recommended)

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd denver-display
   ```

2. Copy and configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env to add your API keys (optional)
   ```

3. Build and run:
   ```bash
   docker compose up -d
   ```

4. Open in browser: `http://localhost:8000`

### Without Docker

1. Create a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```

3. Run the server:
   ```bash
   cd backend
   python main.py
   ```

## API Keys (Optional)

The dashboard works with mock/free data out of the box. For real-time data, configure these optional API keys:

### TomTom Traffic API
- Sign up at [developer.tomtom.com](https://developer.tomtom.com/)
- Free tier includes 2,500 requests/day
- Enables real traffic flow tiles and segment data

### OpenWeatherMap API
- Sign up at [openweathermap.org](https://openweathermap.org/api)
- Free tier includes 1,000 calls/day
- Enables current weather and radar tiles

Without API keys:
- Traffic uses realistic mock data for major Denver highways
- Weather radar uses [RainViewer](https://www.rainviewer.com/) (free, no key required)
- Weather conditions use mock data
- Airport delays use FAA public data (no key required)

## Raspberry Pi Zero 2 W Setup

### Requirements
- Raspberry Pi Zero 2 W with Raspberry Pi OS (64-bit recommended)
- MicroSD card (8GB+)
- Display (HDMI or DSI)
- Power supply

### Installation

1. Install Docker:
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   sudo usermod -aG docker $USER
   ```

2. Clone and run:
   ```bash
   git clone <repository-url>
   cd denver-display
   docker compose up -d
   ```

3. Set up auto-start on boot:
   ```bash
   sudo systemctl enable docker
   ```

4. Configure kiosk mode for full-screen display:
   ```bash
   # Install Chromium if not present
   sudo apt install chromium-browser

   # Create autostart script
   mkdir -p ~/.config/autostart
   cat > ~/.config/autostart/denver-display.desktop << EOF
   [Desktop Entry]
   Type=Application
   Name=Denver Display
   Exec=chromium-browser --kiosk --disable-restore-session-state http://localhost:8000
   EOF
   ```

### Resource Usage

Optimized for Pi Zero 2 W (512MB RAM):
- Container memory limit: 256MB
- Minimal dependencies
- Efficient caching of API responses

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /` | Dashboard UI |
| `GET /api/health` | Health check |
| `GET /api/config` | Frontend configuration |
| `GET /api/traffic` | Traffic data |
| `GET /api/weather` | Weather data |
| `GET /api/airport` | Airport delay data |
| `GET /api/dashboard` | Combined data |

## Architecture

```
denver-display/
├── backend/
│   ├── main.py           # FastAPI application
│   ├── config.py         # Configuration
│   ├── models.py         # Pydantic models
│   └── services/
│       ├── traffic.py    # TomTom traffic API
│       ├── weather.py    # OpenWeatherMap + NWS APIs
│       └── airport.py    # FAA airport status API
├── frontend/
│   ├── index.html        # Dashboard UI
│   └── app.js            # Frontend JavaScript
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

## Data Sources

- **Traffic**: TomTom Traffic API (or mock data)
- **Weather Conditions**: OpenWeatherMap API (or mock data)
- **Weather Radar**: RainViewer (free) or OpenWeatherMap
- **Weather Alerts**: National Weather Service API (free)
- **Airport Delays**: FAA Airport Status API (free)

## Customization

### Changing Location

Edit `backend/config.py`:

```python
# Your city coordinates
DENVER_LAT = 39.7392
DENVER_LON = -104.9903
DENVER_BOUNDS = {
    "north": 40.0,
    "south": 39.5,
    "east": -104.6,
    "west": -105.3
}

# Your airport code
DEN_AIRPORT_CODE = "DEN"
```

### Styling

The dashboard uses a dark theme optimized for always-on displays. Customize colors in `frontend/index.html` CSS section.

## License

MIT License - see LICENSE file for details.
