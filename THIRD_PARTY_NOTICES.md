# Third-party notices

This project does not include raw HaGRID data, learned gesture models, MediaPipe model binaries or the official hand fixture in Git. Dependencies are installed separately from locked packages.

**HaGRID / HaGRIDv2 authors:** see the selected release and citations in the [official project](https://github.com/hukenovs/hagrid). The [actual dataset agreement](https://github.com/hukenovs/hagrid/blob/master/license/en_us.pdf) is a custom public license, explicitly not a Creative Commons license. Preserve source attribution, license, disclaimers and change notices for any later permitted data-derived release. No dataset authors endorse this project. M1 contains only discovery and license summaries.

**The MediaPipe Authors:** MediaPipe software, the reviewed Hand Tracking model card and official vision smoke test resources carry Apache License 2.0 notices. See the [software license](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE), [model card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Hand%20Tracking%20(Lite_Full)%20with%20Fairness%20Oct%202021.pdf), [test package licensing](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/tasks/testdata/vision/BUILD), and [Apache-2.0 text](https://www.apache.org/licenses/LICENSE-2.0). Locally retrieved assets are unmodified; hashes and original URLs are in reports/evidence/m1-assets.json. No endorsement is implied.

Python dependencies and their bundled components retain their own copyrights and licenses. See [the license review](docs/third-party-licenses.md) and lockfile. Before distributing binaries, retain the applicable licenses and upstream notices; these source links are not a substitute for obligations triggered by a future binary distribution.

## M2/M3 data attribution

HaGRIDv2: Anton Nuzhdin, Alexander Nagaev, Alexander Sautin, Alexander Kapitanov
and Karina Kvanchiani (2024), *HaGRIDv2: 1M Images for Static and Dynamic Hand
Gesture Recognition*, [arXiv:2412.01508](https://arxiv.org/abs/2412.01508).
Official source: [hukenovs/hagrid](https://github.com/hukenovs/hagrid), reviewed
revision `1f2ff7b2a6e648ad50328e565428bb1130cced01`.

Local M2/M3 processing performs validation, conservative single-hand filtering,
subject/duplicate quarantine, seed-42 sampling and wrist-relative 2D feature
transformations. Raw annotations, original images, subject/sample manifests and
derived feature rows are not included in Git. Reports describe aggregate findings;
no dataset warranty or author endorsement is implied. The dataset remains under
its [specific custom agreement](https://github.com/hukenovs/hagrid/blob/master/license/en_us.pdf),
including its disclaimer and applicable attribution/adapted-material/database
conditions. A future trained-model release needs separate artifact review.
