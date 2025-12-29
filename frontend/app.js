/**
 * Denver Dashboard - Main Application
 */

// Configuration
let config = {
    center: [39.7392, -104.9903],
    zoom: 11,
    traffic_tile_url: '',
    radar_tile_url: '',
    refresh_interval: 300000  // 5 minutes
};

// Map and layers
let map;
let trafficLayer;  // TomTom traffic tile layer
let weatherLayer;  // Weather radar layer

// Data
let dashboardData = null;

/**
 * Initialize the application
 */
async function init() {
    try {
        // Fetch configuration from backend
        await fetchConfig();
        
        // Initialize map
        initMap();
        
        // Fetch initial data
        await refreshData();
        
        // Hide loading screen
        document.getElementById('loading').classList.add('hidden');
        
        // Set up auto-refresh
        setInterval(refreshData, config.refresh_interval);
        
    } catch (error) {
        console.error('Initialization error:', error);
        document.querySelector('.loading-text').textContent = 'Error loading dashboard. Retrying...';
        setTimeout(init, 5000);
    }
}

/**
 * Fetch configuration from backend
 */
async function fetchConfig() {
    try {
        const response = await fetch('/api/config');
        if (response.ok) {
            const data = await response.json();
            config = { ...config, ...data };
        }
    } catch (error) {
        console.warn('Could not fetch config, using defaults:', error);
    }
}

/**
 * Initialize Leaflet map
 */
function initMap() {
    // Create map
    map = L.map('map', {
        center: config.center,
        zoom: config.zoom,
        zoomControl: false,
        attributionControl: true
    });
    
    // Add zoom control to bottom right
    L.control.zoom({ position: 'bottomright' }).addTo(map);
    
    // Dark base map (CartoDB Dark Matter)
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 19
    }).addTo(map);
    
    // Initialize traffic tile layer if API key available
    if (config.traffic_tile_url) {
        trafficLayer = L.tileLayer(config.traffic_tile_url, {
            opacity: 0.8,
            maxZoom: 18,
            updateWhenIdle: true,
            updateWhenZooming: false
        }).addTo(map);
    }
    
    // Initialize weather radar layer
    weatherLayer = L.layerGroup().addTo(map);
}

/**
 * Refresh all dashboard data
 */
async function refreshData() {
    try {
        const response = await fetch('/api/dashboard');
        if (response.ok) {
            dashboardData = await response.json();
            
            updateWeatherDisplay();
            updateForecastDisplay();
            updateApiStatus();
            updateLastUpdated();
        }
    } catch (error) {
        console.error('Error refreshing data:', error);
        updateApiStatusError();
    }
}

/**
 * Update weather display
 */
function updateWeatherDisplay() {
    if (!dashboardData?.weather) return;
    
    const weather = dashboardData.weather;
    const current = weather.current;
    
    // Update weather widget
    document.getElementById('weather-temp').textContent = `${Math.round(current.temperature)}°F`;
    document.getElementById('weather-desc').textContent = current.description;
    document.getElementById('weather-feels').textContent = `${Math.round(current.feels_like)}°`;
    document.getElementById('weather-humidity').textContent = `${current.humidity}%`;
    document.getElementById('weather-wind').textContent = `${Math.round(current.wind_speed)} mph`;
    document.getElementById('weather-visibility').textContent = `${current.visibility.toFixed(1)} mi`;
    
    // Update weather alerts
    const alertBanner = document.getElementById('alert-banner');
    if (weather.alerts && weather.alerts.length > 0) {
        const alert = weather.alerts[0];
        alertBanner.textContent = `⚠️ ${alert.event}: ${alert.headline}`;
        alertBanner.classList.add('active');
    } else {
        alertBanner.classList.remove('active');
    }
    
    // Update radar layer
    updateRadarLayer(weather.radar_tiles);
}

/**
 * Update 24-hour forecast display
 */
function updateForecastDisplay() {
    if (!dashboardData?.weather?.hourly) return;
    
    const hourly = dashboardData.weather.hourly;
    const forecastList = document.getElementById('forecast-list');
    
    // Clear existing forecast items
    forecastList.innerHTML = '';
    
    // Add forecast items
    hourly.forEach(item => {
        const time = new Date(item.time);
        const timeStr = time.toLocaleTimeString('en-US', { 
            hour: 'numeric',
            hour12: true 
        });
        
        const forecastItem = document.createElement('div');
        forecastItem.className = 'forecast-item';
        forecastItem.innerHTML = `
            <span class="forecast-time">${timeStr}</span>
            <span class="forecast-temp">${Math.round(item.temperature)}°F</span>
            <span class="forecast-desc">${item.description}</span>
            <span class="forecast-precip">${item.precipitation_chance}% 💧</span>
        `;
        
        forecastList.appendChild(forecastItem);
    });
}

/**
 * Update API status display
 */
function updateApiStatus() {
    if (!dashboardData?.api_status) return;
    
    const status = dashboardData.api_status;
    
    // Update traffic status
    const trafficStatusEl = document.getElementById('traffic-status');
    trafficStatusEl.textContent = status.traffic_status.toUpperCase();
    trafficStatusEl.className = `status-badge ${status.traffic_status}`;
    
    // Update weather status
    const weatherStatusEl = document.getElementById('weather-status');
    weatherStatusEl.textContent = status.weather_status.toUpperCase();
    weatherStatusEl.className = `status-badge ${status.weather_status}`;
}

/**
 * Update API status on error
 */
function updateApiStatusError() {
    const trafficStatusEl = document.getElementById('traffic-status');
    trafficStatusEl.textContent = 'ERROR';
    trafficStatusEl.className = 'status-badge error';
    
    const weatherStatusEl = document.getElementById('weather-status');
    weatherStatusEl.textContent = 'ERROR';
    weatherStatusEl.className = 'status-badge error';
}

/**
 * Update radar layer with tiles
 */
function updateRadarLayer(radarTiles) {
    weatherLayer.clearLayers();
    
    if (!radarTiles || radarTiles.length === 0) {
        // Use RainViewer as fallback
        fetch('https://api.rainviewer.com/public/weather-maps.json')
            .then(res => res.json())
            .then(data => {
                const latest = data.radar?.past?.slice(-1)[0];
                if (latest) {
                    const radarLayer = L.tileLayer(
                        `https://tilecache.rainviewer.com/v2/radar/${latest.path}/256/{z}/{x}/{y}/2/1_1.png`,
                        {
                            opacity: 0.5,
                            maxZoom: 18
                        }
                    );
                    weatherLayer.addLayer(radarLayer);
                }
            })
            .catch(console.error);
        return;
    }
    
    // Use the most recent radar tile
    const latestTile = radarTiles[radarTiles.length - 1];
    if (latestTile?.url_template) {
        const radarLayer = L.tileLayer(latestTile.url_template, {
            opacity: 0.5,
            maxZoom: 18
        });
        weatherLayer.addLayer(radarLayer);
    }
}

/**
 * Update last updated timestamp
 */
function updateLastUpdated() {
    const now = new Date();
    const timeStr = now.toLocaleTimeString('en-US', { 
        hour: 'numeric', 
        minute: '2-digit',
        hour12: true 
    });
    document.getElementById('last-updated').textContent = `Updated ${timeStr}`;
}

// Initialize on load
document.addEventListener('DOMContentLoaded', init);
