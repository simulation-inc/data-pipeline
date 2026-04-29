# Simulation Inc. — Data Pipeline

The ingestion and aggregation pipeline for Simulation Inc.'s analytics platform. Receives clickstream and event data from `api`, processes it through Kafka, and lands aggregates in Postgres for the customer-facing dashboard.

## Layout

- `pipeline/` — Kafka consumers and Spark jobs
- `docs/` — design docs and proposals

## Open work

See the GitHub issues, in particular the open proposal to switch from exact counts to **HyperLogLog** for daily unique visitor cardinality estimation.

## Local dev

```bash
docker compose up -d   # starts Kafka, Redis, Postgres
poetry install
poetry run python -m pipeline.dev
```
