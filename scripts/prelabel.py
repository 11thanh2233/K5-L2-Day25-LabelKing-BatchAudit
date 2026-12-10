"""Bring Day 14 PointPillars pre-labels into a Day 25 lot and measure what they saved.

The detector itself stays in the Day 14 repo (K5-L23-Day14-PointPillars-Prelabel, needs PyTorch);
this script only reads its output JSON (pp_prelabel.py --out), so Day 25 needs no model.

  to-csv  Day 14 JSON -> snapshot CSV (same columns as quality_3d.py fetch-job)
  push    upload a lot's prelabel.json (or a snapshot CSV) as cuboids into an empty CVAT 3D task;
          JSON pp_id, score, warn go into the label attributes pp_id, pp_score, warn when the task
          defines them (templates/cvat_labels.json) and the box carries a value; a box with score = null
          leaves pp_score empty
  cost    compare pre-label with the final snapshot: kept / edited / deleted / added boxes and
          the Day 25 3D correction cost 0.3*delete + 1*add + 0.5*edit

CVAT's own automatic-annotation dialog does not offer models for 3D tasks (cvat-ai/cvat PR #11518
proposed it and was closed unmerged), which is why pre-labels go through the SDK here.
"""

import argparse
import csv
import getpass
import json
import math
import os
from pathlib import Path
import re

from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parents[1]

FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")
CLASSES = {"Car", "Truck", "Bus", "Cyclist", "Pedestrian"}
MATCH_IOU = 0.5  # a pre-label box counts as "used" when the final box overlaps it this much
EDIT_CENTER_M = 0.3
EDIT_YAW = math.radians(10)
EDIT_EDGE_M = 0.2
MAX_RANGE = 50.0


def read_snapshot(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS) <= set(reader.fieldnames or ()):
            raise ValueError(f"{path}: thiếu cột snapshot")
        rows = []
        for r in reader:
            box = {k: float(r[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")}
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} dòng {reader.line_num}: số không hữu hạn hoặc kích thước <= 0")
            rows.append(dict(box, frame=r["frame"], id=r["id"], cls=r["class"], occluded=r["occluded"]))
    return rows


def corners(b):
    c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
    return [(b["x"] + c * u - s * v, b["y"] + s * u + c * v)
            for u, v in ((b["l"] / 2, b["w"] / 2), (-b["l"] / 2, b["w"] / 2),
                         (-b["l"] / 2, -b["w"] / 2), (b["l"] / 2, -b["w"] / 2))]


def area(poly):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]))) / 2


def clip(subject, clipper):
    """Sutherland-Hodgman: intersection of two convex counter-clockwise polygons."""
    out = subject
    for (ax, ay), (bx, by) in zip(clipper, clipper[1:] + clipper[:1]):
        inside = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax) >= 0
        src, out = out, []
        for p, q in zip(src, src[1:] + src[:1]):
            if inside(q):
                if not inside(p):
                    out.append(cross(p, q, (ax, ay), (bx, by)))
                out.append(q)
            elif inside(p):
                out.append(cross(p, q, (ax, ay), (bx, by)))
        if not out:
            return []
    return out


def cross(p, q, a, b):
    dx, dy, ex, ey = q[0] - p[0], q[1] - p[1], b[0] - a[0], b[1] - a[1]
    t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / (dx * ey - dy * ex)
    return p[0] + t * dx, p[1] + t * dy


def bev_iou(a, b):
    if math.hypot(a["x"] - b["x"], a["y"] - b["y"]) > (a["l"] + b["l"]) / 2 + 1:
        return 0.0
    inter = clip(corners(a), corners(b))
    inter = area(inter) if len(inter) >= 3 else 0.0
    return inter / (a["l"] * a["w"] + b["l"] * b["w"] - inter)


def yaw_diff(a, b):
    d = abs(a - b) % math.tau
    return min(d, math.tau - d)


def match(pred, final):
    """One-to-one assignment maximizing total BEV IoU at or above 0.5."""
    if not pred or not final:
        return []
    keys = ("cls", "x", "y", "z", "l", "w", "h", "yaw")
    pred, final = [sorted(boxes, key=lambda b: tuple(b[k] for k in keys)) for boxes in (pred, final)]
    table = [[bev_iou(p, f) for f in final] for p in pred]
    indices = linear_sum_assignment([[-v if v >= MATCH_IOU else 1e6 for v in row] for row in table])
    return [(pred[i], final[j]) for i, j in zip(*indices) if table[i][j] >= MATCH_IOU]


def needs_edit(a, b):
    return (a["cls"] != b["cls"]
            or math.dist([a[k] for k in "xyz"], [b[k] for k in "xyz"]) > EDIT_CENTER_M
            or yaw_diff(a["yaw"], b["yaw"]) > EDIT_YAW
            or any(abs(a[k] - b[k]) > EDIT_EDGE_M for k in "lwh"))


def cmd_to_csv(args):
    doc = json.loads(args.json.read_text(encoding="utf-8"))
    rows = []
    for frame, boxes in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"Tên frame không đúng dạng sSSfII: {frame}")
        for n, b in enumerate(boxes, 1):
            score = b.get("score")  # null means unknown, so never filtered out
            if b["label"] not in CLASSES or (score is not None and float(score) < args.min_score):
                continue
            rows.append((frame, f"p{n}", b["label"], b["x"], b["y"], b["z"], b["length"], b["width"],
                         b["height"], float(b["yaw"]) % math.tau, int(bool(b.get("occluded")))))
    with args.out.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(FIELDS)
        writer.writerows(rows)
    print(f"{len(rows)} hộp pre-label, {len(doc['frames'])} frame -> {args.out}")


PUSH_ATTRS = ("pp_id", "pp_score", "warn")


def push_boxes(path):
    """Boxes to upload, with the attribute text to attach. Empty means: leave the attribute alone."""
    if path.suffix.lower() != ".json":
        return [dict(b, attrs={}) for b in read_snapshot(path)]
    doc = json.loads(path.read_text(encoding="utf-8"))
    out = []
    for frame, items in sorted(doc["frames"].items()):
        for n, b in enumerate(items, 1):
            box = {"x": b["x"], "y": b["y"], "z": b["z"], "l": b["length"], "w": b["width"], "h": b["height"]}
            box = {k: float(v) for k, v in box.items()}
            box["yaw"] = float(b["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            # a box shipped without score must not show a made-up 0.00 in CVAT
            attrs = {"pp_id": str(b.get("pp_id") or "").strip(),
                     "pp_score": "" if b.get("score") is None else f"{float(b['score']):.2f}",
                     "warn": str(b.get("warn") or "").strip()}
            out.append(dict(box, frame=frame, id=f"p{n}", cls=b["label"], occluded=str(int(bool(b.get("occluded")))),
                            attrs={k: v for k, v in attrs.items() if v}))
    return out


def push_into(task, boxes, *, task_name=None):
    from cvat_sdk import models

    annotations = task.get_annotations()
    if annotations.shapes or annotations.tracks or annotations.tags:
        if task_name is not None:
            print(f"{task_name}: task {task.id} đã có annotation, giữ nguyên.")
            return
        raise ValueError("Task đã có hộp. Pre-label chỉ đẩy vào task trống để không ghi đè bài làm.")
    meta = task.get_meta()
    # annotation frame numbers are task-relative indices into meta.frames, not source numbers
    index = {Path(f.name).stem.removesuffix("_pcd"): i for i, f in enumerate(meta.frames)}
    labels = {label.name: label for label in task.get_labels()}
    shapes, skipped, with_attrs = [], 0, 0
    for b in boxes:
        if b["frame"] not in index or b["cls"] not in labels:
            if task_name is not None:
                raise ValueError(f"{task_name}: task {task.id} thiếu frame {b['frame']} hoặc nhãn {b['cls']}. "
                                 "Kiểm tra đúng lô và bộ nhãn trước khi đẩy pre-label.")
            skipped += 1
            continue
        label = labels[b["cls"]]
        spec_ids = {a.name: a.id for a in (getattr(label, "attributes", None) or ())}
        attributes = [models.AttributeValRequest(spec_id=spec_ids[k], value=v)
                      for k, v in b["attrs"].items() if k in spec_ids]
        with_attrs += bool(attributes)
        # CVAT 3D cuboids carry 16 numbers: x,y,z, rx,ry,rz, l,w,h then 7 zeros.
        points = [b["x"], b["y"], b["z"], 0.0, 0.0, b["yaw"], b["l"], b["w"], b["h"]] + [0.0] * 7
        shapes.append(models.LabeledShapeRequest(type="cuboid", frame=index[b["frame"]], label_id=label.id,
                                                 points=points, attributes=attributes, occluded=b["occluded"] == "1"))
    if shapes:
        task.update_annotations(models.PatchedLabeledDataRequest(shapes=shapes))
    print(f"Đã đẩy {len(shapes)} cuboid ({with_attrs} có thuộc tính {'/'.join(PUSH_ATTRS)}); "
          f"bỏ qua {skipped} (frame hoặc lớp không có trong task)")
    if boxes and not with_attrs and any(b["attrs"] for b in boxes):
        print("Task chưa có thuộc tính pp_id/pp_score/warn: tạo task bằng nhãn trong templates/cvat_labels.json.")


def cvat_client(args):
    from cvat_sdk import make_client

    secret = os.environ.get("CVAT_PASSWORD") or getpass.getpass("Mật khẩu CVAT: ")
    return make_client(args.host, credentials=(args.user, secret))


def cmd_push(args):
    boxes = push_boxes(args.prelabel)  # fail on a bad file before asking for the password
    with cvat_client(args) as client:
        push_into(client.tasks.retrieve(args.task), boxes)


def cmd_create(args):
    """One CVAT task per lot from the shared package: name D25-<NHOM>-lo<n>, labels, cvat.zip, pre-labels."""
    labels = json.loads((ROOT / "templates" / "cvat_labels.json").read_text(encoding="utf-8"))
    group = args.group.strip().upper()
    if not group or not group.replace("-", "").isalnum():
        raise ValueError("--group chỉ gồm chữ, số, dấu gạch ngang, ví dụ N07")
    lots = {}
    for n in dict.fromkeys(args.lot or range(1, 7)):
        name, lot = f"D25-{group}-lo{n}", args.data / f"lo{n}"
        for need in ("cvat.zip", "prelabel.json"):
            if not (lot / need).is_file():
                raise ValueError(f"Thiếu {lot / need}. Mở gói trước: python -m labkit.vault unlock d25-lots.enc --out {args.data}")
        lots[name] = (lot / "cvat.zip", push_boxes(lot / "prelabel.json"))
    with cvat_client(args) as client:
        existing = {name: [] for name in lots}
        for task in client.tasks.list():
            if task.name in existing:
                existing[task.name].append(task.id)
        for name, ids in existing.items():
            if len(ids) > 1:
                task_ids = ", ".join(map(str, sorted(ids)))
                raise ValueError(f"{name}: có nhiều task cùng tên (ID {task_ids}). "
                                 "Kiểm tra trong CVAT và đổi tên task dư trước khi chạy lại.")
        for name, (archive, boxes) in lots.items():
            resources = [str(archive)]
            if existing[name]:
                task = client.tasks.retrieve(existing[name][0])
                print(f"{name}: dùng lại task {task.id}.")
                # CVAT can omit size entirely until the task has frame data.
                if not getattr(task, "size", 0):
                    task.upload_data(resources)
                    task.fetch()
            else:
                task = client.tasks.create_from_data(spec={"name": name, "labels": labels},
                                                     resources=resources)
                print(f"{name}: đã tạo task {task.id}.")
            push_into(task, boxes, task_name=name)


def cmd_cost(args):
    pred, final = read_snapshot(args.prelabel), read_snapshot(args.final)
    requested = args.frame
    if requested and not any(box["frame"] == requested for box in pred + final):
        raise ValueError(f"Không thấy frame {requested} trong cả hai snapshot")
    pred, final = [[box for box in rows if math.hypot(box["x"], box["y"]) <= MAX_RANGE
                    and (not requested or box["frame"] == requested)] for rows in (pred, final)]
    # union: a frame whose prelabels were all deleted must still count those deletions
    frames = sorted({b["frame"] for b in final} | {b["frame"] for b in pred})
    total = dict(frames=len(frames), prelabel=0, final=0, kept=0, edited=0, deleted=0, added=0)
    for f in frames:
        p = [b for b in pred if b["frame"] == f]
        q = [b for b in final if b["frame"] == f]
        pairs = match(p, q)
        edited = sum(needs_edit(a, b) for a, b in pairs)
        total["prelabel"] += len(p)
        total["final"] += len(q)
        total["edited"] += edited
        total["kept"] += len(pairs) - edited
        total["deleted"] += len(p) - len(pairs)
        total["added"] += len(q) - len(pairs)
    total["chi_phi_sua"] = round(0.3 * total["deleted"] + total["added"] + 0.5 * total["edited"], 2)
    total["chi_phi_ve_tu_dau"] = total["final"]  # drawing every final box by hand costs 1 each
    total["tiet_kiem"] = (round(1 - total["chi_phi_sua"] / total["final"], 3) if total["final"] else None)
    print(json.dumps(total, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("to-csv", help="JSON của pp_prelabel.py -> snapshot CSV")
    a.add_argument("json", type=Path)
    a.add_argument("--out", type=Path, required=True)
    a.add_argument("--min-score", type=float, default=0.0)
    a.set_defaults(run=cmd_to_csv)
    b = sub.add_parser("push", help="đẩy prelabel.json (hoặc snapshot CSV) vào task CVAT trống")
    b.add_argument("prelabel", type=Path, help="prelabel.json của lô hoặc snapshot CSV")
    b.add_argument("--host", required=True)
    b.add_argument("--user", required=True)
    b.add_argument("--task", type=int, required=True)
    b.set_defaults(run=cmd_push)
    t = sub.add_parser("create", help="tạo task CVAT D25-<NHOM>-lo<n> từ gói lô chung và đẩy pre-label")
    t.add_argument("--group", required=True, help="mã nhóm, ví dụ N07")
    t.add_argument("--lot", type=int, action="append", choices=range(1, 7), help="chỉ tạo lô này (lặp được); mặc định cả 6")
    t.add_argument("--data", type=Path, default=Path("data"))
    t.add_argument("--host", required=True)
    t.add_argument("--user", required=True)
    t.set_defaults(run=cmd_create)
    c = sub.add_parser("cost", help="so pre-label với snapshot cuối để đo công sửa")
    c.add_argument("prelabel", type=Path)
    c.add_argument("final", type=Path)
    c.add_argument("--frame", help="chỉ tính frame sSSfII này")
    c.set_defaults(run=cmd_cost)
    args = parser.parse_args()
    try:
        args.run(args)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
