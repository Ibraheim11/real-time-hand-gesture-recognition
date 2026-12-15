# Data storage policy

No HaGRID data is acquired in M1. `raw/` is for locally acquired source material, `processed/` for derived data and manifests, and `samples/` for separately retrieved, legally usable smoke fixtures. Payloads are ignored by Git; README files and `.gitkeep` placeholders may be tracked.

M2 will validate HaGRID license obligations, taxonomy, 21x2 landmark coordinates and official subject partitions before sampling. Target 10,000–20,000 valid hands is provisional. Never move related images/hands/subjects between partitions to balance classes. Keep source hashes and acquisition manifests; do not publish dataset rows, derived features or private camera media without a separate license/publication review.

The M1 MediaPipe test image is a development fixture, not project training or evaluation data. See [third-party licenses](../docs/third-party-licenses.md). Do not store personal webcam recordings here.
