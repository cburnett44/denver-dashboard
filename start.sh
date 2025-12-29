#!/bin/bash
# Denver Display Dashboard - Startup Script for Raspberry Pi

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🏔️ Denver Display Dashboard"
echo "============================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Installing..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    rm get-docker.sh
    echo "✅ Docker installed. Please log out and back in, then run this script again."
    exit 0
fi

# Check if docker compose is available
if ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose not found. Please install Docker Compose."
    exit 1
fi

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "   Edit .env to add your API keys (optional)"
fi

# Build and start
echo "🔨 Building and starting containers..."
docker compose up -d --build

# Wait for health check
echo "⏳ Waiting for service to be healthy..."
sleep 5

# Check if service is running
if curl -s http://localhost:8000/api/health > /dev/null; then
    echo "✅ Denver Display Dashboard is running!"
    echo ""
    echo "   Open in browser: http://localhost:8000"
    echo "   Or from another device: http://$(hostname -I | awk '{print $1}'):8000"
    echo ""
    echo "   To view logs: docker compose logs -f"
    echo "   To stop: docker compose down"
else
    echo "⚠️ Service may still be starting. Check logs with: docker compose logs -f"
fi
