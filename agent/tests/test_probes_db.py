"""service_probes storage, latest/history queries and retention (feature-145, plan T2, T3, T11)."""
from __future__ import annotations

import time

import pytest

from agent import probes as pr
from agent.collector import DAY, Collector


def _row(ts, sid, status="online", latency=5, code=200):
    return {"ts": ts, "service_id": sid, "status": status, "latency_ms": latency, "http_status": code}


async def test_service_probes_table_created(db):
    cols = await db.query("PRAGMA table_info(service_probes)")
    names = {c["name"] for c in cols}
    assert {"ts", "service_id", "status", "latency_ms", "http_status"} <= names


async def test_insert_and_latest_returns_newest_per_service(db):
    now = int(time.time())
    await pr.insert_results(db, [_row(now - 60, "adguard"), _row(now, "adguard", "offline", None, 503),
                                 _row(now - 30, "nginx")])
    latest = {r["service_id"]: r for r in await pr.latest_status(db)}
    assert set(latest) == {"adguard", "nginx"}
    assert latest["adguard"]["ts"] == now
    assert latest["adguard"]["status"] == "offline"


async def test_service_without_rows_is_absent_from_latest(db):
    await pr.insert_results(db, [_row(100, "nginx")])
    assert [r["service_id"] for r in await pr.latest_status(db)] == ["nginx"]


async def test_history_filters_range_and_orders(db):
    await pr.insert_results(db, [_row(100, "nginx"), _row(200, "nginx"), _row(300, "nginx"),
                                 _row(200, "adguard")])
    rows = await pr.probe_history(db, "nginx", 150, 300)
    assert [r["ts"] for r in rows] == [200, 300]


async def test_history_cap_is_1000_rows(db):
    await pr.insert_results(db, [_row(i, "nginx") for i in range(1, 1101)])
    rows = await pr.probe_history(db, "nginx", 0, 2000)
    assert len(rows) == pr.HISTORY_LIMIT == 1000


async def test_empty_insert_is_a_no_op(db):
    await pr.insert_results(db, [])
    assert await db.scalar("SELECT COUNT(*) FROM service_probes") == 0


async def test_retention_deletes_rows_older_than_probe_retention_days(db, monkeypatch):
    from agent import collector as col_mod
    from agent.config import cfg
    import dataclasses

    monkeypatch.setattr(col_mod, "cfg", dataclasses.replace(cfg, probe_retention_days=14))
    now = int(time.time())
    await pr.insert_results(db, [_row(now - 15 * DAY, "nginx"), _row(now - 13 * DAY, "nginx")])
    await Collector(db, docker=None)._run_retention()
    remaining = [r["ts"] for r in await db.query("SELECT ts FROM service_probes ORDER BY ts")]
    assert remaining == [now - 13 * DAY]

async def test_history_cap_keeps_the_newest_rows(db):
    await pr.insert_results(db, [_row(i, "nginx") for i in range(1, 1101)])
    rows = await pr.probe_history(db, "nginx", 0, 2000)
    assert len(rows) == pr.HISTORY_LIMIT
    assert rows[-1]["ts"] == 1100          # the newest row is present
    assert rows[0]["ts"] == 101            # the oldest 100 were dropped
    assert [r["ts"] for r in rows] == sorted(r["ts"] for r in rows)  # still oldest first
