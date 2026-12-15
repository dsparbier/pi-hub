"""Background HTTP probes of the registered fleet services (feature-145).

``ProbeLoop`` runs as an asyncio task started from the FastAPI lifespan. Every
``cfg.probe_interval_s`` it probes each target in ``agent/probe_targets.json`` with a
HEAD request, at most ``cfg.probe_concurrency`` at a time, and writes one row per
target to ``service_probes``. A probe never raises: a refused connection is recorded
as ``offline``, a timeout as ``timeout``, and the other targets keep going.

Status rule (matches the browser probe, which counts any response as reachable):
  * any HTTP response below 500  -> ``online``
  * any HTTP response 500 or above -> ``offline`` (http_status kept)
  * connection refused / DNS failure / other error -> ``offline``
  * no answer within the timeout -> ``timeout``
"""
from __future__ import annotations

import asyncio
import json
import logging
import time
from pathlib import Path
from typing import Any, Awaitable, Callable, Sequence

import aiohttp

from .config import cfg

log = logging.getLogger("agent.probes")

TARGETS_PATH = Path(__file__).with_name("probe_targets.json")

STATUS_ONLINE = "online"
STATUS_OFFLINE = "offline"
STATUS_TIMEOUT = "timeout"

# Session factory: a zero-arg callable returning an aiohttp.ClientSession-like object.
SessionFactory = Callable[[], Any]


def load_targets(path: Path = TARGETS_PATH) -> list[dict[str, str]]:
    """Read the checked-in probe list: ``[{"id": ..., "url": ...}, ...]``."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return [{"id": str(t["id"]), "url": str(t["url"])} for t in data]


async def probe_one(
    session: Any,
    target: dict[str, str],
    timeout_s: float,
    clock: Callable[[], float] = time.time,
) -> dict[str, Any]:
    """Probe one target and return a ``service_probes`` row. Never raises."""
    started = time.perf_counter()
    ts = int(clock())
    try:
        async with session.head(
            target["url"],
            timeout=aiohttp.ClientTimeout(total=timeout_s),
            allow_redirects=False,
        ) as resp:
            latency = round((time.perf_counter() - started) * 1000)
            code = int(resp.status)
            status = STATUS_OFFLINE if code >= 500 else STATUS_ONLINE
            return {"ts": ts, "service_id": target["id"], "status": status,
                    "latency_ms": latency, "http_status": code}
    except (asyncio.TimeoutError, TimeoutError):
        return {"ts": ts, "service_id": target["id"], "status": STATUS_TIMEOUT,
                "latency_ms": None, "http_status": None}
    except Exception as exc:  # connection refused, DNS, TLS, bad URL, ...
        log.debug("probe %s failed: %s", target["id"], exc)
        return {"ts": ts, "service_id": target["id"], "status": STATUS_OFFLINE,
                "latency_ms": None, "http_status": None}


async def insert_results(db: Any, rows: Sequence[dict[str, Any]]) -> None:
    if not rows:
        return
    await db.executemany(
        "INSERT INTO service_probes (ts, service_id, status, latency_ms, http_status) "
        "VALUES (?, ?, ?, ?, ?)",
        [(r["ts"], r["service_id"], r["status"], r["latency_ms"], r["http_status"]) for r in rows],
    )


async def latest_status(db: Any) -> list[dict[str, Any]]:
    """Most recent row per service."""
    return await db.query(
        "SELECT p.ts, p.service_id, p.status, p.latency_ms, p.http_status "
        "FROM service_probes p "
        "JOIN (SELECT service_id, MAX(ts) AS mts FROM service_probes GROUP BY service_id) m "
        "ON p.service_id = m.service_id AND p.ts = m.mts "
        "ORDER BY p.service_id"
    )


HISTORY_LIMIT = 1000


async def probe_history(db: Any, service_id: str, ts_from: int, ts_to: int) -> list[dict[str, Any]]:
    """Rows for one service in ``[ts_from, ts_to]``, oldest first.

    When the range holds more than HISTORY_LIMIT rows, the newest HISTORY_LIMIT are returned
    (the oldest are dropped), so the latest state is never cut off.
    """
    rows = await db.query(
        "SELECT ts, service_id, status, latency_ms, http_status FROM service_probes "
        "WHERE service_id = ? AND ts >= ? AND ts <= ? ORDER BY ts DESC LIMIT ?",
        (service_id, ts_from, ts_to, HISTORY_LIMIT),
    )
    return list(reversed(rows))


class ProbeLoop:
    """Probes every target on a fixed interval until ``stop()``."""

    def __init__(
        self,
        db: Any,
        targets: list[dict[str, str]],
        *,
        interval_s: float,
        timeout_s: float,
        concurrency: int,
        session_factory: SessionFactory | None = None,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self.db = db
        self.targets = list(targets)
        self.interval_s = interval_s
        self.timeout_s = timeout_s
        self.concurrency = max(1, int(concurrency))
        self._session_factory = session_factory or (lambda: aiohttp.ClientSession())
        self._clock = clock
        self._task: asyncio.Task | None = None

    # -- one pass ---------------------------------------------------------
    async def run_once(self) -> list[dict[str, Any]]:
        """Probe all targets once, store the rows, and return them."""
        sem = asyncio.Semaphore(self.concurrency)
        session = self._session_factory()

        async def one(target: dict[str, str]) -> dict[str, Any]:
            async with sem:
                return await probe_one(session, target, self.timeout_s, self._clock)

        try:
            results = await asyncio.gather(*(one(t) for t in self.targets), return_exceptions=True)
        finally:
            close = getattr(session, "close", None)
            if close is not None:
                res = close()
                if asyncio.iscoroutine(res):
                    await res

        rows: list[dict[str, Any]] = []
        for target, res in zip(self.targets, results):
            if isinstance(res, BaseException):  # defensive: probe_one should not raise
                log.warning("probe %s crashed: %s", target["id"], res)
                res = {"ts": int(self._clock()), "service_id": target["id"],
                       "status": STATUS_OFFLINE, "latency_ms": None, "http_status": None}
            rows.append(res)
        await insert_results(self.db, rows)
        return rows

    # -- loop -------------------------------------------------------------
    def start(self) -> None:
        if self._task is None:
            self._task = asyncio.create_task(self._loop(), name="service-probes")

    async def stop(self) -> None:
        task, self._task = self._task, None
        if task is None:
            return
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    async def _loop(self) -> None:
        while True:
            try:
                await self.run_once()
            except asyncio.CancelledError:
                raise
            except Exception:
                log.exception("service probe pass failed")
            await asyncio.sleep(self.interval_s)


def make_loop(db: Any, *, session_factory: SessionFactory | None = None) -> ProbeLoop:
    """The loop the app runs, configured from ``cfg``."""
    return ProbeLoop(
        db,
        load_targets(),
        interval_s=cfg.probe_interval_s,
        timeout_s=cfg.probe_timeout_s,
        concurrency=cfg.probe_concurrency,
        session_factory=session_factory,
    )
