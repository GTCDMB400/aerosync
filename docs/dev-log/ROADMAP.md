# AeroSync AI Roadmap

The roadmap is intentionally staged. The project should prove usefulness before adding production complexity.

---

# Phase 0 — Foundation

**Status: Complete**

- Project concept defined
- Development log established
- Apache License 2.0 selected for the repository's released work
- Initial architecture documented
- Security principles documented

---

# Phase 1 — Data Ingestion MVP

**Status: Complete / ongoing refinement**

- Strava OAuth authentication
- Historical activity import
- SQLite storage
- Pagination through activity history
- Upsert behavior
- Basic multi-sport support
- Data-health auditing

### Success condition

AeroSync can reliably reproduce the user's imported activity history in its local database.

---

# Phase 2 — Reliable AI Query Engine

**Status: In progress**

- Gemini integration
- Deterministic tool calling
- Controlled database functions
- Regression test matrix
- Missing-data safeguards

### Next targets

- Date-aware tools
- More analytical functions
- Multi-tool execution
- Better error handling
- Stronger automated tests

### Success condition

Common natural-language questions produce answers that can be traced back to deterministic calculations.

---

# Phase 3 — Web Application Foundation

**Status: Planned**

- FastAPI service
- `/health` endpoint
- Query API
- Authentication architecture
- Webhook endpoint design
- Basic web interface

### Success condition

A user can interact with AeroSync through a browser rather than a terminal.

---

# Phase 4 — Automated Synchronization

**Status: Planned**

- Strava webhook verification
- Activity event handling
- Background ingestion
- Retry and failure handling
- Incremental synchronization

### Success condition

New activities can enter AeroSync without manually running an ingestion script.

---

# Phase 5 — Product Validation

**Status: Planned**

Before building a large platform, test with a small group of real users.

Measure:

- Activation
- Weekly usage
- Most common questions
- Retention
- Accuracy complaints
- Willingness to pay

### Success condition

Evidence that athletes repeatedly use AeroSync because it solves a problem they care about.

---

# Phase 6 — Multi-Platform Data

**Status: Planned**

Potential integrations:

- Garmin
- Zwift
- Wahoo
- TrainingPeaks
- Intervals.icu

Integrations should be prioritized according to user demand and API feasibility rather than building a long list for its own sake.

---

# Phase 7 — Commercial SaaS

**Status: Future**

Only after product validation:

- Hosted accounts
- Subscription billing
- Usage limits
- Customer support processes
- Privacy/data deletion workflows
- PostgreSQL
- Background workers
- Production monitoring

Possible future customer groups:

- Individual endurance athletes
- Coaches
- Training squads
- Teams

---

# Long-Term Vision

AeroSync could eventually become a cross-platform fitness intelligence layer combining cycling, running, swimming, strength, and recovery data.

The long-term goal is not simply to create another dashboard. It is to make an athlete's historical data conversational, searchable, explainable, and useful.

---

# Roadmap Rule

**Demand determines complexity.**

Do not build a feature merely because it is technically interesting. Build it because evidence shows it improves the product.
