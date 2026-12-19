# AeroSync AI Experiments

This document tracks experiments, discoveries, failures, and evidence.

The purpose is to distinguish **what we know** from **what we assume**.

---

# Experiment 001 — Initial AI Query

**Question:**

> "What is my average power output on rides?"

**Expected:**

A database-backed calculation rather than an invented number.

**Result:**

Successful. The system generated and executed a database calculation and returned a verified result.

---

# Experiment 002 — Multi-Sport Classification

**Questions tested:**

- Sport breakdown
- Swimming volume
- Peak power activity

**Result:**

The deterministic tool architecture successfully separated Ride, VirtualRide, Swim, Run, and Walk activity types in the current dataset.

---

# Experiment 003 — Deterministic Tool Calling

**Hypothesis:**

Replacing unrestricted AI-generated SQL with predefined Python tools will make common fitness queries easier to verify.

**Result:**

Successful for the current regression cases. The architecture now routes supported questions through controlled functions.

**Remaining risk:**

The current tool set cannot answer every natural-language question. Date ranges and multi-tool comparisons are not yet fully supported.

---

# Current Data Health Baseline

The Day 2 dataset contained:

- 52 activities
- Ride, VirtualRide, Swim, Run, and Walk activity types
- Missing power and heart-rate values for a substantial portion of activities

This demonstrates why AeroSync must explicitly handle missing metrics rather than assuming every activity has identical telemetry.

---

# Future Experiments

## Product Validation

- Will athletes use natural-language queries repeatedly?
- Which questions are asked most often?
- Which features cause users to return?
- Will users pay for hosted AeroSync?

## AI Reliability

- Date-aware queries
- Multi-tool comparisons
- Ambiguous questions
- Missing-data handling
- Model-to-model accuracy comparisons

## Data Integrations

Evaluate additional sources only after the Strava pipeline is reliable.

Potential candidates:

- Garmin
- Zwift
- Wahoo
- TrainingPeaks
- Intervals.icu

## Infrastructure

Measure actual CPU, RAM, storage, latency, and API usage before upgrading the VPS.

---

# Experimental Rule

**Do not build assumptions. Test them.**

Every major product or architecture decision should have evidence behind it where practical.
