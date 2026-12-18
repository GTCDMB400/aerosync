# AeroSync AI Deployment Guide

## Production Setup
- **OS:** Ubuntu Linux (Vultr VPS)
- **Backend:** `python3 -m uvicorn main:app --host 0.0.0.0 --port 8000`
- **Frontend:** Vite production build (`npm run build`) served via preview or Nginx.
- **Reverse Proxy:** Nginx proxying port 80/443 to internal services.
