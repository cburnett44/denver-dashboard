#!/bin/bash
# Kiosk Mode Setup Script for Raspberry Pi
# This sets up the Pi to automatically display the dashboard on boot

set -e

echo "🖥️ Setting up Kiosk Mode for Denver Display"
echo "============================================"

# Install required packages
echo "📦 Installing required packages..."
sudo apt update
sudo apt install -y chromium-browser unclutter xdotool

# Disable screen blanking
echo "🔆 Disabling screen blanking..."
cat >> ~/.config/lxsession/LXDE-pi/autostart << 'EOF'
@xset s off
@xset -dpms
@xset s noblank
EOF

# Create autostart for kiosk
echo "🚀 Creating kiosk autostart..."
mkdir -p ~/.config/autostart

cat > ~/.config/autostart/denver-kiosk.desktop << 'EOF'
[Desktop Entry]
Type=Application
Name=Denver Display Kiosk
Exec=/home/pi/denver-display/kiosk-run.sh
EOF

# Create kiosk run script
cat > ~/denver-display/kiosk-run.sh << 'EOF'
#!/bin/bash

# Wait for docker and network
sleep 10

# Start the dashboard if not running
cd ~/denver-display
docker compose up -d

# Wait for service to be ready
until curl -s http://localhost:8000/api/health > /dev/null; do
    sleep 2
done

# Hide mouse cursor
unclutter -idle 0.5 -root &

# Start Chromium in kiosk mode
chromium-browser \
    --kiosk \
    --disable-restore-session-state \
    --disable-session-crashed-bubble \
    --disable-infobars \
    --noerrdialogs \
    --disable-translate \
    --no-first-run \
    --fast \
    --fast-start \
    --disable-features=TranslateUI \
    --disk-cache-dir=/dev/null \
    --overscroll-history-navigation=0 \
    http://localhost:8000
EOF

chmod +x ~/denver-display/kiosk-run.sh

echo "✅ Kiosk mode configured!"
echo ""
echo "The dashboard will automatically start in full-screen mode on reboot."
echo "To exit kiosk mode: Alt+F4 or connect via SSH"
echo ""
echo "Reboot to test: sudo reboot"
