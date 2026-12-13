"""Session resource ownership across navigation and WebRTC track teardown."""

from threading import Lock

from src.ui.live import GestureProcessor


class LiveSession:
    def __init__(self, engine_factory):
        self._lock = Lock()
        self._factory = engine_factory
        self._processor = None

    def create(self):
        with self._lock:
            if self._processor is not None:
                self._processor.on_ended()
            self._processor = GestureProcessor(self._factory)
            return self._processor

    def snapshot(self):
        with self._lock:
            return self._processor.snapshot() if self._processor is not None else None

    def close(self):
        with self._lock:
            if self._processor is not None:
                self._processor.on_ended()
