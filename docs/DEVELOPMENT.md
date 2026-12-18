# AeroSync AI Development Setup

```bash
# Backend setup
cd /opt/aerosync
python3 -m uvicorn main:app --reload --port 8000

# Frontend setup
cd /opt/aerosync/frontend
npm install
npm run dev
