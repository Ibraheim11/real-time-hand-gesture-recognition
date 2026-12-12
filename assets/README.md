# Separately retrieved assets

Detector bundles are ignored by Git. Use `uv run python -m scripts.fetch_smoke_assets` after reading [third-party licenses](../docs/third-party-licenses.md). This retrieves only the pinned detector and one small official test image; never HaGRID archives. Hashes and provenance are recorded in the tracked manifest, not inferred from filenames.
