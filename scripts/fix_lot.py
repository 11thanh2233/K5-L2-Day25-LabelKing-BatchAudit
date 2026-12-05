"""Apply one whole-lot correction to a lot file and write lo<n>_fixed.json in the same format.

    python scripts/fix_lot.py data/lo3/prelabel.json --out ket-qua/lo3_fixed.json --class Car --dz -0.2
    python scripts/fix_lot.py ket-qua/lo3_fixed.json --out ket-qua/lo3_fixed.json --drop s01f02:p4 --force

Run it once per correction and add a fix_log.csv row each time. Corrections are applied in this order:
scale (length, width, height; --keep-base holds z - h/2), then dx/dy/dz, then dyaw.
--class limits the change to one class, --only to listed boxes (frame:p<n>), --drop removes boxes.
box ids are p<n>, the position in the frame of the INPUT file; dropping boxes renumbers the output.
"""

import argparse
import json
import math
from pathlib import Path
import sys


def parse_refs(values):
    refs = set()
    for value in values or ():
        frame, _, box = value.partition(":")
        if not frame or not box.startswith("p") or not box[1:].isdigit():
            raise ValueError(f"{value!r}: cần dạng frame:p<n>, ví dụ s01f02:p4")
        refs.add((frame, box))
    return refs


def fix(doc, args):
    only, drop = parse_refs(args.only), parse_refs(args.drop)
    known = {(f, f"p{n}") for f, items in doc["frames"].items() for n in range(1, len(items) + 1)}
    unknown = (only | drop) - known
    if unknown:
        raise ValueError(f"không có box: {', '.join(f'{f}:{b}' for f, b in sorted(unknown))}")
    changed = dropped = 0
    frames = {}
    for frame, items in doc["frames"].items():
        out = []
        for n, box in enumerate(items, 1):
            ref = (frame, f"p{n}")
            if ref in drop:
                dropped += 1
                continue
            box = dict(box)
            if (not args.cls or box["label"] == args.cls) and (not only or ref in only):
                base = box["z"] - box["height"] / 2
                box["length"] *= args.scale_l
                box["width"] *= args.scale_w
                box["height"] *= args.scale_h
                if args.keep_base:
                    box["z"] = base + box["height"] / 2
                box["x"] += args.dx
                box["y"] += args.dy
                box["z"] += args.dz
                box["yaw"] = (box["yaw"] + args.dyaw) % math.tau
                for key in ("x", "y", "z", "length", "width", "height", "yaw"):
                    box[key] = round(box[key], 4)
                changed += 1
            out.append(box)
        frames[frame] = out
    return dict(doc, frames=frames), changed, dropped


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("lot", type=Path, help="prelabel.json hoặc lo<n>_fixed.json")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--force", action="store_true", help="cho phép ghi đè --out")
    parser.add_argument("--class", dest="cls", help="chỉ sửa lớp này")
    parser.add_argument("--only", nargs="+", metavar="FRAME:pN", help="chỉ sửa các box này")
    parser.add_argument("--drop", nargs="+", metavar="FRAME:pN", help="xóa các box này")
    for name in ("dx", "dy", "dz", "dyaw"):
        parser.add_argument(f"--{name}", type=float, default=0.0)
    for name in ("l", "w", "h"):
        parser.add_argument(f"--scale-{name}", type=float, default=1.0)
    parser.add_argument("--keep-base", action="store_true", help="giữ đáy hộp khi đổi chiều cao")
    args = parser.parse_args()
    try:
        if args.out.exists() and not args.force:
            raise ValueError(f"{args.out} đã có; thêm --force nếu muốn ghi đè")
        if min(args.scale_l, args.scale_w, args.scale_h) <= 0:
            raise ValueError("hệ số --scale-* phải > 0")
        doc = json.loads(args.lot.read_text(encoding="utf-8"))
        fixed, changed, dropped = fix(doc, args)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(fixed, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"sửa {changed} box, xóa {dropped} box -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
