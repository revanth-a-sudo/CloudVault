#!/bin/bash

# CloudVault - Cloudflare Tunnel Deployment Script
# This script sets up Cloudflare Tunnel to expose your Flask app

set -e

echo "======================================"
echo "  CloudVault Cloudflare Deployment"
echo "======================================"
echo ""

# Check if cloudflared is installed
if ! command -v cloudflared &> /dev/null; then
    echo "[1/5] Installing cloudflared..."
    wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
    sudo dpkg -i cloudflared-linux-amd64.deb
    rm cloudflared-linux-amd64.deb
    echo "✓ cloudflared installed"
else
    echo "[1/5] cloudflared already installed"
fi

echo ""
echo "[2/5] Authenticating with Cloudflare..."
echo "A browser window will open. Please login to your Cloudflare account."
cloudflared tunnel login

echo ""
echo "[3/5] Creating tunnel..."
TUNNEL_NAME="cloudvault-$(date +%s)"
cloudflared tunnel create $TUNNEL_NAME

echo ""
echo "[4/5] Setting up tunnel configuration..."
TUNNEL_ID=$(cloudflared tunnel list | grep $TUNNEL_NAME | awk '{print $1}')

mkdir -p ~/.cloudflared

cat > ~/.cloudflared/config.yml <<EOF
tunnel: $TUNNEL_ID
credentials-file: /home/$USER/.cloudflared/$TUNNEL_ID.json

ingress:
  - hostname: cloudvault.your-domain.com
    service: http://localhost:8000
  - service: http_status:404
EOF

echo "✓ Configuration created at ~/.cloudflared/config.yml"
echo ""
echo "⚠️  IMPORTANT: Edit ~/.cloudflared/config.yml and replace 'cloudvault.your-domain.com' with your actual domain"
echo ""

echo "[5/5] Setting up DNS route..."
echo "Please enter your domain (e.g., cloudvault.example.com):"
read DOMAIN

cloudflared tunnel route dns $TUNNEL_NAME $DOMAIN

echo ""
echo "======================================"
echo "  Deployment Setup Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Start your Flask app: python3 app.py"
echo "2. In another terminal, run: cloudflared tunnel run $TUNNEL_NAME"
echo "3. Access your app at: https://$DOMAIN"
echo ""
echo "To run tunnel in background:"
echo "  cloudflared tunnel run $TUNNEL_NAME &"
echo ""
echo "To install as a service:"
echo "  sudo cloudflared service install"
echo "  sudo systemctl start cloudflared"
echo ""
