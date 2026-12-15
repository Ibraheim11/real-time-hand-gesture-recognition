"""Latest-frame processing; only counters and prediction metadata persist per session."""

import time
from threading import Lock

import av
import cv2
from streamlit_webrtc import VideoProcessorBase

from model.inference import InferenceEngine, bgr_to_rgb, state_result
from src.ui.analytics import SessionStats


class FrameCounter:
    """Preserved thread-safe receive-counter contract from M1."""

    def __init__(self):
        self._lock = Lock()
        self._count = 0

    def receive(self, frame):
        with self._lock:
            self._count += 1
        return frame

    def count(self):
        with self._lock:
            return self._count


class GestureProcessor(VideoProcessorBase):
    def __init__(self, engine_factory=InferenceEngine, target=None):
        self._lock = Lock()
        self._engine_factory = engine_factory
        self._engine = None
        self._received = 0
        self._processed = 0
        self._dropped = 0
        self._first = None
        self._last = None
        self._ended = False
        self._result = state_result("waiting")
        self._stats = SessionStats(target)

    def reset(self, target):
        with self._lock:
            self._stats = SessionStats(target)
            self._received = self._processed = self._dropped = 0
            self._first = self._last = None
            self._result = state_result("stopped" if self._ended else "waiting")

    def recv(self, frame):
        with self._lock:
            if self._ended:
                return frame
            self._received += 1
            stage = "invalid_input"
            try:
                rgb = bgr_to_rgb(frame.to_ndarray(format="bgr24"))
                stage = "model_unavailable"
                if self._engine is None:
                    self._engine = self._engine_factory()
                stage = "detector_error"
                result, annotated = self._engine.process(rgb)
                if annotated is None:
                    self._result = result
                    self._stats.interrupt()
                    return frame
                stage = "render_error"
                output = av.VideoFrame.from_ndarray(annotated, format="rgb24")
                output.pts, output.time_base = frame.pts, frame.time_base
            except (
                ValueError,
                TypeError,
                RuntimeError,
                AttributeError,
                OSError,
                OverflowError,
                cv2.error,
            ):
                self._result = state_result(stage)
                self._stats.interrupt()
                return frame
            self._result = result
            self._processed += 1
            now = time.monotonic()
            if self._first is None:
                self._first = now
            self._last = now
            self._stats.observe(result, now)
            return output

    async def recv_queued(self, frames):
        # No application queue: process the newest frame, explicitly count discarded arrivals.
        with self._lock:
            if self._ended:
                return []
            self._received += max(0, len(frames) - 1)
            self._dropped += max(0, len(frames) - 1)
        return [self.recv(frames[-1])] if frames else []

    def snapshot(self):
        with self._lock:
            duration = (self._last - self._first) if self._first is not None else 0
            fps = (self._processed - 1) / duration if duration > 0 else 0
            return {
                **self._result,
                **self._stats.snapshot(),
                "received": self._received,
                "processed": self._processed,
                "dropped": self._dropped,
                "fps": fps,
                "ended": self._ended,
            }

    def on_ended(self):
        with self._lock:
            engine, self._engine = self._engine, None
            self._ended = True
            self._result = state_result("stopped")
            self._stats.interrupt()
            if engine is not None:
                try:
                    engine.close()
                except (OSError, RuntimeError):
                    self._result["message"] = "Camera stopped. Detector cleanup failed."
