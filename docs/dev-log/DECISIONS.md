# AeroSync AI Engineering Decisions

This document records important technical decisions and the reasoning behind them.

---

## SQLite First

**Date:** August 2026

**Decision:** Use SQLite for the MVP.

**Reason:**

The current prototype is single-user and does not need a database server. SQLite keeps the system simple and lightweight while the core product is being validated.

**Future:**

Move to PostgreSQL when multi-user support, concurrent writes, or operational requirements justify it.

---

## Gemini API First

**Decision:** Use Gemini as the initial intelligence provider.

**Reason:**

It allows fast iteration while the project focuses on validating the data-querying experience.

**Future:**

Evaluate additional hosted models and local models based on accuracy, cost, latency, privacy, and terms of use.

---

## Deterministic Tools Instead of Arbitrary Text-to-SQL

**Date:** Day 2

**Decision:** Gemini selects predefined Python tools instead of directly generating arbitrary SQL for the MVP.

**Reason:**

The original Text-to-SQL concept creates a large correctness surface. Deterministic tools make calculations easier to test, constrain database access, and reduce the risk of fabricated metrics.

**Trade-off:**

The system currently supports fewer question types. The tool suite must expand carefully as new analytical requirements are validated.

---

## Python Backend

**Decision:** Use Python for ingestion, database operations, and the initial AI agent.

**Reason:**

Python has strong ecosystems for REST APIs, data processing, SQLite, testing, and AI integration.

---

## Validate Before Scaling

**Decision:** Do not move to a large production architecture simply because it is technically possible.

**Reason:**

AeroSync is still validating whether athletes will use and pay for the product. Infrastructure should grow in response to measured usage and product demand.
