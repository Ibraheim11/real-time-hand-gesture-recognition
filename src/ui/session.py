"""Session resource ownership across navigation and WebRTC track teardown."""

from threading import Lock

from src.ui.live import GestureProcessor


class LiveSession:
    def __init__(self, engine_factory, *, artifact=None):
        self._lock = Lock()
        self._factory = engine_factory
        self._processor = None
        self.artifact = artifact
        self._target = None

    def configure(self, target, reset=False):
        with self._lock:
            if reset or target != self._target:
                self._target = target
                if self._processor is not None:
                    self._processor.reset(target)

    def create(self):
        with self._lock:
            if self._processor is not None:
                self._processor.on_ended()
            self._processor = GestureProcessor(self._factory, self._target)
            return self._processor

    def snapshot(self):
        with self._lock:
            return self._processor.snapshot() if self._processor is not None else None

    def close(self):
        with self._lock:
            if self._processor is not None:
                self._processor.on_ended()
