"""Model lifecycle manager.

Loading/unloading is done via the `foundry model load/unload` CLI because
the current Foundry Local version exposes no HTTP or public SDK API for it.
A background task evicts models whose keep_alive has expired.
"""

import asyncio
import logging
import re
import time
from datetime import datetime, timezone
from typing import Optional

logger = logging.getLogger(__name__)


def parse_keep_alive(keep_alive: Optional[str]) -> float:
    """Convert an Ollama keep_alive string to seconds.

    "0"  → 0.0   (unload immediately after request)
    "-1" → inf   (keep forever)
    "5m" → 300.0 (default)
    Units: s, m, h, d
    """
    if keep_alive is None:
        return 300.0
    ka = keep_alive.strip()
    if ka == "0":
        return 0.0
    if ka == "-1":
        return float("inf")
    match = re.match(r"^(-?\d+(?:\.\d+)?)\s*([smhd]?)$", ka)
    if match:
        value = float(match.group(1))
        unit = match.group(2)
        return value * {"s": 1, "m": 60, "h": 3600, "d": 86400, "": 1}[unit]
    return 300.0


class _LoadedModel:
    def __init__(self, alias: str, size_bytes: int, digest: str) -> None:
        self.alias = alias
        self.size_bytes = size_bytes
        self.digest = digest
        self.loaded_at = time.time()
        self.expires_at: Optional[float] = None  # None = never, 0.0 = unload-after-request

    def update_expiry(self, keep_alive_seconds: float) -> None:
        if keep_alive_seconds < 0 or keep_alive_seconds == float("inf"):
            self.expires_at = None
        elif keep_alive_seconds == 0:
            self.expires_at = 0.0
        else:
            self.expires_at = time.time() + keep_alive_seconds

    def is_expired(self) -> bool:
        if self.expires_at is None or self.expires_at == 0.0:
            return False
        return time.time() > self.expires_at

    def expires_at_iso(self) -> str:
        if self.expires_at is None or self.expires_at == 0.0:
            return "0001-01-01T00:00:00Z"
        return datetime.fromtimestamp(self.expires_at, tz=timezone.utc).isoformat()


class ModelLifecycleManager:
    """Load/unload Foundry models with Ollama keep_alive semantics.

    - ensure_loaded()        → load via CLI if not already tracked, refresh expiry
    - post_request_cleanup() → unload immediately when keep_alive == "0"
    - get_loaded_models()    → returns the in-memory tracking list
    - background task        → evicts models whose TTL has passed
    """

    def __init__(self, foundry_manager: object = None) -> None:
        self._foundry_manager = foundry_manager
        self._loaded: dict[str, _LoadedModel] = {}  # alias → metadata
        self._lock = asyncio.Lock()
        self._cleanup_task: Optional[asyncio.Task] = None

    async def start(self) -> None:
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())
        logger.info("ModelLifecycleManager started")

    async def stop(self) -> None:
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def ensure_loaded(self, alias: str, keep_alive: Optional[str] = "5m") -> None:
        """Ensure the model is loaded; refresh keep_alive expiry."""
        ka_seconds = parse_keep_alive(keep_alive)

        async with self._lock:
            if alias in self._loaded:
                self._loaded[alias].update_expiry(ka_seconds)
                logger.debug("Model %s already loaded; expiry refreshed", alias)
                return

            logger.info("Loading model %s ...", alias)
            await self._cli_load(alias)
            logger.info("Model %s loaded", alias)

            size_bytes, digest = await self._model_meta(alias)
            m = _LoadedModel(alias, size_bytes, digest)
            m.update_expiry(ka_seconds)
            self._loaded[alias] = m

    async def unload_model(self, alias: str) -> None:
        """Explicitly unload a model."""
        async with self._lock:
            await self._do_unload(alias)

    async def post_request_cleanup(self, alias: str) -> None:
        """Unload immediately when keep_alive was '0'."""
        async with self._lock:
            m = self._loaded.get(alias)
            if m and m.expires_at == 0.0:
                await self._do_unload(alias)

    def get_loaded_models(self) -> list[_LoadedModel]:
        return list(self._loaded.values())

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    async def _cli_load(self, alias: str) -> None:
        """Invoke `foundry model load <alias>` as a subprocess."""
        proc = await asyncio.create_subprocess_exec(
            "foundry", "model", "load", alias,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
        stdout, _ = await proc.communicate()
        output = stdout.decode(errors="replace").strip() if stdout else ""
        if proc.returncode not in (0, None):
            raise RuntimeError(
                f"'foundry model load {alias}' failed (exit {proc.returncode}): {output}"
            )
        logger.debug("foundry model load %s: %s", alias, output)

    async def _cli_unload(self, alias: str) -> None:
        """Invoke `foundry model unload <alias>` as a subprocess."""
        try:
            proc = await asyncio.create_subprocess_exec(
                "foundry", "model", "unload", alias,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
            )
            stdout, _ = await proc.communicate()
            output = stdout.decode(errors="replace").strip() if stdout else ""
            logger.info("Unloaded %s: %s", alias, output)
        except Exception as exc:
            logger.warning("Error unloading %s: %s", alias, exc)

    async def _do_unload(self, alias: str) -> None:
        """Unload and remove from tracker (must hold self._lock)."""
        if alias not in self._loaded:
            return
        await self._cli_unload(alias)
        self._loaded.pop(alias, None)

    async def _model_meta(self, alias: str) -> tuple[int, str]:
        """Return (size_bytes, digest) for display in /api/ps."""
        slug = re.sub(r"[^a-z0-9]", "", alias.lower()).ljust(64, "0")[:64]
        digest = f"sha256:{slug}"
        if self._foundry_manager:
            try:
                loop = asyncio.get_event_loop()
                models = await loop.run_in_executor(
                    None, self._foundry_manager.catalog.list_models
                )
                for m in models:
                    if m.alias == alias:
                        size_mb = getattr(m.info, "file_size_mb", 0) or 0
                        return int(size_mb * 1024 * 1024), digest
            except Exception as exc:
                logger.debug("Could not get model size for %s: %s", alias, exc)
        return 0, digest

    async def _cleanup_loop(self) -> None:
        while True:
            try:
                await asyncio.sleep(30)
                await self._evict_expired()
            except asyncio.CancelledError:
                break
            except Exception as exc:
                logger.error("Error in keep_alive eviction loop: %s", exc)

    async def _evict_expired(self) -> None:
        async with self._lock:
            expired = [alias for alias, m in self._loaded.items() if m.is_expired()]
            for alias in expired:
                logger.info("keep_alive expired — unloading %s", alias)
                await self._do_unload(alias)
