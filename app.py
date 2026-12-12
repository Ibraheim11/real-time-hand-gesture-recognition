"""M1 development smoke application. No gesture model or predictions are available."""

import streamlit as st

MODEL_STATUS = "Final gesture model is not available. No gesture predictions are produced."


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
    webrtc_streamer(
        key="m1-camera-preview",
        mode=WebRtcMode.SENDRECV,
        media_stream_constraints={"video": True, "audio": False},
        async_processing=True,
    )
    st.info("Use Start to request camera access, and Stop to release the camera.")


if __name__ == "__main__":
    main()
