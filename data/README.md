# Data storage policy

## M2/M3 authorization (December 13, 2026)

M2/M3 are explicitly authorized; the M1 paragraphs below are historical.
Official HaGRID annotations reside in ignored `raw/hagrid-v2-1m/`. Resumable
prefix/chunks and HTTP validators are preserved there. Private SQLite audits,
pending landmark tensors and subject/image manifests reside in
`processed/hagrid-v2-1m/`; original same-image diagnostics and overlays remain
in `samples/hagrid-parity/`. None may enter Git. Aggregate provenance and counts
belong in `reports/metrics`; original media and individual skeletons do not.

Use the Docker commands in [validation](../docs/dataset-validation.md). Read
[the custom-license review](../docs/third-party-licenses.md) before reuse or release.
The notebook reads private training tensors; public outputs contain aggregates only.
Pending artifacts must not be used for training before compatibility review.
The actual M2/M3 run completed that review and exports private `*-features.npz`
artifacts (52 features) for 10,800/1,350/2,250 train/validation/test hands. Source
annotations and identity manifests remain ignored. Model training still requires
separate M4/M5 authorization. See the final aggregate verification report.

No HaGRID data is acquired in M1. `raw/` is for locally acquired source material, `processed/` for derived data and manifests, and `samples/` for separately retrieved, legally usable smoke fixtures. Payloads are ignored by Git; README files and `.gitkeep` placeholders may be tracked.

M2 will validate HaGRID license obligations, taxonomy, 21x2 landmark coordinates and official subject partitions before sampling. Target 10,000–20,000 valid hands is provisional. Never move related images/hands/subjects between partitions to balance classes. Keep source hashes and acquisition manifests; do not publish dataset rows, derived features or private camera media without a separate license/publication review.

The M1 MediaPipe test image is a development fixture, not project training or evaluation data. See [third-party licenses](../docs/third-party-licenses.md). Do not store personal webcam recordings here.
