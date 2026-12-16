"""GestureAI — local, privacy-conscious static single-hand recognition."""

from pathlib import Path

import pandas as pd
import streamlit as st

from model.inference import InferenceEngine, accepted_artifact, decode_image
from src.cloud import cloud_enabled, ice_configuration
from src.ui.content import GESTURES, PAGES, benchmark
from src.ui.session import LiveSession
from src.ui.style import CSS


@st.cache_resource(show_spinner=False)
def trusted_model():
    try:
        return accepted_artifact(), None
    except (OSError, ValueError, KeyError, RuntimeError, TypeError) as error:
        return None, type(error).__name__


def go(page):
    st.session_state.navigation = page
    st.query_params["page"] = page


def result_panel(result):
    label = GESTURES[result["label"]][1] if result.get("label") in GESTURES else result["message"]
    if result["state"] == "recognized":
        st.success(label)
    elif result["state"].endswith("_error") or result["state"] in (
        "invalid_input",
        "model_unavailable",
    ):
        st.error(label)
    else:
        st.info(label)
    cols = st.columns(3)
    cols[0].metric("State", result["state"].replace("_", " "))
    confidence = result.get("confidence")
    cols[1].metric("Closed-set confidence", f"{confidence:.1%}" if confidence is not None else "—")
    cols[2].metric("Processing", f"{result['processing_ms']:.1f} ms")
    st.caption(
        f"Detector {result['detector_ms']:.1f} ms · "
        f"feature + classifier {result['classifier_ms']:.2f} ms · "
        "excludes browser/network timing"
    )


def overview(test, data):
    st.markdown(
        '<div class="hero"><div class="eyebrow">COMPUTER VISION · HUMAN INTERACTION</div>'
        "<h2>A gesture.<br>A new way to interact.</h2>"
        '<p class="muted">Explore nine static hand gestures through live video or an image. '
        "Landmark geometry meets a custom-trained, calibrated classifier.</p>"
        '<span class="chip">CPU inference</span><span class="chip">Private by default</span>'
        '<span class="chip">9 gesture classes</span></div>',
        unsafe_allow_html=True,
    )
    columns = st.columns(4)
    columns[0].metric(
        "Held-out accuracy", f"{test['closed_set']['accuracy']:.2%}" if test else "Unavailable"
    )
    columns[1].metric(
        "Held-out macro F1", f"{test['closed_set']['macro_f1']:.4f}" if test else "Unavailable"
    )
    columns[2].metric("Selected samples", f"{data['selected_total']:,}" if data else "Unavailable")
    columns[3].metric("Supported gestures", str(len(GESTURES)))
    st.caption("Benchmark results use stored HaGRID landmarks, not measured webcam accuracy.")
    st.subheader("Choose your experience")
    a, b = st.columns(2)
    with a:
        st.markdown(
            "### Live recognition\nShow one hand to your camera and see the prediction overlay."
        )
        st.button(
            "Open live recognition",
            type="primary",
            on_click=go,
            args=("Live Recognition",),
            width="stretch",
        )
    with b:
        st.markdown(
            "### Image recognition\nExplore a still image. Uploads are processed in memory."
        )
        st.button("Upload an image", on_click=go, args=("Image Recognition",), width="stretch")
    st.info(
        "Unsupported gestures can still be accepted incorrectly. Keep one hand clearly visible."
    )


def image_page(artifact):
    st.caption(
        "JPEG, PNG or WebP · up to 10 MiB · 12 megapixels · 4096 px per side · still images only"
    )
    upload = st.file_uploader("Choose a hand image", type=["jpg", "jpeg", "png", "webp"])
    if upload is None:
        st.info("Upload an image to begin. Your image is never saved to disk.")
        return
    if artifact is None:
        st.error("Trusted model unavailable. See the local setup guide; no prediction produced.")
        return
    try:
        rgb = decode_image(upload.getvalue())
    except ValueError as error:
        st.error(f"Invalid input: {error}")
        return
    with st.spinner("Detecting hand geometry…"):
        with InferenceEngine(artifact=artifact) as engine:
            result, annotated = engine.process(rgb)
    a, b = st.columns(2)
    a.image(rgb, caption="Original · model orientation", width="stretch")
    if annotated is not None:
        b.image(annotated, caption="Landmarks & prediction", width="stretch")
    result_panel(result)
    st.caption(
        "Confidence measures a calibrated choice among supported classes. "
        "It does not establish membership in the supported taxonomy."
    )


def live_page(artifact):
    from streamlit_webrtc import WebRtcMode, webrtc_streamer

    st.caption(
        "Live video · audio disabled · no recording · original orientation · one hand at a time"
    )
    slot = st.session_state.get("gesture_live")
    if slot is None or slot.artifact is not artifact:
        if slot is not None:
            slot.close()
        slot = LiveSession(lambda: InferenceEngine(artifact=artifact), artifact=artifact)
        st.session_state.gesture_live = slot
    target = st.selectbox(
        "Practice target",
        [None, *GESTURES],
        format_func=lambda key: GESTURES[key][1] if key else "Free recognition",
    )
    if target:
        st.info(f"{GESTURES[target][2]} Hold for one second, then release to try again.")
    slot.configure(target, st.button("Reset session statistics"))
    context = webrtc_streamer(
        key="gestureai-live",
        mode=WebRtcMode.SENDRECV,
        media_stream_constraints={
            "video": {
                "width": {"ideal": 640},
                "height": {"ideal": 480},
                "frameRate": {"ideal": 15, "max": 24},
            },
            "audio": False,
        },
        rtc_configuration=ice_configuration(st.secrets if cloud_enabled() else None),
        video_processor_factory=slot.create,
        async_processing=True,
        video_receiver_size=1,
        video_html_attrs={"autoPlay": True, "controls": True, "muted": True, "playsInline": True},
        desired_playing_state=False if artifact is None else None,
    )
    if not context.state.playing and not context.state.signalling:
        slot.close()
    if artifact is None:
        st.warning("Live inference requires the trusted local model. Camera is stopped.")
    st.caption(
        "Camera blocked? Allow camera access for localhost, close other camera apps "
        "and restart. You can also upload a still image."
    )
    st.button("Refresh live statistics")

    @st.fragment(run_every=1.0 if context.state.playing else None)
    def statistics():
        snapshot = slot.snapshot()
        a, b, c = st.columns(3)
        a.metric("Server-received frames", snapshot["received"] if snapshot else 0)
        b.metric("Processed frames", snapshot["processed"] if snapshot else 0)
        c.metric("Processed FPS", f"{snapshot['fps']:.1f}" if snapshot else "—")
        if snapshot:
            if snapshot["ended"]:
                st.info(snapshot["message"])
            else:
                result_panel(snapshot)
            if snapshot["target"]:
                st.progress(
                    snapshot["progress"],
                    text=f"Practice · {snapshot['successes']} holds / "
                    f"{snapshot['attempts']} attempts",
                )
            st.write(
                f"Recognized frames {snapshot['recognized']} · "
                f"Rejected {snapshot['rejected']} · "
                f"Recent stability {snapshot['stability']:.0%}"
            )
            st.caption("Last gestures · " + (" → ".join(snapshot["history"]) or "None yet"))
            if snapshot["frequency"]:
                st.caption(
                    "Frames per gesture · "
                    + " · ".join(f"{key} {n}" for key, n in snapshot["frequency"].items())
                )
            st.caption(
                f"Skipped stale frames: {snapshot['dropped']} · "
                f"resources released: {snapshot['ended']}"
            )
        else:
            st.info(
                "Start the camera and grant browser permission. Counters confirm incoming media."
            )

    statistics()
    with st.expander("Camera connection & privacy"):
        st.write(
            "Use Windows Chrome or Edge on localhost. Click Start and allow camera access. "
            "A preview alone does not verify server processing: both counters must increase. "
            "Stop releases the detector and camera track. Start again to create a fresh processor."
        )
        st.write(
            "If counters stay at zero, stop the stream and inspect chrome://webrtc-internals "
            "or edge://webrtc-internals and project logs. Local ICE connectivity may vary. "
            "No firewall or global networking changes are required by this app."
        )
        st.write(
            "Cloud mode uses STUN; optional TURN requires expiring credentials. "
            "Images/video are processed on the server, transiently, never recorded. "
            "FPS is server processing throughput, not browser end-to-end latency."
        )


def library():
    for start in range(0, 9, 3):
        for col, (_, (icon, name, description)) in zip(
            st.columns(3), list(GESTURES.items())[start : start + 3], strict=True
        ):
            col.markdown(
                f'<div class="gesture"><div class="icon">{icon}</div><h3>{name}</h3>'
                f"<p>{description}</p></div>",
                unsafe_allow_html=True,
            )
    st.caption(
        "Icons are schematic guidance, not source dataset photographs. Use a natural, static pose."
    )


def performance(test, data):
    if test is None:
        st.info("Aggregate benchmark reports are unavailable in this installation.")
        return
    st.caption(
        "Frozen held-out evaluation · 2,250 samples · subject-disjoint partitions · "
        "no training on page load"
    )
    cols = st.columns(3)
    for col, key, title in zip(
        cols,
        ("accuracy", "macro_precision", "macro_f1"),
        ("Test accuracy", "Macro precision", "Macro F1"),
        strict=True,
    ):
        col.metric(title, f"{test['closed_set'][key]:.2%}")
    st.info(
        "These results measure stored landmarks. Webcam accuracy depends on "
        "detection, lighting and framing. The browser demo has a separate classifier."
    )
    st.subheader("Models compared")
    path = Path("reports/metrics/m4-model-comparison.csv")
    if path.exists():
        frame = pd.read_csv(path)
        st.dataframe(frame, width="stretch", hide_index=True)
        st.caption(
            "cv_f1 / cv_std: three grouped training folds. "
            "f1: official validation. Fit times in seconds."
        )
    st.subheader("Per-class test performance")
    report = pd.DataFrame(test["closed_set"]["classification_report"]).T
    st.dataframe(report.loc[test["labels"]], width="stretch")
    matrix = Path("reports/figures/m5-test-confusions.png")
    if matrix.exists():
        st.image(str(matrix), caption="Frozen test confusion matrices", width="stretch")
    st.subheader("Confidence has limits")
    policy = test["rejection_aware"]
    cols = st.columns(3)
    cols[0].metric("Known-class coverage", f"{policy['coverage']:.2%}")
    cols[1].metric("Accepted accuracy", f"{policy['accepted_sample_accuracy']:.2%}")
    cols[2].metric("Unknown rejection", f"{policy['unknown_rejection_rate']:.0%}")
    st.warning(
        f"{policy['unknown_acceptance_rate']:.0%} of 400 held-out unsupported hand poses were "
        "accepted incorrectly. This is not universal open-set recognition."
    )
    st.write(
        "Frozen threshold: **0.97** · "
        f"rejection-aware macro F1: **{policy['rejection_aware_macro_f1']:.4f}**. "
        "Coverage includes all known test samples in the denominator."
    )
    st.write(
        f"Artifact: **{test['artifact_bytes']:,} bytes** · classifier-only warmed median: "
        f"**{test['latency']['median_ms']:.2f} ms**, p95 **{test['latency']['p95_ms']:.2f} ms**. "
        "These exclude detection, browser and network latency."
    )
    if data:
        st.caption(
            f"HaGRIDv2-1M subset: {data['selected_total']:,} selected hands; "
            f"train / validation / test: {data['split_sizes']}. "
            "Subject and exact-feature separation verified."
        )


def how_it_works():
    steps = (
        ("01 · Input", "Browser frames or a validated still image, in original image orientation."),
        (
            "02 · MediaPipe",
            "CPU Hand Landmarker detects up to two hands and 21 ordered landmarks each.",
        ),
        (
            "03 · Shared geometry",
            "Use x/y only: wrist-relative radius normalization plus ten distances = 52 features.",
        ),
        (
            "04 · Classifier",
            "Training-fitted StandardScaler → custom Logistic Regression → "
            "grouped-OOF sigmoid calibration.",
        ),
        (
            "05 · Decision",
            "Confidence ≥ 0.97 produces a supported class; otherwise unknown. "
            "No hand and multiple hands stay distinct.",
        ),
    )
    for title, body in steps:
        st.markdown(
            f'<div class="step"><h3>{title}</h3><p>{body}</p></div>', unsafe_allow_html=True
        )
    st.write(
        "Official subject-disjoint partitions prevent selected subject overlap. "
        "Grouped cross-validation and calibration use training subjects only. "
        "Test evaluation occurred once after model and policy freeze. "
        "No depth, aspect correction, handedness normalization or temporal smoothing is added."
    )


def about():
    st.caption("Subsequent engineering · Mohamed Hisham Qassim with AI assistance")
    st.markdown(
        "### Ibrahem Ashraf Shaldoum\n**AI Engineer**\n\n"
        "Route Academy AI & Machine Learning Graduation Project\n\n"
        "An individual diploma project exploring static, single-hand recognition with a "
        "custom classifier on pretrained hand landmarks."
    )
    st.write(
        "Built with Python, MediaPipe Tasks, scikit-learn, OpenCV, Streamlit and Streamlit-WebRTC. "
        "Runs locally in Docker Linux on WSL2; audio and recording are disabled."
    )
    st.markdown(
        "**Dataset:** [HaGRIDv2-1M](https://github.com/hukenovs/hagrid), Nuzhdin et al. (2024). "
        "[Actual custom agreement]"
        "(https://github.com/hukenovs/hagrid/blob/master/license/en_us.pdf). "
        "Local academic use reviewed; model redistribution remains conditional. "
        "No dataset author or academy endorsement is implied."
    )
    st.markdown(
        "[Project repository](https://github.com/Ibraheim11/real-time-hand-gesture-recognition) "
        "· private development access may be required."
    )
    st.info(
        "Static poses only. No dynamic gestures. Unknown rejection is limited. "
        "Physical webcam accuracy is not established by offline benchmark scores."
    )


def main():
    st.set_page_config(
        page_title="GestureAI · Hand Gesture Recognition",
        page_icon="✋",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown(
            '<div class="brand"><span class="brandmark">G</span>GestureAI</div>'
            '<p class="muted">Your hands. Understood.</p>',
            unsafe_allow_html=True,
        )
        st.divider()
        requested = st.query_params.get("page", "Overview")
        if "navigation" not in st.session_state:
            st.session_state.navigation = requested if requested in PAGES else "Overview"
        page = st.radio("Workspace", PAGES, key="navigation")
        st.divider()
        st.caption("Ibrahem Ashraf Shaldoum\n\nAI Engineer · Route Academy")
        st.caption("Local processing · no recordings")
        st.caption("Academic · 9 gestures · threshold 0.97")
    artifact, error = trusted_model()
    if artifact is not None:
        st.success("Trusted model ready · frozen policy 0.97")
    else:
        st.warning(
            "Trusted model unavailable. Recognition is disabled until "
            "local artifacts are installed."
        )
        if st.button("Retry trusted model"):
            if "gesture_live" in st.session_state:
                st.session_state.pop("gesture_live").close()
            trusted_model.clear()
            st.rerun()
    st.title("GestureAI" if page == "Overview" else page)
    if page == "Overview":
        st.caption("Real-Time Intelligent Hand Gesture Recognition")
    if page != "Live Recognition" and "gesture_live" in st.session_state:
        st.session_state.gesture_live.close()
    test, data = benchmark()
    if page == "Overview":
        overview(test, data)
    elif page == "Image Recognition":
        image_page(artifact)
    elif page == "Live Recognition":
        live_page(artifact)
    elif page == "Gesture Library":
        library()
    elif page == "Model Performance":
        performance(test, data)
    elif page == "How It Works":
        how_it_works()
    else:
        about()
    st.markdown(
        '<div class="footer">GestureAI · Ibrahem Ashraf Shaldoum — AI Engineer<br>'
        "Route Academy AI & Machine Learning Graduation Project</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
