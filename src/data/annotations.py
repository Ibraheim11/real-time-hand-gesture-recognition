"""Incremental top-level JSON object parsing and conservative hand validation."""

import codecs
import json
import re

import numpy as np

from model.preprocess import features

CLASSES = ("like", "dislike", "fist", "palm", "peace", "ok", "one", "call", "rock")
SPLITS = ("train", "val", "test")


def records(stream):
    """Yield key/value pairs without materializing a class JSON file."""
    decoder = json.JSONDecoder()
    utf8 = codecs.getincrementaldecoder("utf-8-sig")()
    buffer, cursor, eof = "", 0, False

    def more():
        nonlocal buffer, cursor, eof
        chunk = stream.read(65536)
        eof = not chunk
        buffer = buffer[cursor:] + utf8.decode(chunk, final=eof)
        cursor = 0

    def whitespace():
        nonlocal cursor
        while True:
            while cursor < len(buffer) and buffer[cursor].isspace():
                cursor += 1
            if cursor < len(buffer) or eof:
                return
            more()

    def token(expected):
        nonlocal cursor
        whitespace()
        if cursor >= len(buffer) or buffer[cursor] != expected:
            raise ValueError(f"Expected JSON delimiter {expected}")
        cursor += 1

    def value():
        nonlocal cursor
        whitespace()
        while True:
            try:
                item, cursor = decoder.raw_decode(buffer, cursor)
                return item
            except json.JSONDecodeError:
                if eof:
                    raise
                if len(buffer) - cursor > 1024 * 1024:
                    raise ValueError("Annotation record exceeds 1 MiB budget")
                more()

    token("{")
    whitespace()
    if cursor < len(buffer) and buffer[cursor] == "}":
        token("}")
    else:
        while True:
            key = value()
            if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", key):
                raise ValueError("Image identifier must be a safe opaque name")
            token(":")
            yield key, value()
            whitespace()
            if cursor < len(buffer) and buffer[cursor] == "}":
                token("}")
                break
            token(",")
    whitespace()
    if cursor != len(buffer):
        raise ValueError("Trailing JSON data")


def validate_record(record, label, *, allowed_labels=CLASSES):
    """One label, box and detection only; no undocumented per-hand association."""
    if not isinstance(record, dict):
        return "schema", None
    if not isinstance(record.get("user_id"), str) or not record["user_id"]:
        return "missing_subject", None
    labels, boxes, hands = (record.get(k) for k in ("labels", "bboxes", "hand_landmarks"))
    if not all(isinstance(value, list) for value in (labels, boxes, hands)):
        return "missing_hand_fields", None
    if not hands:
        return "missing_landmarks", None
    if len(labels) != 1 or len(boxes) != 1 or len(hands) != 1:
        return "multi_hand_or_alignment_ambiguity", None
    if labels != [label] or label not in allowed_labels:
        return "label_mismatch", None
    try:
        points = np.asarray(hands[0], dtype=float)
        box = np.asarray(boxes[0], dtype=float)
    except (ValueError, TypeError):
        return "nonnumeric", None
    if points.shape != (21, 2):
        return "landmark_shape", None
    if not np.isfinite(points).all():
        return "nonfinite", None
    if (points < 0).any() or (points > 1).any():
        return "coordinate_range", None
    if (
        box.shape != (4,)
        or not np.isfinite(box).all()
        or (box < 0).any()
        or (box[2:] <= 0).any()
        or (box[:2] + box[2:] > 1.001).any()
    ):
        return "invalid_bbox", None
    # Require at least 90% of points inside the only labeled box, with 5% margin.
    inside = ((points >= box[:2] - 0.05) & (points <= box[:2] + box[2:] + 0.05)).all(1)
    if inside.mean() < 0.9:
        return "landmark_bbox_mismatch", None
    try:
        features(points)
    except ValueError:
        return "degenerate", None
    return None, points
