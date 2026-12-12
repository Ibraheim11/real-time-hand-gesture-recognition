"""M1 development smoke application. No gesture model or predictions are available."""

from threading import Lock

import streamlit as st

MODEL_STATUS = "Final gesture model is not available. No gesture predictions are produced."


class FrameCounter:
    """Count server-received frames without retaining any image or recording."""

    def __init__(self) -> None:
        self._lock = Lock()
        self._count = 0

    def receive(self, frame):
        with self._lock:
            self._count += 1
        return frame

    def count(self) -> int:
        with self._lock:
            return self._count


def main() -> None:
    st.set_page_config(page_title="Gesture project — M1 smoke test")
    st.title("M1 development smoke test")
    st.warning(MODEL_STATUS)
    st.caption("Camera preview only. Audio is disabled. Frames are not recorded.")
    try:
        from streamlit_webrtc import WebRtcMode, webrtc_streamer
    except (ImportError, OSError):
        st.error(
            "Camera preview unavailable: a native dependency could not load. "
            "See docs/runtime-feasibility.md for the environment checks."
        )
        return
    if "m1_frame_counter" not in st.session_state:
        st.session_state.m1_frame_counter = FrameCounter()
    counter = st.session_state.m1_frame_counter
    context = webrtc_streamer(
        key="m1-camera-preview",
        mode=WebRtcMode.SENDRECV,
        media_stream_constraints={"video": True, "audio": False},
        async_processing=True,
        video_frame_callback=counter.receive,
    )
    st.button("Refresh frame count")
    st.metric("Frames received by Python", counter.count())
    st.caption(f"WebRTC playing: {context.state.playing}")
    st.info("Use Start to request camera access, and Stop to release the camera.")


if __name__ == "__main__":
    main()
