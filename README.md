# Tacheon × Smacient — Data & AI Product Engineer Assessment

**Submitted by:** Anbumani V 
**Date:** 28/05/2026  
**Email:** anbumanivenkatesan0908@gmail.com

---

## Overview

This repository contains my submission for the Data & AI Product Engineer assessment.
It consists of two tasks completed within the 4-day window:

| Task | What It Is | Folder |
|------|-----------|--------|
| Task 1 | Product Scoping — designing a marketing performance tool | `task-1/` |
| Task 2 | Pipeline Building — automated weather data pipeline to BigQuery | `task-2/` |

---

## Repository Structure

```
tacheon-assessment/
├── README.md                  ← you are here
├── .gitignore                 ← keeps secret keys out of GitHub
│
├── task-1/
│   └── product-brief.md       ← full product scoping document
│
└── task-2/
    ├── pipeline.py            ← main Python pipeline script
    ├── queries.sql            ← SQL summary queries for BigQuery
    ├── requirements.txt       ← Python dependencies
    └── README.md              ← Task 2 detailed documentation
```

---

## Task 1: Product Scoping

### The Problem
A marketing technology team supporting multiple brands has no consistent way to answer the question:
*"How is our marketing performing across channels right now, and where should we be focusing?"*

Every answer requires manual effort, looks different each time, and depends on one person knowing where to look.

### What I Scoped
An internal marketing performance snapshot tool — a single-screen view that shows channel-level metrics, period-over-period comparison, and one clear "focus signal" for the brand being reviewed.

### Key Decisions
- **Internal team first, clients later** — solving the immediate pain cleanly before adding access control complexity
- **Fixed time periods over custom date pickers** — reduces UI complexity without losing usefulness
- **No AI recommendations in v1** — data quality and trust must be established before layering inference on top
- **Explicit failure states** — if a data source is unavailable, the tool says so rather than showing stale data silently

→ Full brief, scope, and reasoning in [`task-1/product-brief.md`](task-1/product-brief.md)

---

## Task 2: Pipeline Building

### What It Does
A Python pipeline that:
1. Fetches hourly weather data for Chennai from the [Open-Meteo API](https://open-meteo.com/) (free, no API key required)
2. Transforms the raw nested JSON into a clean tabular format with derived fields
3. Loads the data into a BigQuery table

### Why Open-Meteo
- No API key needed — eliminates setup friction
- Returns structured nested JSON, good for demonstrating real transformation work
- Weather data has natural analytical value (temperature trends, rainfall patterns)
- Conceptually relevant to marketing: weather vs campaign performance is a real analytical use case

### Derived Fields Added
| Field | Logic |
|---|---|
| `temperature_category` | Cold / Mild / Warm / Hot based on °C thresholds |
| `weather_description` | Human-readable label from WMO weather code |
| `is_rainy` | Boolean flag — true if precipitation > 0mm |

### How to Run
```bash
cd task-2
pip install -r requirements.txt
python pipeline.py
```

→ Full setup instructions in [`task-2/README.md`](task-2/README.md)

### Production Thinking (Summary)
- **Scheduling:** Google Cloud Scheduler triggering a Cloud Run Job on a daily cron
- **Failure detection:** Cloud Monitoring alert on failed job executions → Slack/email notification
- **Scaling to 10x:** Switch to incremental loading with a timestamp watermark, stage via GCS Parquet files before loading, add pre-load data quality checks

---

## Commit History

I started this repository on Day 1 before writing any code and committed regularly throughout.
Each commit message describes what changed and why — the history reflects my actual working process,
not a cleaned-up final push.

---

## If I Had More Time

- Record a Loom walkthrough for both tasks
- Add unit tests for the pipeline transformation logic
- Build a rough wireframe for the Task 1 tool to complement the written brief
- Parameterise the pipeline city via CLI argument instead of editing the config directly

---

## Contact

Anbumani V
anbumanivenkatesan0908@gmail.com 
LinkedIn - https://www.linkedin.com/in/anbumani-v-792539274/
