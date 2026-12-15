# Dataset discovery

## M2/M3 update — December 13, 2026

Observed completion: all nine candidate classes retained after actual validation
and representative visual review. 281,190 candidate records scanned; 14,400 hands
selected with official subject isolation. The 27-image same-image diagnostic passed
its fixed criteria. See [final evidence](../reports/evidence/m2-m3-data-pipeline.md)
for measured counts/errors and bounded conclusions; no global annotation-quality
or exact detector-equality claim is made.

M2/M3 are explicitly approved. Official source revision reconfirmed through GitHub:
`1f2ff7b2a6e648ad50328e565428bb1130cced01` (master). The selected version is
HaGRIDv2-1M, announced September 24, 2024. Source revision is distinct from the
mutable object-storage annotation payload; actual payload SHA-256 is captured by
acquisition. Current URLs and schema match the prior discovery. The reviewed
license PDF is rechecked against its exact SHA-256 before annotation acquisition.

Nine candidate source labels remain `like`, `dislike`, `fist`, `palm`, `peace`,
`ok`, `one`, `call`, `rock`. These label names are upstream facts; final taxonomy
acceptance depends on actual validation and visual compatibility evidence.
No dataset switch is made. Out-of-scope single-hand labels are possible later
unknown-rejection examples, not a verified additional class.

See [implemented validation and commands](dataset-validation.md),
[shared features](feature-engineering.md), and the generated reports under
`reports/metrics`. Historical discovery counts below are not substituted for
actual M2 processed counts.

## M1 update (supersedes M0 license uncertainty)

The actual five-page English agreement has now been read. It is a custom public license and explicitly not a Creative Commons license. Its reproduction/adaptation/database-reuse grants provide a viable basis for local academic annotation work; public features and trained artifacts require a separate review because their classification is not expressly addressed. See [the clause-by-clause activity review](third-party-licenses.md). No HaGRID archive or images were acquired in M1. The original M0 findings below remain historical evidence; their unread-license statements describe M0, not current review status. The nine classes and subject-disjoint approach are approved provisionally; actual coordinate parity still requires same-image M2 evidence.

**Recommendation (proposed): HaGRIDv2-1M official annotations, landmark-only subset, conditional on M2 validation and license review.** No approved final taxonomy or measured full-dataset statistics exist.

## Authoritative source register

Sources inspected December 12, 2026:

- [S1 Official README](https://github.com/hukenovs/hagrid), including version history, schema, download table and license notice.
- [S2 Official downloader](https://raw.githubusercontent.com/hukenovs/hagrid/master/download.py).
- [S3 Official English license PDF](https://github.com/hukenovs/hagrid/blob/master/license/en_us.pdf); existence confirmed through GitHub API; PDF contents could not be read in this session.
- [S4 MediaPipe coordinate and landmark specification](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python).
- [S5 HaGRIDv2 author paper](https://arxiv.org/abs/2412.01508), linked by S1; full paper not audited in M0.

## Versions and scope (upstream claims, not local counts)

| Release | Images | Approximate image size | Subject-based partition |
| --- | --- | --- | --- |
| Initial 2022 | 552,992 | 716 GB | train/test |
| HaGRID 2.0, 2023 | 554,800 | 723 GB | train/val/test |
| HaGRIDv2-1M, 2024 | 1,086,158 | 1.5 TB | 76/9/15 percent |

S1 supplies 33 gesture classes plus no_gesture, user_id grouping, JSON annotations, normalized xywh boxes, and automatically generated MediaPipe hand landmarks. Some classes need two hands and are excluded from this project. Annotation quality is automatic, not ground-truth landmark accuracy.

## Access and bounded verification (verified)

Exact annotation URL from S1/S2:

<https://rndml-team-cv.obs.ru-moscow-1.hc.sbercloud.ru/datasets/hagrid_v2/annotations_with_landmarks/annotations.zip>

HEAD: HTTP 200; 719,041,314 bytes (685.73 MiB); byte ranges supported. ZIP-tail probe: HTTP 206, 131,072 bytes; 121 entries including directories, total uncompressed member sizes 4,248,754,505 bytes (3.96 GiB). This is lightweight relative to images but not a tiny metadata file.

A capped range probe read only `annotations/val/like.json`: 1,850,659 compressed bytes, 11,150,497 uncompressed bytes, 3,000 records in that member. One inspected record contained labels, bboxes, user_id, united_bbox, united_label, hand_landmarks and meta; its one hand had shape `(21, 2)`. These counts describe that member only. Decompressed byte length matched its ZIP directory size; CRC and whole-archive hash were not checked. Test records were not opened. No probe payload was retained on disk.

The README also links a 512px image archive (119.4 GB) and per-class image archives measured in tens of GB. Neither is appropriate for automatic download here. The downloader shells out to wget and is not adopted unchanged on Windows. No verified small official image subset was found.

## Taxonomy proposed for approval

| UI label | Exact candidate dataset label | Definition requiring visual confirmation |
| --- | --- | --- |
| Thumbs Up | like | Thumb raised; retain vertical direction |
| Thumbs Down | dislike | Thumb lowered |
| Fist | fist | Closed fingers |
| Palm | palm | Publisher's palm pose; distinguish stop |
| Peace / Victory | peace | Publisher's non-inverted V pose |
| OK | ok | Thumb/index circle |
| One | one | Publisher's one-finger pose; distinguish point |
| Call | call | Thumb and little finger extended |
| Rock | rock | Index and little finger extended |

All nine label names appear in official download metadata. Their visual semantics, counts of usable landmarks, subject balance and per-hand alignment require M2 inspection. Do not merge stop/palm, point/one or peace variants without evidence. Initial target is 10,000–20,000 valid hands total; this is a sampling budget, not an observed count.

## Training compatibility and leakage gates

S4 defines image-normalized 21-point coordinates; the sampled stored annotation is 2D. Annotation generator version, full-frame versus crop mapping, aspect ratio handling, landmark ordering, mirrored inputs and exact label/hand alignment are not yet proven. Use 2D only; require finite points, matching list lengths, nondegenerate geometry and demonstrable association to annotated hands. Filter invalid cases with reason counts. Do not infer handedness from an undocumented field.

Retain official train/val/test paths and user_id; assert subject, image-ID and feature-hash disjointness before sampling. A source image with multiple hands stays in one partition. Subsample deterministically within partitions, cap prolific subjects and document class/subject retention. Never move subjects to balance classes. If official overlaps exist, quarantine and document a subject-grouped repair before any training; never silently resplit a previously evaluated test set.

## Acquisition and integrity proposal for M2

After M1 approval, first record license text and source revision. Use HTTP ranges and ZIP directory metadata to retrieve selected train/val members where feasible; acquire full annotation archive only after explicit size budget and resource review. Stream parsing or one class/partition at a time avoids loading 4 GiB JSON into 8 GiB RAM. Select 10k–20k valid records across approved classes while retaining immutable partitions. Do not inspect final test values during model development.

Record URL, response headers, retrieval date, SHA-256, ZIP CRC, extracted schema version and sampling manifest. ETag `dce88057a11a665ec53ef1ac9bf2acd4-138` is multipart-style, not an assumed MD5 checksum. No publisher checksum manifest was located. Local hashes establish reproducibility, not independent authenticity. Validate archive traversal paths and extraction budget.

## License status and alternatives

S1 describes a dataset-specific variant of CC BY-SA 4.0, with its English agreement in S3. Exact modifications, redistribution conditions and derivative-model obligations remain **unresolved** because S3 was not readable via browsing. Do not equate this with unrestricted standard CC BY-SA. Keep data and derived landmark rows out of public Git; inspect the actual agreement before acquisition/public artifact release. Attribute authors and record all obligations once verified. Public code publication does not confer dataset rights.

Preferred fallback for coordinate mismatch: re-extract landmarks from a small licensed image subset with the exact inference detector; feasibility of selective image access is unverified. For access failure, retry the official endpoint with backoff or seek an author-approved mirror; do not silently substitute a third-party upload. A [small Apache-2.0 sample landmark project](https://github.com/kinivi/hand-gesture-recognition-mediapipe) offers only open/closed/pointing data and lacks demonstrated subject splits, so it is a diagnostic fallback, not an approved nine-class replacement. Consented local collection with the same detector is a legitimate alternative requiring explicit dataset/scope approval, multiple people, subject-based splits and private media storage; one person's adjacent frames cannot substantiate cross-subject generalization.
