# CloudVault Deployment Guide

## Option 1: Cloudflare Tunnel (Recommended - No Code Changes)

Cloudflare Tunnel allows you to expose your local Flask application through Cloudflare's network without opening ports or changing your code.

### Prerequisites
- A Cloudflare account (free tier works)
- Your Flask app running locally

### Installation Steps

1. **Install Cloudflare Tunnel (cloudflared)**
   ```bash
   # Download and install cloudflared
   wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
   sudo dpkg -i cloudflared-linux-amd64.deb
   ```

2. **Authenticate with Cloudflare**
   ```bash
   cloudflared tunnel login
   ```
   This will open a browser window to authenticate.

3. **Create a Tunnel**
   ```bash
   cloudflared tunnel create cloudvault
   ```
   This creates a tunnel and generates credentials.

4. **Create Tunnel Configuration**
   Create a config file at `~/.cloudflared/config.yml`:
   ```yaml
   tunnel: cloudvault
   credentials-file: /home/rev/.cloudflared/<TUNNEL-ID>.json
   
   ingress:
     - hostname: cloudvault.yourdomain.com
       service: http://localhost:8000
     - service: http_status:404
   ```

5. **Route DNS to Tunnel**
   ```bash
   cloudflared tunnel route dns cloudvault cloudvault.yourdomain.com
   ```

6. **Run the Tunnel**
   ```bash
   cloudflared tunnel run cloudvault
   ```

### Quick Deploy Script
I'll create a deployment script for you.

---

## Option 2: Deploy to Railway (Better for Flask + MySQL)

Railway is a modern platform that natively supports Flask and MySQL.

### Installation Steps

1. **Install Railway CLI**
   ```bash
   npm install -g @railway/cli
   # or
   curl -fsSL https://railway.app/install.sh | sh
   ```

2. **Login to Railway**
   ```bash
   railway login
   ```

3. **Initialize Project**
   ```bash
   cd /home/rev/CloudVault
   railway init
   ```

4. **Add MySQL Database**
   ```bash
   railway add mysql
   ```

5. **Deploy**
   ```bash
   railway up
   ```

Railway will automatically detect your Flask app and deploy it.

---

## Option 3: Deploy to Render (Free Tier Available)

1. **Install Render CLI**
   ```bash
   pip install render-cli
   ```

2. **Create `render.yaml`** (I'll create this for you)

3. **Deploy via Git**
   - Push your code to GitHub
   - Connect Render to your repository
   - Render will auto-deploy

---

## Recommended Approach

For **CloudVault**, I recommend:
1. **Development/Testing**: Use Cloudflare Tunnel (Option 1)
2. **Production**: Use Railway or Render (Options 2-3) for better database support

Would you like me to set up any of these options?
