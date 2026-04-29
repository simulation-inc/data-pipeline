# Proposal: Migrate daily uniques to HyperLogLog

**Author:** Mike Chen · **Status:** Proposed · **Last updated:** 2026-04-12

## Problem

The current daily uniques aggregator (`pipeline/aggregator.py:aggregate_uniques_exact`) holds a Python `set` per `(date, customer_id)` and computes `len()`. At our top customer's traffic level (~14 M daily events), this OOMs the executor about once a week.

We've also seen the dashboard query — `SELECT COUNT(DISTINCT user_id) FROM events WHERE date = ...` — start to time out under load. Postgres has to materialize the distinct set on disk, which thrashes shared buffers and slows down everything else hitting the same table.

## Proposed approach

Move to **Redis HyperLogLog** (`PFADD` / `PFCOUNT`) for unique-visitor counting:

- Each `(date, customer_id)` becomes a single Redis HLL key.
- Ingestion writes `PFADD <key> <user_id>` for every event.
- The dashboard reads `PFCOUNT <key>` instead of running a Postgres aggregation.

Standard HLL parameters give us about **0.81% standard error** on cardinality estimates, with a fixed **12 KB** of memory per key regardless of the true cardinality.

## Open questions

1. Is 0.81% error acceptable for the customer-facing analytics dashboard?
2. Do we need an exact reconciliation job (nightly batch over the raw event log) to validate the HLL counts and reassure customers?
3. At our scale (~50 K active customers × ~365 daily keys retained), Redis memory comes out to ~220 GB. Is that within budget, or do we need to tier older days off to a slower store?

cc @li-ming, @mike-chen, @huang-jie
