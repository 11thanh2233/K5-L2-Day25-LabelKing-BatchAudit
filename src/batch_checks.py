"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

MIN_N = 10  # a class needs this many boxes in the lot before a lot rule may flag it
# Typical Car on VF reference labels (README quick reference).
CAR_TYPICAL = {"l": 4.42, "w": 1.80, "h": 1.55}


def by_class(lot, n=MIN_N):
    groups = {}
    for b in lot:
        groups.setdefault(b["label"], []).append(b)
    return {cls: g for cls, g in groups.items() if len(g) >= n}


def batch_rule_base(lot, ctx):
    """L-Z: median gap between box base and the local ground (ctx.ground_z), per class.
    The raw base depends on the road; the gap to the ground ring does not. Normal gap 0.0-0.2 m
    (Cyclist on a kerb up to ~0.2 m). Flag a class whose median gap is beyond +-0.30 m AND whose
    quartile on the same side is beyond +-0.15 m: the whole class moved, not a few ghosts on tree beds."""
    evidence, flag = {}, False
    for cls, group in by_class(lot).items():
        gaps = [base(b) - g for b in group if (g := ctx.ground_z(b)) is not None]
        if len(gaps) < MIN_N:
            continue
        gap = round(statistics.median(gaps), 3)
        q1, _, q3 = statistics.quantiles(gaps, n=4)
        key = cls.lower()
        evidence[f"median_base_{key}"] = round(statistics.median(base(b) for b in group), 3)
        evidence[f"median_base_minus_ground_{key}"] = gap
        evidence[f"n_{key}"] = len(gaps)
        evidence[f"q25_q75_gap_{key}"] = [round(q1, 3), round(q3, 3)]
        if (gap > 0.30 and q1 > 0.15) or (gap < -0.30 and q3 < -0.15):
            flag = True
            evidence[f"ref_base_{key}"] = REF_BASE.get(cls)
            evidence[f"suggest_dz_{key}"] = round(-(gap - 0.08), 2)
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """L-SIZE: share of boxes inside Table 4.3 and median l/w/h per class.
    Flag when under 30% of a class fits Table 4.3, or (Car) a median edge is off the typical
    Car by more than -12% / +15%. PointPillars Car is ~9% short on VF by itself (model-wide).
    Needs 15 boxes in the class: ten Pedestrian ghosts on tree trunks are enough to leave Table 4.3."""
    evidence, flag = {}, False
    for cls, group in by_class(lot, 15).items():
        key = cls.lower()
        inside = sum(all(lo <= b[k] <= hi for k, (lo, hi) in zip("lwh", SIZES[cls])) for b in group) / len(group)
        med = {k: round(statistics.median(b[k] for b in group), 3) for k in "lwh"}
        evidence[f"inside_4_3_{key}"] = round(inside, 2)
        evidence[f"median_lwh_{key}"] = [med["l"], med["w"], med["h"]]
        bad = inside < 0.30
        if cls == "Car":
            ratio = {k: round(med[k] / CAR_TYPICAL[k], 3) for k in "lwh"}
            evidence["ratio_to_typical_car"] = [ratio["l"], ratio["w"], ratio["h"]]
            bad = bad or any(not 0.88 <= r <= 1.15 for r in ratio.values())
        if bad:
            flag = True
            evidence[f"flag_{key}"] = True
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def _object_points(box, ctx):
    """Points of the object around a box: within l+1.5 m of the centre, 0.25 m above the base, below the top."""
    pts = ctx.points(box["frame"])
    near = np.hypot(pts[:, 0] - box["x"], pts[:, 1] - box["y"]) < box["l"] + 1.5
    keep = near & (pts[:, 2] > base(box) + 0.25) & (pts[:, 2] < base(box) + box["h"])
    return pts[keep, :2]


def _hits(group, clouds, dx, dy):
    total = 0
    for b, p in zip(group, clouds):
        c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
        ex, ey = p[:, 0] - b["x"] - dx, p[:, 1] - b["y"] - dy
        total += np.count_nonzero((abs(c * ex + s * ey) <= b["l"] / 2) & (abs(-s * ex + c * ey) <= b["w"] / 2))
    return total


def batch_rule_xy(lot, ctx):
    """L-XY: one shift (dx, dy) for every box of a class that puts the most LiDAR points inside the boxes.
    Grid -0.6..0.6 m, step 0.05 m. A class 'wants' a shift when the best shift is >= 0.25 m and adds >= 15%
    points. Flag only when two classes want the same shift (within 0.2 m): a shrunken or rotated box also
    gains points from a shift, but only in its own class."""
    steps = np.round(np.arange(-0.6, 0.601, 0.05), 2)
    evidence, wants = {}, {}
    for cls, group in by_class(lot).items():
        clouds = [_object_points(b, ctx) for b in group]
        start = _hits(group, clouds, 0.0, 0.0)
        best, bx, by = start, 0.0, 0.0
        for dx in steps:
            for dy in steps:
                n = _hits(group, clouds, dx, dy)
                if n > best:
                    best, bx, by = n, float(dx), float(dy)
        gain = (best - start) / start if start else 0.0
        key = cls.lower()
        evidence[f"best_shift_{key}"] = [bx, by]
        evidence[f"points_gain_{key}"] = round(gain, 2)
        if math.hypot(bx, by) >= 0.25 and gain >= 0.15:
            wants[cls] = (bx, by)
    agree = [(a, b) for a in wants for b in wants if a < b
             and math.dist(wants[a], wants[b]) <= 0.2]
    flag = bool(agree)
    if flag:
        xs = [wants[c] for pair in agree for c in pair]
        evidence["suggest_dxdy"] = [round(statistics.mean(x for x, _ in xs), 2),
                                    round(statistics.mean(y for _, y in xs), 2)]
        evidence["classes_agree"] = sorted({c for pair in agree for c in pair})
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def _yaw_gap(a, b):
    d = abs(a - b) % math.tau
    return math.degrees(min(d, math.tau - d))


def batch_rule_yaw(lot, ctx):
    """L-YAW (Cyclist): share of Cyclists heading opposite (> 135 deg) the nearest Car within 8 m,
    counted only over pairs that are parallel (< 45 or > 135 deg). Normal lots 0.2-0.5 (opposite lanes);
    flag above 0.6 with >= 8 parallel pairs. Only a sign: confirm on camera before flipping."""
    evidence, flag = {}, False
    for cls in ("Cyclist", "Pedestrian"):
        gaps = []
        for b in lot:
            if b["label"] != cls:
                continue
            cars = [o for o in ctx.neighbors(b, 8) if o["label"] == "Car"]
            if cars:
                o = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
                gaps.append(_yaw_gap(b["yaw"], o["yaw"]))
        parallel = [g for g in gaps if g < 45 or g > 135]
        if not parallel:
            continue
        share = round(sum(g > 135 for g in parallel) / len(parallel), 2)
        key = cls.lower()
        evidence[f"flip_share_{key}"] = share
        evidence[f"n_parallel_{key}"] = len(parallel)
        if cls == "Cyclist" and len(parallel) >= 8 and share > 0.6:
            flag = True
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def batch_rule_codes(lot, ctx):
    """Share of boxes per E code from the box rules, per class. Evidence only: scattered E codes are box
    errors for the tickets, not a lot-wide error, so this rule never flags."""
    evidence = {}
    for cls, group in by_class(lot, 1).items():
        counts = {}
        for b in group:
            for name, rule in BOX_RULES:
                for code in rule(b, ctx):
                    counts[code] = counts.get(code, 0) + 1
        for code, n in sorted(counts.items()):
            evidence[f"{code}_{cls.lower()}"] = round(n / len(group), 2)
    return {"flag": False, "type": "L-NONE", "evidence": evidence}


BOX_RULES = [(n, f) for n, f in list(globals().items()) if n.startswith("rule_") and callable(f)]


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = BOX_RULES
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries, quiet = [], {}
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
            else:
                quiet.update(result.get("evidence", {}))
        # A clean lot keeps the numbers of every rule, so it can be compared with the other lots.
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": quiet}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
