"""
Central log streaming for pi-hub-agent's own WARNING-and-above records (feature-552).

The records go to the Pi-Hub log ingest (DR-0053), not DEV-Hub. The ingest takes the log-source
token in the FIRST frame only (DR-0056); the token is never put in the URL. Every record carries
`source: "pi-hub-agent"` so Pi-Hub triage ([550] Pi-Hub triage: file candidate log errors as DEV-Hub bugs) can leave Pi-Hub's own records out.

Configuration (see config.py): PI_HUB_LOG_URL (ws:// or wss://) and PI_HUB_LOG_TOKEN. Streaming
runs only when enabled AND both are set. A rejected token stops the stream; it is not retried
with the same token.

Records are mirrored from logging at the configured level, as before. The agent's own console
logging (`docker logs`) is unchanged.
"""
import asyncio
import json
import logging
import queue
from datetime import datetime, timezone

import websockets
from websockets.exceptions import ConnectionClosed, InvalidStatus

from . import dev_hub_settings
from .config import cfg

logger = logging.getLogger("agent.dev_hub_stream")

_SOURCE_NAME = "pi-hub-agent"
_QUEUE_MAXSIZE = 500  # this agent logs far less than the FastAPI apps
_RECONNECT_SECONDS = 5
_QUEUE_WAIT_S = 0.5  # bounded queue wait; stop() waits this long so an orphaned worker cannot take a record
_REJECTED_CLOSE_CODES = (1008, 4401)

_queue: "queue.Queue[dict]" = queue.Queue(maxsize=_QUEUE_MAXSIZE)
_task: "asyncio.Task | None" = None
_handler: "DevHubStreamHandler | None" = None
_connected = False
_last_error: "str | None" = None


class DevHubStreamHandler(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        try:
            entry = {
                "level": record.levelname,
                "message": record.getMessage()[:10_000],
                "logger": record.name,
                "timestamp": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
                "source": _SOURCE_NAME,
            }
        except Exception:
            return
        try:
            _queue.put_nowait(entry)
        except queue.Full:
            try:
                _queue.get_nowait()
                _queue.put_nowait(entry)
            except Exception:
                pass


def ingest_url() -> str:
    return (cfg.pi_hub_log_url or "").strip().rstrip("/")


def missing_reason() -> "str | None":
    """Why streaming cannot run, or None when it is configured."""
    if not ingest_url():
        return "PI_HUB_LOG_URL not set"
    if not cfg.pi_hub_log_token:
        return "PI_HUB_LOG_TOKEN not set"
    return None


async def _next_entry() -> dict:
    """Wait for the next queued record. The wait is bounded, so a cancelled stream's worker
    thread exits within half a second instead of blocking forever."""
    while True:
        try:
            return await asyncio.to_thread(_queue.get, True, _QUEUE_WAIT_S)
        except queue.Empty:
            continue


async def _stream_loop() -> None:
    global _connected, _last_error
    url = ingest_url()
    token = cfg.pi_hub_log_token
    while True:
        try:
            async with websockets.connect(url, open_timeout=10, ping_interval=20) as ws:
                # The token goes in the first frame, and nothing else is sent before it (DR-0056).
                await ws.send(json.dumps({"token": token}))
                _connected = True
                _last_error = None
                logger.info("[PI-HUB-LOG] connected to the Pi-Hub log ingest")
                getter = closer = None
                try:
                    while True:
                        # Wait for either the next record or the ingest closing the socket. A
                        # rejected token is seen at once, not on the next record.
                        getter = asyncio.ensure_future(_next_entry())
                        closer = asyncio.ensure_future(ws.wait_closed())
                        done, _ = await asyncio.wait({getter, closer}, return_when=asyncio.FIRST_COMPLETED)
                        if closer in done:
                            break
                        closer.cancel()
                        await ws.send(json.dumps(getter.result()))
                finally:
                    # asyncio.wait does not cancel what it waits on, so cancel both here, or a
                    # leftover getter would take the next record.
                    for t in (getter, closer):
                        if t is not None and not t.done():
                            t.cancel()
                    _connected = False
            code = ws.close_code
            if code in _REJECTED_CLOSE_CODES:
                _last_error = f"token rejected by the Pi-Hub ingest (close {code}); streaming stopped"
                logger.warning("[PI-HUB-LOG] %s", _last_error)
                return  # do not retry with the same token
            _last_error = f"connection closed (code {code})"
            logger.info("[PI-HUB-LOG] connection closed (code=%s), reconnecting", code)
            await asyncio.sleep(_RECONNECT_SECONDS)
        except asyncio.CancelledError:
            _connected = False
            raise
        except ConnectionClosed as e:
            _connected = False
            if e.code in _REJECTED_CLOSE_CODES:
                _last_error = f"token rejected by the Pi-Hub ingest (close {e.code}); streaming stopped"
                logger.warning("[PI-HUB-LOG] %s", _last_error)
                return
            _last_error = f"connection closed (code {e.code})"
            logger.info("[PI-HUB-LOG] connection closed (code=%s), reconnecting", e.code)
            await asyncio.sleep(_RECONNECT_SECONDS)
        except InvalidStatus as e:
            _connected = False
            status_code = e.response.status_code
            if status_code in (401, 403):
                _last_error = f"token rejected (HTTP {status_code}); streaming stopped"
                logger.warning("[PI-HUB-LOG] %s", _last_error)
                return  # do not retry with the same token
            _last_error = f"HTTP {status_code} from the Pi-Hub ingest"
            logger.warning("[PI-HUB-LOG] handshake rejected (HTTP %s), retrying in %ss", status_code, _RECONNECT_SECONDS)
            await asyncio.sleep(_RECONNECT_SECONDS)
        except Exception as e:
            _connected = False
            logger.warning("[PI-HUB-LOG] connect failed, retrying in %ss: %s", _RECONNECT_SECONDS, e)
            _last_error = f"{type(e).__name__}: {e}"[:200]
            await asyncio.sleep(_RECONNECT_SECONDS)


def is_running() -> bool:
    return _task is not None and not _task.done()


async def status() -> dict:
    live = await dev_hub_settings.get_all()
    reason = None
    if live["enabled"]:
        reason = missing_reason() or _last_error
    return {
        "connected": _connected,
        "last_error": _last_error,
        "enabled": bool(live["enabled"]),
        "level": live["level"] or "WARNING",
        "ingest_url": ingest_url(),
        "token_set": bool(cfg.pi_hub_log_token),  # the token itself is never returned
        "reason": reason,
    }


async def start() -> None:
    global _task, _handler, _last_error
    if is_running():
        return
    why = missing_reason()
    if why:
        _last_error = why
        logger.info("[PI-HUB-LOG] not started: %s", why)
        return
    root = logging.getLogger()
    if _handler is None:
        _handler = DevHubStreamHandler()
    level_name = str((await dev_hub_settings.get_all())["level"] or "WARNING").upper()
    _handler.setLevel(getattr(logging, level_name, logging.WARNING))
    if _handler not in root.handlers:
        root.addHandler(_handler)
    _task = asyncio.create_task(_stream_loop())
    logger.info("[PI-HUB-LOG] started (level=%s)", level_name)


async def stop() -> None:
    global _task, _handler, _connected, _last_error
    root = logging.getLogger()
    if _handler is not None:
        try:
            root.removeHandler(_handler)
        except Exception:
            pass
    if _task is not None:
        _task.cancel()
        try:
            await _task
        except asyncio.CancelledError:
            pass
        # The cancelled worker thread exits within _QUEUE_WAIT_S. Wait for it, so the next stream
        # does not lose its first record to a thread that is still waiting on the queue.
        await asyncio.sleep(_QUEUE_WAIT_S + 0.1)
    _task = None
    _connected = False
    _last_error = None


async def apply_live_settings() -> None:
    """Re-sync running state with the current settings. Call after any PUT to
    /dev-hub-stream/settings. Always stops first, so a running stream picks up a changed level
    immediately."""
    enabled = bool((await dev_hub_settings.get_all())["enabled"])
    await stop()
    if enabled:
        await start()
