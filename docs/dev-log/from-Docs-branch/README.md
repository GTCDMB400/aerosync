# AeroSync AI

> A local-first AI fitness intelligence platform that helps athletes understand their own training data.

## Overview

Modern athletes generate huge amounts of performance data through platforms like Strava, Garmin, Zwift, and TrainingPeaks.

However, this data is fragmented across different ecosystems, and athletes often cannot easily answer deeper questions about their own history.

AeroSync AI aims to solve this by creating a personal fitness knowledge base where athletes can ask questions about their training data using AI.

Example:

> "Why was my cycling performance better in June compared to March?"

AeroSync analyzes historical training data and provides an explanation.

---

# Current Status

## MVP Progress

✅ Strava API integration  
✅ OAuth authentication  
✅ Historical activity import  
✅ SQLite biometric database  
✅ Gemini AI query engine  
✅ Natural language questions  

## Currently Building

🚧 Web interface  
🚧 Better analytics  
🚧 More fitness integrations  
🚧 User accounts  

---

# Architecture

```
Fitness Platform APIs
          |
          v
Data Ingestion Layer
          |
          v
Personal Fitness Database
          |
          v
AI Analysis Engine
          |
          v
Natural Language Interface
```

---

# Technology Stack

## Backend

- Python
- FastAPI

## Database

- SQLite (MVP)
- PostgreSQL (future)

## AI

- Google Gemini API

## Infrastructure

- Ubuntu VPS
- Docker
- Nginx

---

# Current MVP Goal

The first goal is simple:

> Allow an athlete to ask questions about their own training history and receive accurate answers.

Example:

Question:

"How many kilometers did I ride last year?"

Answer:

"Your total cycling distance was XXXX km."

---

# Long-Term Vision

Future versions may support:

- Garmin
- Zwift
- Wahoo
- TrainingPeaks
- Intervals.icu

Possible features:

- AI training assistant
- Coach dashboards
- Performance prediction
- Cross-sport analytics

---

# Philosophy

AeroSync AI is not designed to replace fitness platforms.

It is designed to give athletes ownership and understanding of their own data.
