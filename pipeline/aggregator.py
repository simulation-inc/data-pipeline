"""Daily aggregation jobs.

Currently uses exact counts via Postgres `COUNT(DISTINCT user_id)`. This does
not scale past ~10M daily events; see the open proposal to migrate to
HyperLogLog.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class DailyUniques:
    date: str
    customer_id: str
    unique_visitors: int


def aggregate_uniques_exact(events: list[dict]) -> list[DailyUniques]:
    """Compute daily unique visitors per customer, exactly.

    Memory grows with cardinality; not suitable for very large customers.
    """
    by_key: dict[tuple[str, str], set[str]] = {}
    for ev in events:
        key = (ev["date"], ev["customer_id"])
        by_key.setdefault(key, set()).add(ev["user_id"])
    return [
        DailyUniques(date=date, customer_id=cid, unique_visitors=len(visitors))
        for (date, cid), visitors in sorted(by_key.items())
    ]
