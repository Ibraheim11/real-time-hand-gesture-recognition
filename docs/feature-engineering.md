# Shared 2D feature contract

Implementation: `src/features/geometry.py`; training and application callers import
the identical function from `model/preprocess.py`. Version:
`xy-wrist-maxradius-distances-v1`. Output: 52 float32 values.

Input is exactly 21 ordered 2D landmarks, indexed by MediaPipe wrist=0, thumb=1–4,
index=5–8, middle=9–12, ring=13–16 and little finger=17–20. Expected source coordinates
are x divided by image width and y divided by image height. The runtime adapter must
discard z, retain original image orientation and use the same coordinate convention.
Source compatibility is established separately; point count alone is insufficient.

1. Reject malformed, missing/nonfinite or effectively coincident landmarks.
2. Subtract landmark 0 from every point.
3. Divide by the maximum Euclidean wrist-to-point distance (must exceed 1e-8).
4. Emit x,y for landmarks 0 through 20, in that order: 42 values.
5. Append Euclidean distances for fingertip pairs (4,8), (4,12), (4,16), (4,20),
   (8,12), (8,16), (8,20), (12,16), (12,20), (16,20): ten values.

`FEATURE_NAMES` is the executable order specification. No label, ID, subject,
partition, handedness or depth enters these features. No learned statistical
transformation is fitted in M3. Maximum radius avoids dependence on one potentially
foreshortened finger but is still sensitive to detector outliers; validation and
same-image diagnostics are required. Joint angles are deferred to avoid unstable
division by short projected bones and unsupported feature-selection claims.

Translation and positive uniform-scale invariance are intentional. In-plane rotation,
signed horizontal position and vertical direction are preserved; thumbs up/down must
remain distinct. Horizontal mirroring flips only the coordinate x features; pairwise
distances remain unchanged. No undocumented source handedness is inferred. Runtime
preview mirroring must not silently change the feature input contract.

The annotation schema provides no verified per-image dimensions. Consequently this
version applies no aspect correction in either path. The xy metric is anisotropic in
pixel space. This is an explicit generalization limitation, not an assertion that
images are square. Adding aspect correction later requires dimensions for every
training image, a new feature version, fresh artifacts and validation.

The generic geometry function permits translated points outside [0,1] to support its
mathematical invariance contract; source validation enforces [0,1] separately. Inference
must distinguish no detection, malformed/degenerate geometry, unknown/low confidence,
and a recognized class. M3 does not implement a final classifier or confidence policy.
