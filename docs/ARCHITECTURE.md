# AeroSync AI Architecture

## Data & Intelligence Flow
1. **Ingestion Layer:** Strava API imports raw activities into local SQLite storage.
2. **Persistence Layer:** SQLite stores workout metrics, biometric history, and athlete parameters.
3. **Reasoning Layer:** Vultr Serverless Inference (OpenAI-compatible DeepSeek) agent evaluates metrics, calculates power gaps, and generates structured digests.
4. **API Layer:** FastAPI exposes endpoints for telemetry, AI querying, and health verification.
5. **Presentation Layer:** React/Vite dashboard rendered via Tailwind CSS & Recharts.
