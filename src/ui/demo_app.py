"""Transparent online demo UI, independent of academic model availability."""

import streamlit as st

from model.cloud_demo import LABELS, DemoEngine
from model.inference import decode_image
from src.ui.browser_live import browser_live
from src.ui.content import GESTURES, PAGES
from src.ui.style import CSS

DEMO_GUIDE = {
    "Closed_Fist": GESTURES["fist"],
    "Open_Palm": GESTURES["palm"],
    "Pointing_Up": GESTURES["one"],
    "Thumb_Down": GESTURES["dislike"],
    "Thumb_Up": GESTURES["like"],
    "Victory": GESTURES["peace"],
    "ILoveYou": ("🤟", "I love you", "Extend thumb, index and little finger. Fold the other two."),
}


def show_result(result):
    state = result["state"]
    if state == "recognized":
        st.success(DEMO_GUIDE[result["label"]][1])
    elif state.endswith("_error") or state in {"invalid_input", "model_unavailable"}:
        st.error(result["message"])
    else:
        st.info(result["message"])
    score = result.get("confidence")
    if score is not None:
        st.metric("Pretrained score", f"{score:.1%}")
        st.caption("This score does not guarantee a correct prediction.")


def process_still(payload):
    rgb = decode_image(payload)
    with DemoEngine() as engine:
        if not engine.available:
            raise RuntimeError("Demo model unavailable")
        return engine.process(rgb)


def show_still(upload, source):
    if upload is None:
        return
    try:
        with st.spinner("Checking the model and processing your image…"):
            result, annotated = process_still(upload.getvalue())
        show_result(result)
        if annotated is not None:
            st.image(annotated, caption=f"{source} · pretrained MediaPipe")
    except ValueError:
        st.error("Choose a still JPEG, PNG or WebP up to 10 MiB, 12 MP and 4096 px per side.")
    except (OSError, RuntimeError):
        st.error("Model unavailable. Check the demo bundle or try again.")
        st.button("Retry inference", key=f"retry-{source}")


def library():
    st.caption("One static pose at a time. Use these same seven targets in Live Recognition.")
    for index, label in enumerate(LABELS):
        if index % 2 == 0:
            cols = st.columns(2)
        icon, name, hint = DEMO_GUIDE[label]
        with cols[index % 2].container(border=True):
            st.subheader(f"{icon} {name}")
            st.caption(label)
            st.write(hint)
    st.info("ILoveYou includes the thumb. Rock, call and OK belong to the academic model only.")


def main():
    st.set_page_config(page_title="GestureAI | Cloud Demo", page_icon="✋", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.title("GestureAI")
        st.caption("Pretrained Cloud Demo")
        page = st.radio("Workspace", PAGES, key="demo_page")
        st.caption("MediaPipe · 7 gestures · threshold 0.50")
        st.divider()
        st.caption("Project contributors")
        st.markdown("**Ibrahem Ashraf Shaldoum**  \n**Mohamed Hisham Qassim**")
    st.caption("GESTUREAI   /   PRETRAINED CLOUD DEMO")
    st.title(page)
    if page == "Overview":
        st.markdown(
            '<div class="hero"><h2>Learn a gesture. Hold it steady.</h2>'
            "<p>Practice seven static poses with live feedback, or check a single photo.</p></div>",
            unsafe_allow_html=True,
        )
        st.markdown("**Project contributors:** Ibrahem Ashraf Shaldoum · Mohamed Hisham Qassim")
        st.caption("Route Academy · AI & Machine Learning Diploma")
        st.info(
            "This demo uses the pretrained MediaPipe Gesture Recognizer. "
            "The nine-class academic classifier runs separately."
        )

        def open_page(name):
            st.session_state.demo_page = name

        for col, name in zip(st.columns(2), PAGES[1:3], strict=True):
            col.button(name, on_click=open_page, args=(name,), width="stretch")
        st.caption(
            "Live video stays in your browser. Only uploads and snapshots go to the server. "
            "No audio or recording."
        )
    elif page == "Image Recognition":
        st.caption("Processed in memory on the server · JPEG, PNG or WebP · up to 10 MiB")
        show_still(
            st.file_uploader("Choose a hand image", type=["jpg", "jpeg", "png", "webp"]), "Image"
        )
    elif page == "Live Recognition":
        mode = st.radio("Camera mode", ["Live & practice", "Snapshot"], horizontal=True)
        if mode == "Live & practice":
            st.caption(
                "On-device inference · 0.50 minimum score · Stop clears this run. "
                "Choose Snapshot if your browser blocks live video."
            )
            browser_live()
        else:
            st.caption("One still image will be processed on the server. No live stream.")
            show_still(st.camera_input("Take a gesture snapshot"), "Snapshot")
    elif page == "Gesture Library":
        library()
    elif page == "Model Performance":
        st.metric("Demo acceptance threshold", "0.50")
        st.caption("Scores reflect the pretrained classifier. Unsupported poses can be accepted.")
        st.info(
            "Cloud Demo accuracy has not been evaluated on the academic test set. "
            "No cloud accuracy or webcam accuracy claim is made."
        )
        st.write(
            "Academic model only: frozen threshold 0.97, reported test accuracy 99.11%; "
            "34% unknown false acceptance limitation. These results do not apply to MediaPipe."
        )
    elif page == "How It Works":
        st.markdown("**Live** → browser camera → frozen frame → WASM inference → mirrored overlay")
        st.markdown("**Still** → server decode → verified MediaPipe bundle → annotated result")
        st.write(
            "Official MediaPipe Gesture Recognizer detects hands, extracts landmarks, "
            "and runs its pretrained gesture classifier. Two detected hands are rejected. "
            "None/unsupported output or confidence below the separate demo policy 0.50 "
            "returns unknown. This policy does not alter the academic 0.97 threshold."
        )
    elif page == "About":
        st.subheader("Project contributors")
        left, right = st.columns(2)
        with left.container(border=True):
            st.markdown("**Ibrahem Ashraf Shaldoum**")
            st.caption("AI & ML Engineer · Original academic development")
        with right.container(border=True):
            st.markdown("**Mohamed Hisham Qassim**")
            st.caption("AI & ML Engineer · Subsequent AI-assisted engineering")
        st.write(
            "Route Academy AI & Machine Learning Diploma project. "
            "The academic system uses a custom-trained Logistic Regression classifier; "
            "this demonstration uses a separate pretrained model."
        )
        st.markdown(
            "MediaPipe Authors / Google — [Apache-2.0 license]"
            "(https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE). "
            "No endorsement or warranties. See deployment license notices."
        )

    st.divider()
    st.caption("GestureAI · Ibrahem Ashraf Shaldoum & Mohamed Hisham Qassim")


if __name__ == "__main__":
    main()
