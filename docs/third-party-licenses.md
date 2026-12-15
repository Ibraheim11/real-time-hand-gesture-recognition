# Third-party license review — M1

Reviewed December 12, 2026. This separates source code, data and model weights; a repository license is not assumed to cover unrelated assets. Source payloads remain outside Git.

## HaGRIDv2

The [official English agreement](https://github.com/hukenovs/hagrid/blob/master/license/en_us.pdf) was downloaded from [raw GitHub](https://raw.githubusercontent.com/hukenovs/hagrid/master/license/en_us.pdf), 157,632 bytes, SHA-256 `14f4845e9c8d3de875cbac4139491da368ab1040a7f565e02894477279134d22`. All five pages were extracted and read; the PDF parser reported malformed object offsets but recovered all pages. A local PDF/text copy is in ignored `tmp/pdfs/`.

The title is “Public license with attribution and conditions reserved”. Page 1 explicitly says this is **not a Creative Commons license**, although its text reworks CC Attribution-ShareAlike 4.0. Do not label it standard CC-BY-SA. The actual English text examined contains no express noncommercial-only or research-only clause. This observation does not settle conflicting descriptions elsewhere or any rights the licensor cannot grant.

| Intended activity | Reading of actual terms / project policy |
| --- | --- |
| Academic research and training on annotations | Sections 2(a)(1), 2(a)(4) and 4(a) grant reproduction, adaptation and database extraction/reuse. No clause specifically names ML training; annotation-based academic training has a viable permission basis under these grants. |
| Local storage | Reproduction permitted by Section 2(a)(1); store privately under documented provenance and security controls. |
| Image/annotation redistribution | Permitted subject to attribution/notice/link/change requirements in Section 3(a), database conditions in Section 4, and applicable adapted-material conditions in 3(b). No raw redistribution is needed or planned. Privacy/publicity and trademark rights are not comprehensively granted by 2(b). |
| Derived features | Potential adapted material or database extraction; preserve source/change notices and compatible conditions where applicable. Whether particular numeric features attract those rights is not resolved by the text. Do not publish rows until reviewed. |
| Trained model artifacts | The agreement does not expressly classify learned weights. Whether they are adapted material is uncertain. Before final public artifact release, assess the artifact and compatible licensing/notice obligations; seek author clarification if needed. Code-only publication is separable. |
| Public demonstration/deployment | No express general prohibition found. Avoid serving source photos/annotation rows; retain attribution and disclaimers. Public distribution of a trained artifact remains subject to the preceding unresolved classification. No deployment in M1. |
| Attribution | Retain supplied creator identification, copyright, license and disclaimer notices, source links, and modification history (3(a)); provide the actual license URI. Adapted material requires the conditions described by 3(b), not an assumed permissive code license. |

The dataset is supplied without warranties (Section 5); violation can terminate rights (Section 6). Reconfirm current source notices at acquisition and final publication. Preserve the [HaGRID authors' citations](https://github.com/hukenovs/hagrid#citation), dataset/version identifier and original license link. The source repository contains different publication versions; capture the exact author list for the selected HaGRIDv2 release during M2 rather than attributing only the original release.

**Conclusion:** academic local annotation work has a viable lawful path; no dataset switch is justified now. Public feature/model artifact permissions remain a review gate, not blanket permission. No HaGRID payload was acquired in M1.

## MediaPipe software, detector bundle and hand fixture

- Software: [MediaPipe Apache-2.0 license](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE), copyright The MediaPipe Authors.
- Model-specific evidence: the official [Hand Tracking Lite/Full model card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Hand%20Tracking%20(Lite_Full)%20with%20Fairness%20Oct%202021.pdf), page 2, identifies Apache License 2.0. The [official task documentation](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) links the hand pipeline and model resources. This supports using the official float16 version 1 bundle for local detection; retain the model card and source URL with the exact hash.
- Additional package evidence: the official [vision testdata BUILD](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/tasks/testdata/vision/BUILD) declares Apache-2.0 notice licensing and lists both `hand_landmarker.task` and `thumb_up.jpg`; the [official test](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/tasks/python/test/vision/hand_landmarker_test.py) uses that fixture.
- Asset URLs, sizes and SHA-256 values: [M1 manifest](../reports/evidence/m1-assets.json). Bundle: float16/1; test fixture: official thumb_up.jpg. Local test use only; no fixture/model binaries committed. This avoids assuming the library license alone supplies asset permission. The older model card does not establish bitwise equality of newer assets; hashes pin what was actually used.

Apache-2.0 permits use, modification and redistribution subject to its terms, including license inclusion, retained notices and modification notices; applicable NOTICE files must be preserved. No trademark rights or fitness warranty are implied. Separate retrieval is the project policy even though these sources support redistribution. CI may retrieve only these two hash-pinned assets (~7.9 MB combined), with no dataset downloads, credentials or camera use.

## Installed Python dependencies

Exact resolved packages and transitive dependency/license metadata are captured in `uv.lock`, `requirements.txt`, and the installed-package evidence. Those metadata fields are inventories, not replacement license grants. Installation does not mean this project relicenses NumPy/Pandas/SciPy/scikit-learn, OpenCV, FFmpeg/PyAV, Streamlit/WebRTC or Jupyter. Binary redistribution/deployment needs a fresh license/notice audit, including FFmpeg components. No project code license has been selected on the user's behalf.
