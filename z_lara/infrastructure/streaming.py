"""
Streaming Data Processor Component
"""
import asyncio
import uuid
import time
from typing import Dict, Any, Callable, Awaitable, List

from z_lara.core.base import BaseEngine, ZLaraException

class StreamingError(ZLaraException):
    pass

class StreamingDataProcessor(BaseEngine):
    """
    Handles real-time data streams using asyncio.
    """

    def __init__(self):
        super().__init__("StreamingDataProcessor")
        self.streams: Dict[str, asyncio.Queue] = {}
        self.processors: Dict[str, List[Callable[[Any], Awaitable[None]]]] = {}
        self.tasks: List[asyncio.Task] = []
        self._loop = None

    def start(self) -> None:
        if self.is_running: return
        # In a real app, this might start a dedicated event loop thread.
        # For this architecture, we assume integration with an existing loop
        # or we start one if this is standalone.
        # We will expose an async `run` method and a sync wrapper.
        try:
            self._loop = asyncio.get_event_loop()
        except RuntimeError:
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)

        self.is_running = True
        self.log("INFO", "Streaming Processor Started.")

    def stop(self) -> None:
        if not self.is_running: return
        for task in self.tasks:
            task.cancel()
        self.is_running = False
        self.log("INFO", "Streaming Processor Stopped.")

    def get_status(self) -> dict:
        return {
            "active_streams": len(self.streams),
            "total_processors": sum(len(p) for p in self.processors.values()),
            "queued_items": sum(q.qsize() for q in self.streams.values())
        }

    async def create_stream(self, stream_name: str):
        if stream_name in self.streams:
            raise StreamingError(f"Stream {stream_name} already exists.")
        self.streams[stream_name] = asyncio.Queue()
        self.processors[stream_name] = []

        # Start consumer task
        task = asyncio.create_task(self._process_stream(stream_name))
        self.tasks.append(task)
        self.log("INFO", f"Stream '{stream_name}' created.")

    def register_processor(self, stream_name: str, callback: Callable[[Any], Awaitable[None]]):
        if stream_name not in self.streams:
            raise StreamingError(f"Stream {stream_name} not found.")
        self.processors[stream_name].append(callback)

    async def ingest(self, stream_name: str, data: Any):
        """Push data into a stream."""
        if stream_name not in self.streams:
            raise StreamingError(f"Stream {stream_name} not found.")
        await self.streams[stream_name].put(data)

    async def _process_stream(self, stream_name: str):
        queue = self.streams[stream_name]
        while self.is_running:
            try:
                data = await queue.get()

                # Fan-out to all processors
                futures = [proc(data) for proc in self.processors.get(stream_name, [])]
                if futures:
                    await asyncio.gather(*futures)

                queue.task_done()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.log("ERROR", f"Stream processing error: {e}")

# --- Unit Tests ---
if __name__ == "__main__":
    import unittest

    class TestStreamingProcessor(unittest.TestCase):
        def setUp(self):
            self.engine = StreamingDataProcessor()
            self.engine.start()

        def tearDown(self):
            self.engine.stop()

        def test_stream_lifecycle(self):
            async def run_test():
                await self.engine.create_stream("test-stream")
                self.assertIn("test-stream", self.engine.streams)

                results = []
                async def processor(data):
                    results.append(data)

                self.engine.register_processor("test-stream", processor)

                await self.engine.ingest("test-stream", "hello")
                await self.engine.ingest("test-stream", "world")

                # Give loop time to process
                await asyncio.sleep(0.1)

                self.assertEqual(results, ["hello", "world"])

            asyncio.run(run_test())

    unittest.main()
