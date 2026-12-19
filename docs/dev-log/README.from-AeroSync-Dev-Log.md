# AeroSync AI

> A local-first fitness intelligence platform designed to help athletes understand, search, and analyze their own training data.

## What Is AeroSync?

AeroSync AI is being developed around a simple idea:

**Athletes should be able to ask questions about their own training history and receive answers grounded in their actual data.**

Training data is increasingly fragmented across services such as Strava, Garmin, Zwift, Wahoo, TrainingPeaks, and Intervals.icu. AeroSync is intended to become a data and intelligence layer across those ecosystems rather than another replacement dashboard.

Example questions:

> "How many kilometers did I swim in July?"

> "What was my highest average power on a VirtualRide?"

> "How has my cycling volume changed over the last three months?"

The system should answer from verified data rather than inventing metrics.

---

# Repository Purpose

This repository is currently the **AeroSync development log and project documentation repository**.

It records:

- Architecture decisions
- Database design
- Security decisions
- Experiments
- Roadmap and product vision
- Day-by-day engineering progress

The working MVP is currently being developed and tested separately on a Vultr Ubuntu VPS.

---

# Current Status

**Version:** `v0.2.0-alpha`

## Implemented

- Strava OAuth authentication
- Historical Strava activity ingestion
- SQLite activity database
- Multi-sport activity storage
- Gemini API integration
- Deterministic Gemini function/tool calling
- Verified Python database tools
- Basic data-health auditing
- Regression test matrix
- Environment-variable secret management

## Not Yet Implemented

- Public web application
- User accounts
- Multi-user architecture
- PostgreSQL production database
- Automated Strava webhook synchronization
- Date-aware query tools
- Multi-tool query planning
- Persistent chat history
- Payments/subscriptions
- Additional fitness-platform integrations

These are planned rather than current capabilities.

---

# Current MVP Architecture

```text
User Question
      |
      v
CLI Agent
      |
      v
Gemini Flash
      |
      v
Tool Selection
      |
      v
Verified Python Tool
      |
      v
SQLite Database
      |
      v
Verified Result
      |
      v
Gemini Response Synthesis
      |
      v
Human-readable Answer
```

The important architectural decision is that Gemini does **not** directly generate arbitrary SQL in the current MVP. It selects predefined tools that execute controlled, parameterized database operations.

---

# Technology Stack

## Current MVP

- Python
- SQLite
- Strava V3 API
- Google Gemini API / `google-genai`
- `python-dotenv`
- Ubuntu VPS

## Planned Production Stack

- FastAPI
- PostgreSQL
- Redis/background workers where justified
- Docker
- Nginx
- Web frontend
- Additional fitness APIs

The production stack will only be introduced when validation shows that the extra complexity is necessary.

---

# Core Product Principle

AeroSync is **not** intended to become another generic fitness dashboard.

The core product question is:

> **Can an athlete have a reliable conversation with their own long-term training data?**

Accuracy, transparency, privacy, and data ownership are therefore more important than visual complexity during the MVP phase.

---

# Long-Term Vision

Potential integrations include:

- Strava
- Garmin
- Zwift
- Wahoo
- TrainingPeaks
- Intervals.icu

Potential capabilities include:

- Cross-sport analytics
- AI-assisted training analysis
- Coach/team workspaces
- Long-term performance analysis
- Proactive training insights
- Advanced visualization

These are product goals, not promises that every integration or feature will be built.

---

# Development Philosophy

AeroSync is being built experimentally and incrementally.

The project prioritizes:

1. Validate the problem.
2. Build the smallest useful system.
3. Test accuracy with real data.
4. Document failures and decisions.
5. Add complexity only when justified.
6. Validate demand before significant infrastructure spending.

The first meaningful milestone is not a large codebase. It is an athlete asking a difficult question about their training history and receiving an answer they can verify and trust.

---

# License

Unless otherwise stated, all source code, documentation, designs, and other original materials in this repository are proprietary to their respective copyright holders. All rights reserved.

No license is granted to use, copy, modify, distribute, or commercially exploit these materials without prior written permission from the applicable copyright holder.

Third-party dependencies, libraries, assets, and services remain subject to their respective licenses and terms.

Any file or directory containing an explicit license notice is governed by that notice to the extent specified therein.

For licensing inquiries or permission requests, please contact the project maintainers.
