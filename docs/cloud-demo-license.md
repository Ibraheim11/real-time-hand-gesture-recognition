# MediaPipe Cloud Demo model hosting review

Separate model: official gesture_recognizer/float16/1 bundle, 8,373,440 bytes,
SHA-256 97952348cf6a6a4915c2ea1496b4b37ebabc50cbbf80571435643c455f2b0482.
Official download: https://storage.googleapis.com/mediapipe-models/gesture_recognizer/gesture_recognizer/float16/1/gesture_recognizer.task

Model-specific evidence: MediaPipe tasks/testdata/vision/BUILD explicitly includes
gesture_recognizer.task under package licenses = ["notice"] (Apache 2.0):
https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/tasks/testdata/vision/BUILD
The official gesture model card specifies the seven categories and None, intended
static gesture use, and limitations; it does not itself state a license:
https://storage.googleapis.com/mediapipe-assets/gesture_recognizer/model_card_hand_gesture_classification_with_faireness_2022.pdf
The separately documented hand model card states Apache-2.0 for hand tracking.
This combines explicit bundle-specific notice licensing with model documentation,
not merely the Python package license. Apache-2.0 permits server-side use/hosting
and redistribution with applicable notices/license conditions. Retain full license
in MEDIAPIPE-LICENSE and attribution to The MediaPipe Authors / Google.
No endorsement or warranties. No bundle modifications; application adds caching,
landmark overlays, a demo-only 0.50 rejection policy, and single-hand rejection.
The bundle is retrieved from official storage with size/hash verification.

Academic HaGRID Logistic Regression artifact is not used or uploaded. Its custom
license review, frozen 0.97 threshold, metrics, ledger and local workflow remain
separate. Academic 99.11% accuracy and 34% unknown false acceptance do not measure
this pretrained demo. No demo benchmark or webcam accuracy is asserted.
