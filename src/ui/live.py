"""Latest-frame processing; only counters and prediction metadata persist per session."""

import time
from threading import Lock

import av
from streamlit_webrtc import VideoProcessorBase

from model.inference import InferenceEngine, bgr_to_rgb, state_result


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
    def __init__(self, engine_factory=InferenceEngine):
        self._lock = Lock()
        self._engine_factory = engine_factory
        self._engine = None
        self._received = 0
        self._processed = 0
        self._dropped = 0
        self._first = None
        self._last = None
        self._ended = False
        self._result = state_result("no_hand")

    def recv(self, frame):
        with self._lock:
            if self._ended:
                return frame
            self._received += 1
            if self._engine is None:
                self._engine = self._engine_factory()
            rgb = bgr_to_rgb(frame.to_ndarray(format="bgr24"))
            result, annotated = self._engine.process(rgb)
            if annotated is None:
                return frame
            self._result = result
            self._processed += 1
            now = time.monotonic()
            if self._first is None:
                self._first = now
            self._last = now
            # Never retain incoming or annotated arrays on the processor object.
            output = av.VideoFrame.from_ndarray(annotated, format="rgb24")
            output.pts, output.time_base = frame.pts, frame.time_base
            return output

    async def recv_queued(self, frames):
        # No application queue: process the newest frame, explicitly count discarded arrivals.
        with self._lock:
            self._received += max(0, len(frames) - 1)
            self._dropped += max(0, len(frames) - 1)
        return [self.recv(frames[-1])] if frames else []

    def snapshot(self):
        with self._lock:
            duration = (self._last - self._first) if self._first is not None else 0
            fps = (self._processed - 1) / duration if duration > 0 else 0
            return {
                **self._result,
                "received": self._received,
                "processed": self._processed,
                "dropped": self._dropped,
                "fps": fps,
                "ended": self._ended,
            }

    def on_ended(self):
        with self._lock:
            if self._engine is not None:
                self._engine.close()
                self._engine = None
            self._ended = True
