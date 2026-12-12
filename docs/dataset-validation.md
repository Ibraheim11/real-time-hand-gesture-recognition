# Dataset validation — M2/M3

The December 13, 2026 request approves M2/M3 from accepted foundation commit
`6a774aa386038f60492ec99dfa4a5e376c495d6d`. M4/M5 remain unauthorized.

Run with the accepted image, without rebuilding dependencies:

```powershell
docker compose -f compose.yaml -f compose.data.yaml run --rm worker python -m scripts.acquire_hagrid
docker compose -f compose.yaml -f compose.data.yaml run --rm worker python -m scripts.prepare_data
docker compose -f compose.yaml -f compose.data.yaml run --rm worker python -m scripts.prefetch_parity_images
docker compose -f compose.yaml -f compose.data.yaml run --rm worker python -m scripts.check_hagrid_compatibility
docker compose -f compose.yaml -f compose.data.yaml run --rm worker python -m scripts.finalize_data
docker compose -f compose.yaml -f compose.data.yaml run --rm worker python -m scripts.build_final_notebook
```

Acquisition pins the reviewed license hash, validates HTTP size/ETag/ranges, resumes a
private sequential prefix and completed 8 MiB chunks, and computes archive SHA-256.
Six bounded network I/O connections do not increase numerical processing threads.
All ZIP members undergo CRC checks. Names, symlinks and uncompressed budgets are
validated; annotations are streamed directly, without filesystem extraction.
Hashes establish local identity, not independent publisher authenticity.

The custom top-level JSON parser incrementally decodes bounded records, preserving
duplicate keys for sample-identity checks. SQLite stores the private audit on disk.
Each member and its progress marker commit together; an interrupted member rolls
back. Resume rejects a changed archive, taxonomy, feature version or configuration.

Validation has deterministic first-failure precedence: schema, subject, hand fields,
missing landmarks, multiple hands/list ambiguity, label mismatch, numeric conversion,
21×2 shape, finite coordinates, [0,1] range, valid normalized xywh box, at least 90%
of landmarks inside the box with an absolute 0.05 margin, and nondegenerate radius.
The box margin is an engineering tolerance, not measured label correctness.
Exactly one labeled box and one detection are required. No record-level label is
broadcast to multiple hands; missing detections are never training examples.

Identity auditing includes invalid records with usable subject identifiers. Candidate
subjects or image IDs spanning official partitions are quarantined. Exact raw-point
or float32 normalized-feature duplicate groups are excluded entirely, including
within a split. Quarantine precedence is subject, sample, raw hash, feature hash;
counts are disjoint. Duplicate checks cover the nine candidate classes, not every
unselected class in the archive. Full-image content duplicates cannot be established
from annotation-only acquisition; numeric duplicate checks are not perceptual hashes.

Sampling uses SHA-256 of `42:<image ID>`, ordered deterministically per class/split,
with at most ten retained hands per subject per class/split. Target: 1,200 train,
150 validation and 250 test per class (14,400 total if feasible). No oversampling or
partition reassignment. Isolation assertions cover subjects, image IDs and both
hashes. Private manifests retain IDs; tracked reports contain aggregate counts only.

Test annotations are accessed for fixed validity rules, duplicate/subject isolation
and split counts, never feature selection, statistical fitting or tuning. EDA uses
training values. Notebook test checks read private identity manifests and file hashes,
without opening the test landmark tensor. No classifier is trained.

`reports/metrics/m2-validation.json` is generated only after successful actual data
processing. `*-pending.npz` artifacts are explicitly not training-ready until the
same-image gate and scientific review pass. Do not infer PASS from unit tests.

Same-image diagnostics select three seed-42 validation images per candidate class.
Optional prefetch uses three bounded I/O connections and a private ETag-keyed block
cache, preserves completed original images and verifies each against its ZIP CRC.
Run finalization only after a passing diagnostic and scientific review; it does not
fit any transformation or model. Uncertainty must not be overwritten as PASS.
After actually reviewing private indexed overlays, use `--visual-review-recorded`
on finalization; otherwise output remains conditional. Run preparation, finalization,
notebook execution and `scripts.verify_data_outputs` sequentially.

Actual December 13 run: 281,190 records; 214,211 passed validation; ten duplicate
rows quarantined; 214,201 eligible and 14,400 selected. Source subject/sample
overlap groups were zero. Selected isolation checks all zero. Same-image diagnostic
passed with 26/27 original single-hand detections and one no-hand. All nine class
meanings were visually reviewed. See aggregate metrics for errors and limitations.
Only bounded ZIP ranges are read from official original-image archives. ZIP reads
check image CRC; image SHA-256 and dimensions are recorded privately. The actual
CPU MediaPipe Tasks detector is compared with stored landmarks in original image
orientation. Fixed diagnostic criteria are in `scripts/check_hagrid_compatibility.py`:
27 attempted images, at least 90% single-hand detections and at least two per class;
median/p95 mean point errors at most 0.10/0.25 annotation wrist-radius units and
feature RMSE at most 0.10/0.25. These are conservative diagnostic tolerances, not
model accuracy thresholds or proof of population-wide compatibility. Crop-mapped
and mirrored coordinate hypotheses are reported separately. Private overlays aid
visual review; no personal images or per-image feature comparisons are committed.

Unknown rejection data: out-of-taxonomy single-hand poses such as `stop`, `point`,
`peace_inverted`, and `no_gesture` are candidates for a later independently partitioned
negative evaluation. Their actual quality and subject isolation remain unverified;
no unknown-rejection performance is claimed. `no_gesture` still denotes a hand.
