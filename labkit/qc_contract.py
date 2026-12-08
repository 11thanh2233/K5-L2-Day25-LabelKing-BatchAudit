"""Day 25 QC rows and the box identities eligible on the final lot files."""

from collections import Counter
import hashlib
import json
import math
import re


LOTS = tuple(f"lo{i}" for i in range(1, 7))
FIELDS = ("lot", "frame", "box_id", "class", "lot_sha256", "reviewer", "code", "level", "note")
CLASSES = {"Car", "Truck", "Bus", "Cyclist", "Pedestrian"}
CODES = {f"E{i}" for i in range(1, 9)}
LEVELS = {"nang", "chinh", "nhe"}
MAX_RANGE = 50.0


def population(lot_files):
    """Identify boxes and fingerprint the geometry used for a QC sample."""
    keys = []
    for lot, path in sorted(lot_files.items()):
        doc = json.loads(path.read_text(encoding="utf-8"))
        frames = doc["frames"]
        serialized = json.dumps(frames, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        digest = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
        for frame, boxes in sorted(frames.items()):
            for n, box in enumerate(boxes, 1):
                if math.hypot(float(box["x"]), float(box["y"])) <= MAX_RANGE:
                    keys.append((lot, frame, f"p{n}", box["label"], digest))
    return keys


def valid_reviews(rows, expected=None):
    """Return distinct, completed reviews. A repeated identity is ambiguous and earns no credit."""
    def identity(row):
        return tuple((row.get(field) or "").strip() for field in FIELDS[:3])

    counts = Counter(map(identity, rows))
    valid = []
    for row in rows:
        lot, frame, box_id = identity(row)
        label = (row.get("class") or "").strip()
        digest = (row.get("lot_sha256") or "").strip()
        reviewer = (row.get("reviewer") or "").strip()
        code = (row.get("code") or "").strip().upper()
        level = (row.get("level") or "").strip()
        if (counts[lot, frame, box_id] != 1 or lot not in LOTS or label not in CLASSES
                or not re.fullmatch(r"s\d{2}f\d{2}", frame) or not re.fullmatch(r"p[1-9]\d*", box_id)
                or not reviewer or not re.fullmatch(r"[a-f0-9]{64}", digest)
                or (expected is not None and (lot, frame, box_id, label, digest) not in expected)):
            continue
        if (code == "OK" and not level) or (code in CODES and level in LEVELS):
            valid.append(dict(row, lot=lot, frame=frame, box_id=box_id, **{"class": label},
                              reviewer=reviewer, code=code, level=level))
    return valid

VERDICTS = {"Release", "Hold", "Rework"}
ROOT_CAUSES = {"nhãn", "model", "cảm biến", "quy trình"}


def valid_root_cause(value):
    return isinstance(value, str) and value in ROOT_CAUSES


def read_revision(path, group, initial, sparse=()):
    """Load the one post-defence revision. Never replace the locked diagnosis or evidence."""
    if not path.is_file():
        return None
    doc = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("group") != group or not isinstance(doc.get("lots"), dict):
        raise ValueError("verdict_revised.json cần group và lots")
    lots = doc["lots"]
    if not lots or set(lots) - set(LOTS):
        raise ValueError("verdict_revised.json cần danh sách lô có đổi phán quyết")
    for lot, row in lots.items():
        if lot in sparse:
            raise ValueError(f"verdict_revised.json {lot}: giữ Hold vì lô đã khóa không đủ box QC")
        if (not isinstance(row, dict) or not {"verdict", "evidence"} <= row.keys()
                or row.keys() - {"verdict", "root_cause", "evidence"}
                or row["verdict"] not in VERDICTS or row["verdict"] == initial[lot].get("verdict")
                or not isinstance(row["evidence"], str) or not row["evidence"].strip()):
            raise ValueError(f"verdict_revised.json {lot}: cần phán quyết mới và bằng chứng mới")
    return {lot: dict(row, root_cause=row.get("root_cause")) for lot, row in lots.items()}

MIN_QC_TOTAL = 60
MIN_QC_PER_LOT = 8


def qc_targets(eligible):
    """Cap review targets only when the final lots physically contain fewer eligible boxes."""
    available = Counter(key[0] for key in eligible)
    return min(MIN_QC_TOTAL, len(eligible)), {lot: min(MIN_QC_PER_LOT, available[lot]) for lot in LOTS}


def require_sparse_hold(eligible, initial):
    """Require the locked verdict and an explanation for each structurally sparse lot."""
    _, targets = qc_targets(eligible)
    sparse = {lot: count for lot, count in targets.items() if count < MIN_QC_PER_LOT}
    for lot, count in sparse.items():
        row = initial.get(lot) or {}
        reason = row.get("qc_shortfall")
        if row.get("verdict") != "Hold" or not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"{lot}: chỉ có {count} box đủ điều kiện. Chọn Hold và ghi qc_shortfall trong diagnosis.json")
    return sparse
