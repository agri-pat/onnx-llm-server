"""Request batching for improved throughput."""

import asyncio
import time
from dataclasses import dataclass, field
from typing import Any, Callable, TypeVar

from src.config import settings
from src.observability.metrics import record_batch_size, set_queue_depth


T = TypeVar("T")
R = TypeVar("R")


@dataclass
class BatchItem:
    """A single item in a batch."""

    input: Any
    future: asyncio.Future = field(default_factory=lambda: asyncio.get_event_loop().create_future())


class Batcher:
    """Batches requests for efficient processing."""

    def __init__(
        self,
        process_fn: Callable[[list[Any]], list[R]],
        max_batch_size: int | None = None,
        timeout_ms: int | None = None,
    ):
        self._process_fn = process_fn
        self._max_batch_size = max_batch_size or settings.inference.max_batch_size
        self._timeout_ms = timeout_ms or settings.inference.batch_timeout_ms
        self._queue: list[BatchItem] = []
        self._lock = asyncio.Lock()
        self._batch_task: asyncio.Task | None = None
        self._running = False

    async def start(self) -> None:
        """Start the batcher."""
        self._running = True
        self._batch_task = asyncio.create_task(self._batch_loop())

    async def stop(self) -> None:
        """Stop the batcher."""
        self._running = False
        if self._batch_task:
            self._batch_task.cancel()
            try:
                await self._batch_task
            except asyncio.CancelledError:
                pass

    async def submit(self, item: T) -> R:
        """Submit an item for batched processing."""
        loop = asyncio.get_event_loop()
        future = loop.create_future()
        batch_item = BatchItem(input=item, future=future)

        async with self._lock:
            self._queue.append(batch_item)
            set_queue_depth(len(self._queue))

        return await future

    async def _batch_loop(self) -> None:
        """Process batches in a loop."""
        while self._running:
            try:
                await asyncio.sleep(self._timeout_ms / 1000)
                await self._process_batch()
            except asyncio.CancelledError:
                break
            except Exception:
                pass  # Log and continue

    async def _process_batch(self) -> None:
        """Process accumulated items as a batch."""
        async with self._lock:
            if not self._queue:
                return

            # Get items to process
            items = self._queue[: self._max_batch_size]
            self._queue = self._queue[self._max_batch_size :]
            set_queue_depth(len(self._queue))

        if not items:
            return

        record_batch_size(len(items))

        try:
            # Process batch
            inputs = [item.input for item in items]
            results = await self._process_fn(inputs)

            # Resolve futures
            for item, result in zip(items, results):
                if not item.future.done():
                    item.future.set_result(result)

        except Exception as e:
            # Reject all futures
            for item in items:
                if not item.future.done():
                    item.future.set_exception(e)


class DynamicBatcher:
    """Dynamic batcher that processes immediately when batch is full."""

    def __init__(
        self,
        process_fn: Callable[[list[Any]], list[R]],
        max_batch_size: int = 8,
        max_wait_ms: int = 50,
    ):
        self._process_fn = process_fn
        self._max_batch_size = max_batch_size
        self._max_wait_ms = max_wait_ms
        self._queue: list[BatchItem] = []
        self._lock = asyncio.Lock()
        self._last_process_time = time.monotonic()

    async def submit(self, item: T) -> R:
        """Submit an item for processing."""
        loop = asyncio.get_event_loop()
        future = loop.create_future()
        batch_item = BatchItem(input=item, future=future)

        should_process = False

        async with self._lock:
            self._queue.append(batch_item)
            set_queue_depth(len(self._queue))

            # Process immediately if batch full or timeout elapsed
            if len(self._queue) >= self._max_batch_size:
                should_process = True
            elif time.monotonic() - self._last_process_time > self._max_wait_ms / 1000:
                should_process = True

        if should_process:
            asyncio.create_task(self._process_batch())

        return await future

    async def _process_batch(self) -> None:
        """Process current batch."""
        async with self._lock:
            if not self._queue:
                return

            items = self._queue[: self._max_batch_size]
            self._queue = self._queue[self._max_batch_size :]
            self._last_process_time = time.monotonic()
            set_queue_depth(len(self._queue))

        if not items:
            return

        record_batch_size(len(items))

        try:
            inputs = [item.input for item in items]
            results = await self._process_fn(inputs)

            for item, result in zip(items, results):
                if not item.future.done():
                    item.future.set_result(result)

        except Exception as e:
            for item in items:
                if not item.future.done():
                    item.future.set_exception(e)
