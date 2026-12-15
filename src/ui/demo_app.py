"""Transparent online demo UI, independent of academic model availability."""

import streamlit as st
from streamlit_webrtc import WebRtcMode, webrtc_streamer

from model.cloud_demo import LABELS, DemoEngine
from model.inference import decode_image
from src.turn import configuration
from src.ui.content import GESTURES, PAGES
from src.ui.session import LiveSession
from src.ui.style import CSS


def show_result(result):
    st.write(
        {
            "state": result["state"],
            "gesture": result.get("label"),
            "confidence": result.get("confidence"),
            "model": "MediaPipe Cloud Demo",
        }
    )


def main():
    st.set_page_config(page_title="GestureAI | Cloud Demo", page_icon="?", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    st.warning(
        "CLOUD DEMO — separate pretrained MediaPipe Gesture Recognizer. "
        "The custom-trained academic Logistic Regression model runs locally. "
        "Its 99.11% test accuracy does not measure this demo."
    )
    st.caption(
        "Images and video are processed on the server. Audio disabled; no recording. "
        "Static single-hand gestures only. Demo confidence is not calibrated academic confidence."
    )
    with st.sidebar:
        st.title("GestureAI")
        st.caption("Pretrained Cloud Demo")
        page = st.radio("Workspace", PAGES)
    st.title(page)
    if page == "Image Recognition":
        upload = st.file_uploader("Choose a hand image", type=["jpg", "jpeg", "png", "webp"])
        if upload:
            try:
                rgb = decode_image(upload.getvalue())
                with DemoEngine() as engine:
                    if not engine.available:
                        st.error(
                            f"Demo model initialization failed ({engine.error}). Retry shortly."
                        )
                        return
                    result, annotated = engine.process(rgb)
                if annotated is not None:
                    st.image(annotated, caption="MediaPipe Cloud Demo landmarks and prediction")
                show_result(result)
            except (OSError, ValueError, RuntimeError) as error:
                st.error(f"Image processing unavailable: {type(error).__name__}")
    elif page == "Live Recognition":
        if "demo_live" not in st.session_state:
            st.session_state.demo_live = LiveSession(DemoEngine)
        slot = st.session_state.demo_live
        ice, turn_status = configuration(st.secrets)
        st.caption(turn_status)
        st.subheader("Continuous webcam streaming")
        context = webrtc_streamer(
            key="gestureai-pretrained-demo",
            mode=WebRtcMode.SENDRECV,
            rtc_configuration=ice,
            media_stream_constraints={
                "video": {"width": {"ideal": 640}, "frameRate": {"ideal": 15}},
                "audio": False,
            },
            video_processor_factory=slot.create,
            async_processing=True,
            video_receiver_size=1,
        )

        @st.fragment(run_every=1.0 if context.state.playing else None)
        def statistics():
            snapshot = slot.snapshot()
            if snapshot:
                a, b, c = st.columns(3)
                a.metric("Received frames", snapshot["received"])
                b.metric("Processed frames", snapshot["processed"])
                c.metric("Processing FPS", f"{snapshot['fps']:.1f}")
                show_result(snapshot)
            else:
                st.info("Click Start and allow camera access. Both counters must increase.")

        statistics()
        st.caption(
            "Stop releases resources. Start again to restart. FPS excludes network latency. "
            "If frames stay at zero, ICE may require authorized short-lived TURN credentials."
        )
        st.subheader("Camera snapshot fallback")
        st.caption(
            "Still-image recognition from your camera; not real-time streaming. "
            "Stop the live stream before taking a snapshot."
        )
        snapshot = st.camera_input("Take a gesture snapshot")
        if snapshot is not None:
            try:
                rgb = decode_image(snapshot.getvalue())
                with DemoEngine() as engine:
                    if not engine.available:
                        st.error("Demo model unavailable; retry shortly.")
                    else:
                        result, annotated = engine.process(rgb)
                        if annotated is not None:
                            st.image(
                                annotated, caption="Snapshot recognition - MediaPipe Cloud Demo"
                            )
                        show_result(result)
            except (OSError, ValueError, RuntimeError):
                st.error("Snapshot processing failed. Retry or upload an image.")
    elif page == "Model Performance":
        st.info(
            "Cloud Demo accuracy has not been evaluated on the academic test set. "
            "No cloud accuracy or webcam accuracy claim is made."
        )
        st.write(
            "Academic model only: frozen threshold 0.97, reported test accuracy 99.11%; "
            "34% unknown false acceptance limitation. These results do not apply to MediaPipe."
        )
    elif page == "How It Works":
        st.write(
            "Official MediaPipe Gesture Recognizer detects hands, extracts landmarks, "
            "and runs its pretrained gesture classifier. Two detected hands are rejected. "
            "None/unsupported output or confidence below the separate demo policy 0.50 "
            "returns unknown. This policy does not alter the academic 0.97 threshold."
        )
    elif page == "About":
        st.write(
            "Ibrahem Ashraf Shaldoum — Route Academy AI & Machine Learning project. "
            "The primary academic system uses a custom-trained Logistic Regression classifier. "
            "This online demonstration uses a separate pretrained model."
        )
        st.markdown(
            "MediaPipe Authors / Google — [Apache-2.0 license]"
            "(https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE). "
            "No endorsement or warranties. See deployment license notices."
        )
    else:
        st.subheader("Cloud Demo supported gestures")
        st.write(", ".join(LABELS))
        st.write(
            "None means a detected hand with no supported classification; no_hand means no hand."
        )
        st.subheader("Academic local model supported gestures")
        st.write(", ".join(GESTURES))
        st.info(
            "OK, call and rock are academic classes only. ILoveYou is a separate MediaPipe "
            "class and is not relabeled as rock. Neither model recognizes dynamic gestures."
        )
    if page != "Live Recognition" and "demo_live" in st.session_state:
        st.session_state.demo_live.close()


if __name__ == "__main__":
    main()
