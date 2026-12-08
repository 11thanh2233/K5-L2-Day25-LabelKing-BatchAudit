"""Quality report for 3D cuboids: the part CVAT does not do for point clouds.

CVAT's quality control (v2.84.0) still refuses 3D tasks ("Quality comparison is only supported
for 2D data", cvat/apps/quality_control/backends/factory.py), so this script compares two snapshot
CSVs (same columns as export_snapshot.py) the way CVAT compares a job with its Ground Truth job:

  compare    GT snapshot vs annotation snapshot -> precision / recall / accuracy, class
             mismatches, heading flips, correction cost, and a per-lot x class bias table
  fetch-job  export one CVAT job (a normal job or the GT job) to a snapshot CSV, plus the list of
             frames that job covers, so frames with no boxes still count

Matching is one-to-one per frame (Hungarian), class-agnostic, at IoU >= --iou (default 0.5, BEV,
like the Day 25 cost). A matched pair with another class is a class mismatch, not a true positive.
BEV-IoU ignores height: a pure z shift keeps BEV-IoU at 1.0, which is why the bias table
reports dz on its own and --iou-mode 3d exists.
"""

import argparse
import csv
import getpass
import json
import math
import os
from pathlib import Path
import re
import statistics

from prelabel import FIELDS, area, clip, corners, read_snapshot, yaw_diff

FLIP = math.radians(150)  # |yaw error| above this is a heading flip, not a rotation error


def bev_inter(a, b):
    if math.hypot(a["x"] - b["x"], a["y"] - b["y"]) > (math.hypot(a["l"], a["w"]) + math.hypot(b["l"], b["w"])) / 2:
        return 0.0
    poly = clip(corners(a), corners(b))
    return area(poly) if len(poly) >= 3 else 0.0


def iou(a, b, mode="bev"):
    inter = bev_inter(a, b)
    if mode == "bev":
        return inter / (a["l"] * a["w"] + b["l"] * b["w"] - inter)
    # z is the cuboid centre in CVAT, so the box spans z +- h/2
    dz = min(a["z"] + a["h"] / 2, b["z"] + b["h"] / 2) - max(a["z"] - a["h"] / 2, b["z"] - b["h"] / 2)
    inter *= max(dz, 0.0)
    return inter / (a["l"] * a["w"] * a["h"] + b["l"] * b["w"] * b["h"] - inter)


def signed_yaw(ann, gt):
    return (ann - gt + math.pi) % math.tau - math.pi


def match(gt, ann, threshold, mode):
    """Hungarian assignment maximising total IoU over eligible pairs (IoU >= threshold).

    Ineligible pairs weigh 0, so the solver never trades one valid match for two invalid ones."""
    if not gt or not ann:
        return []
    from scipy.optimize import linear_sum_assignment

    table = [[iou(g, a, mode) for a in ann] for g in gt]
    rows, cols = linear_sum_assignment([[-v if v >= threshold else 0.0 for v in row] for row in table])
    return [(table[i][j], gt[i], ann[j]) for i, j in zip(rows, cols) if table[i][j] >= threshold]


def lot_of(frame, pattern):
    if pattern is None:
        return "all"
    found = re.search(pattern, frame)
    if found is None:
        raise ValueError(f"frame {frame!r} không khớp --lot-regex {pattern!r}")
    return found.group(1) if found.groups() else found.group(0)


def rates(c):
    union = c["gt"] + c["ann"] - c["matched"]
    p = c["tp"] / c["ann"] if c["ann"] else None
    r = c["tp"] / c["gt"] if c["gt"] else None
    f1 = None if p is None or r is None else 0.0 if p + r == 0 else round(2 * p * r / (p + r), 3)
    return dict(c, precision=None if p is None else round(p, 3), recall=None if r is None else round(r, 3), f1=f1,
                accuracy=round(c["tp"] / union, 3) if union else None,
                chi_phi_sua=round(0.3 * c["fp"] + c["fn"] + 0.5 * c["edited"], 2))


def counter():
    return dict(gt=0, ann=0, matched=0, tp=0, class_mismatch=0, fn=0, fp=0, heading_flip=0, edited=0)


def compare(gt_rows, ann_rows, frames, threshold=0.5, mode="bev", max_range=50.0, lot_regex=None):
    """Return (summary, pairs, mismatches). summary has totals, per lot and per GT class."""
    near = lambda b: max_range is None or math.hypot(b["x"], b["y"]) <= max_range
    by_frame = lambda rows: {f: [b for b in rows if b["frame"] == f and near(b)] for f in frames}
    gt_f, ann_f = by_frame(gt_rows), by_frame(ann_rows)
    total, lots, classes = counter(), {}, {}
    pairs, mismatches = [], []

    def bump(key, cls, lot, by_class=True):
        scopes = [total, lots.setdefault(lot, counter())]
        if by_class:
            scopes.append(classes.setdefault(cls, counter()))
        for c in scopes:
            c[key] += 1

    for frame in frames:
        lot = lot_of(frame, lot_regex)
        gt, ann = gt_f[frame], ann_f[frame]
        for g in gt:
            bump("gt", g["cls"], lot)
        for a in ann:
            bump("ann", a["cls"], lot)
        found = match(gt, ann, threshold, mode)
        hit_g = {id(g) for _, g, _ in found}
        hit_a = {id(a) for _, _, a in found}
        for value, g, a in found:
            dyaw = signed_yaw(a["yaw"], g["yaw"])
            pair = dict(frame=frame, lot=lot, cls=g["cls"], ann_cls=a["cls"], gt_id=g["id"], ann_id=a["id"],
                        iou=round(value, 3), dx=a["x"] - g["x"], dy=a["y"] - g["y"], dz=a["z"] - g["z"],
                        rl=a["l"] / g["l"], rw=a["w"] / g["w"], rh=a["h"] / g["h"], dyaw=dyaw)
            pairs.append(pair)
            # a Car box labelled Truck overlaps geometrically, but is not in the Car intersection
            bump("matched", g["cls"], lot, by_class=a["cls"] == g["cls"])
            kinds = []
            if a["cls"] != g["cls"]:
                bump("class_mismatch", g["cls"], lot)
                kinds.append("class_mismatch")
            else:
                bump("tp", g["cls"], lot)
            if abs(dyaw) > FLIP:
                bump("heading_flip", g["cls"], lot)
                kinds.append("heading_flip")
            if value < 0.7 or a["cls"] != g["cls"] or yaw_diff(a["yaw"], g["yaw"]) > math.radians(30):
                bump("edited", g["cls"], lot)
                kinds.append("edit")
            for kind in kinds:
                mismatches.append(dict(frame=frame, lot=lot, kind=kind, cls=g["cls"], gt_id=g["id"],
                                       ann_id=a["id"], iou=round(value, 3)))
        for g in gt:
            if id(g) not in hit_g:
                bump("fn", g["cls"], lot)
                mismatches.append(dict(frame=frame, lot=lot, kind="missing", cls=g["cls"], gt_id=g["id"],
                                       ann_id="", iou=""))
        for a in ann:
            if id(a) not in hit_a:
                # an extra box has no GT class; count it under the class it claims
                bump("fp", a["cls"], lot)
                mismatches.append(dict(frame=frame, lot=lot, kind="extra", cls=a["cls"], gt_id="",
                                       ann_id=a["id"], iou=""))
    summary = dict(iou_mode=mode, iou_threshold=threshold, max_range=max_range, frames=len(frames),
                   total=rates(total), lots={k: rates(v) for k, v in sorted(lots.items())},
                   classes={k: rates(v) for k, v in sorted(classes.items())})
    return summary, pairs, mismatches


def bias_table(pairs, tol_xy=0.2, tol_z=0.2, tol_size=0.05, tol_yaw=10.0, min_n=3):
    """Mean signed error per (lot, class) over same-class matched pairs.

    A cell is flagged when the mean is both larger than the tolerance and more than 2 standard
    errors from zero: a whole lot drifting the same way, not one sloppy box.
    """
    groups = {}
    for p in pairs:
        if p["cls"] == p["ann_cls"]:
            groups.setdefault((p["lot"], p["cls"]), []).append(p)
    out = []
    for (lot, cls), rows in sorted(groups.items()):
        n = len(rows)
        flips = sum(abs(r["dyaw"]) > FLIP for r in rows)
        row = dict(lot=lot, cls=cls, n=n, flip_rate=round(flips / n, 2), flags=[])
        kept = [r for r in rows if abs(r["dyaw"]) <= FLIP]  # flips would swamp the mean rotation
        for key, tol in (("dx", tol_xy), ("dy", tol_xy), ("dz", tol_z), ("rl", tol_size), ("rw", tol_size),
                         ("rh", tol_size)):
            base = 1.0 if key.startswith("r") else 0.0  # size errors are ratios, 1.0 means exact
            values = [r[key] - base for r in rows]
            row[key] = round(statistics.fmean(values) + base, 3)
            if n >= min_n:
                se = statistics.stdev(values) / math.sqrt(n)
                if abs(statistics.fmean(values)) > max(tol, 2 * se):
                    row["flags"].append(key)
        row["dyaw_deg"] = round(math.degrees(statistics.fmean(r["dyaw"] for r in kept)), 1) if kept else None
        if len(kept) >= min_n:
            values = [math.degrees(r["dyaw"]) for r in kept]
            se = statistics.stdev(values) / math.sqrt(len(kept))
            if abs(statistics.fmean(values)) > max(tol_yaw, 2 * se):
                row["flags"].append("dyaw")
        if n >= min_n and flips / n >= 0.5:
            row["flags"].append("heading_flip")
        out.append(row)
    return out


def read_frames(spec, gt_rows):
    if spec is None:
        return sorted({b["frame"] for b in gt_rows})
    if spec.startswith("@"):
        names = [line.strip() for line in Path(spec[1:]).read_text(encoding="utf-8").splitlines()]
    else:
        names = spec.split(",")
    names = [f.strip() for f in names if f.strip()]
    if len(set(names)) != len(names):
        raise ValueError("Danh sách frame có tên trùng; mỗi frame chỉ được tính một lần")
    return names


def fmt(v):
    return "-" if v is None else f"{v:.3f}" if isinstance(v, float) else str(v)


def print_report(summary, bias):
    cols = ("gt", "ann", "tp", "fn", "fp", "class_mismatch", "heading_flip", "precision", "recall",
            "accuracy", "chi_phi_sua")
    reach = "không giới hạn" if summary["max_range"] is None else f"<= {summary['max_range']} m"
    print(f"IoU {summary['iou_mode']} >= {summary['iou_threshold']}, tầm {reach}, "
          f"{summary['frames']} frame")
    print("nhóm".ljust(14) + "".join(c[:10].rjust(11) for c in cols))
    for name, block in [("TỔNG", {"": summary["total"]}), ("lô", summary["lots"]), ("lớp", summary["classes"])]:
        for key, c in block.items():
            print(f"{name} {key}"[:14].ljust(14) + "".join(fmt(c[k]).rjust(11) for k in cols))
    flagged = sum(1 for b in bias if b["flags"])
    print(f"\nLệch hệ thống (lô x lớp, cặp cùng lớp): {flagged} ô bị cờ / {len(bias)}")
    keys = ("n", "dx", "dy", "dz", "rl", "rw", "rh", "dyaw_deg", "flip_rate")
    print("lô lớp".ljust(18) + "".join(k.rjust(10) for k in keys) + "  cờ")
    for b in bias:
        print(f"{b['lot']} {b['cls']}"[:18].ljust(18) + "".join(fmt(b[k]).rjust(10) for k in keys)
              + "  " + ",".join(b["flags"]))


def write_csv(path, rows, fields):
    with path.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def check_outputs(inputs, outputs):
    """Every output must be new and distinct from the inputs and from each other."""
    seen = {p.resolve() for p in inputs}
    for p in outputs:
        if p is None:
            continue
        if p.exists() or p.resolve() in seen:
            raise ValueError(f"{p}: đã tồn tại hoặc trùng file khác; chọn tên mới")
        seen.add(p.resolve())


def cmd_compare(args):
    check_outputs([args.gt, args.ann], [args.json, args.mismatches])
    gt, ann = read_snapshot(args.gt), read_snapshot(args.ann)
    frames = read_frames(args.frames, gt)
    summary, pairs, mismatches = compare(gt, ann, frames, args.iou, args.iou_mode, args.max_range, args.lot_regex)
    bias = bias_table(pairs, args.tol_xy, args.tol_z, args.tol_size, args.tol_yaw)
    print_report(summary, bias)
    if args.json:
        with args.json.open("x", encoding="utf-8") as handle:
            json.dump(dict(summary, bias=bias), handle, ensure_ascii=False, indent=2)
    if args.mismatches:
        write_csv(args.mismatches, mismatches, ["frame", "lot", "kind", "cls", "gt_id", "ann_id", "iou"])


def frame_step(frame_filter):
    found = re.search(r"step=(\d+)", frame_filter or "")
    return int(found.group(1)) if found else 1


def cmd_fetch_job(args):
    from cvat_sdk import make_client

    secret = os.environ.get("CVAT_PASSWORD") or getpass.getpass("Mật khẩu CVAT: ")
    with make_client(args.host, credentials=(args.user, secret)) as client:
        job = client.jobs.retrieve(args.job)
        task = client.tasks.retrieve(job.task_id)
        meta = task.get_meta()
        names = [Path(f.name).stem.removesuffix("_pcd") for f in meta.frames]
        if len(set(names)) != len(names):
            raise ValueError("Task có tên frame trùng nhau")
        frames_path = Path(f"{args.out}.frames.txt")
        lot_output = args.out_lot_json
        source = json.loads(args.from_lot.read_text(encoding="utf-8")) if args.from_lot else None
        check_outputs([args.from_lot] if source else [], [args.out, frames_path] + ([lot_output] if lot_output else []))
        job_meta = job.get_meta()
        # shape.frame and job start/stop are task-relative indices into meta.frames; a GT job's
        # included_frames are source frame numbers: rel = (source - start_frame) / step
        step = frame_step(meta.frame_filter)
        if job_meta.included_frames:
            covered = [(f - meta.start_frame) // step for f in job_meta.included_frames]
        else:
            covered = list(range(job.start_frame, job.stop_frame + 1))
        dropped = set(job_meta.deleted_frames or ())
        covered = [f for f in covered if f not in dropped]
        if any(not 0 <= f < len(names) for f in covered):
            raise ValueError("Chỉ số frame của job nằm ngoài task; kiểm tra start_frame/frame_filter")
        task_labels = {label.id: label for label in task.get_labels()}
        if source and set(names[f] for f in covered) != set(source["frames"]):
            raise ValueError("Job cần chứa đầy đủ frame của đúng lô, kể cả frame không còn box")
        lot_frames = {names[f]: [] for f in covered}
        annotation = job.get_annotations()
        if annotation.tracks:
            raise ValueError("Job có track; cần cuboid ở chế độ Shape")
        keep = set(covered)
        rows = []
        for shape in annotation.shapes:
            if shape.frame not in keep:
                continue  # CVAT keeps shapes on deleted or out-of-job frames.
            if shape.type.value != "cuboid" or len(shape.points) != 16:
                if source:
                    raise ValueError(f"shape {shape.id}: file lô chỉ hỗ trợ cuboid 3D")
                continue
            x, y, z, roll, pitch, yaw, length, width, height = shape.points[:9]
            if abs(roll) > 1e-6 or abs(pitch) > 1e-6:
                raise ValueError(f"shape {shape.id}: cuboid nghiêng (roll/pitch khác 0); snapshot chỉ hỗ trợ hộp đứng")
            nums = (x, y, z, yaw, length, width, height)
            if not all(math.isfinite(v) for v in nums) or min(length, width, height) <= 0:
                raise ValueError(f"shape {shape.id}: số không hữu hạn hoặc kích thước <= 0")
            name = names[shape.frame]
            label = task_labels[shape.label_id]
            rows.append((name, shape.id, label.name, x, y, z,
                         length, width, height, yaw % math.tau, int(shape.occluded)))
            if source:
                spec = {item.id: item.name for item in (getattr(label, "attributes", None) or [])}
                attrs = {spec.get(item.spec_id): item.value for item in (getattr(shape, "attributes", None) or [])}
                score = attrs.get("pp_score", "").strip()
                box = dict(x=x, y=y, z=z, length=length, width=width, height=height, yaw=yaw % math.tau,
                           label=label.name, score=float(score) if score else None,
                           pp_id=attrs.get("pp_id", "").strip() or f"CVAT-{shape.id}",
                           warn=attrs.get("warn", "").strip(), occluded=bool(shape.occluded))
                lot_frames[name].append((shape.id, box))
    if source:
        with lot_output.open("x", encoding="utf-8") as handle:
            json.dump({"meta": source.get("meta", {}), "frames": {
                frame: [box for _, box in sorted(boxes)] for frame, boxes in lot_frames.items()
            }}, handle, ensure_ascii=False, indent=2)
    with args.out.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(FIELDS)
        writer.writerows(sorted(rows))
    with frames_path.open("x", encoding="utf-8") as handle:
        handle.write("".join(names[f] + "\n" for f in covered))
    print(f"job {args.job} ({job.type}): {len(rows)} cuboid -> {args.out}; {len(covered)} frame -> {frames_path}")


def check_numbers(parser, args):
    """Reject NaN/inf and out-of-domain thresholds before they silently empty the comparison."""
    values = dict(iou=args.iou, max_range=args.max_range, tol_xy=args.tol_xy, tol_z=args.tol_z,
                  tol_size=args.tol_size, tol_yaw=args.tol_yaw)
    for name, v in values.items():
        if not math.isfinite(v) or v < 0:
            parser.error(f"--{name.replace('_', '-')} phải là số hữu hạn >= 0")
    if not 0 < args.iou <= 1:
        parser.error("--iou phải nằm trong (0, 1]")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("compare", help="so snapshot nhãn với snapshot GT")
    c.add_argument("gt", type=Path)
    c.add_argument("ann", type=Path)
    c.add_argument("--frames", help="danh sách frame cách nhau dấu phẩy, hoặc @file (mặc định: frame có trong GT)")
    c.add_argument("--iou", type=float, default=0.5)
    c.add_argument("--iou-mode", choices=("bev", "3d"), default="bev")
    c.add_argument("--max-range", type=float, default=50.0, help="bỏ hộp xa hơn (m); 0 = không giới hạn")
    c.add_argument("--lot-regex", help=r"regex lấy mã lô từ tên frame, vd '^(lo\d)_'")
    c.add_argument("--tol-xy", type=float, default=0.2)
    c.add_argument("--tol-z", type=float, default=0.2)
    c.add_argument("--tol-size", type=float, default=0.05, help="lệch tỉ lệ kích thước, 0.05 = 5%%")
    c.add_argument("--tol-yaw", type=float, default=10.0, help="độ")
    c.add_argument("--json", type=Path)
    c.add_argument("--mismatches", type=Path, help="CSV từng lỗi: missing / extra / class_mismatch / heading_flip / edit")
    c.set_defaults(run=cmd_compare)
    f = sub.add_parser("fetch-job", help="xuất 1 job CVAT (kể cả GT job) ra snapshot CSV")
    f.add_argument("--host", required=True)
    f.add_argument("--user", required=True)
    f.add_argument("--job", type=int, required=True)
    f.add_argument("--out", type=Path, required=True)
    f.add_argument("--from-lot", type=Path, help="JSON gốc để kiểm danh sách frame của job")
    f.add_argument("--out-lot-json", type=Path, help="xuất file lo<n>_fixed.json")
    f.set_defaults(run=cmd_fetch_job)
    args = parser.parse_args()
    if args.cmd == "fetch-job" and bool(args.from_lot) != bool(args.out_lot_json):
        parser.error("--from-lot và --out-lot-json phải dùng cùng nhau")
    if args.cmd == "compare":
        check_numbers(parser, args)
    if getattr(args, "max_range", None) == 0:
        args.max_range = None
    try:
        args.run(args)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
