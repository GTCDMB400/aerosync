# AeroSync AI API Documentation

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Health check endpoint (`{"status": "online"}`) |
| `GET` | `/athlete/profile` | Retrieves current biometric & FTP parameters |
| `POST` | `/athlete/profile` | Updates athlete parameters |
| `GET` | `/athlete/digest?days=7` | Generates AI weekly summary & raw telemetry breakdown |
| `POST` | `/query` | Executes natural language queries against Gemini AI agent |
