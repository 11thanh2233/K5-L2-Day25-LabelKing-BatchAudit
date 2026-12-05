"""Draw the T6 QC sample with a seed, and summarise the graded sample per lot.

    python scripts/qc_sample.py draw data --group N03 --fixed ket-qua --out ket-qua/qc.csv
    python scripts/qc_sample.py summary ket-qua/qc.csv

draw: at least --per-lot boxes from every lot, then random boxes from all lots until --n.
The seed is the group code, so the same command gives the same sample on every machine.
Write the seed into decision.md. Fill reviewer, code, level, note after looking at each box.
code is empty or OK for a correct box; level is nang, chinh or nhe.

summary: per lot, the sample size, severe errors (nang), main errors (nang + chinh), the most
repeated main-error code and the verdict the suggested rule gives: Hold below --per-lot boxes,
Rework when one code repeats on more than 30% of the sample (a lot-wide error the fix left),
Release otherwise. Scattered box errors do not make a lot broken; they go into the tickets.
The group may decide otherwise and says why in decision.md.
"""

import argparse
import csv
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from batch_checks_starter import find_lots, read_lot  # noqa: E402

FIELDS = ("lot", "frame", "box_id", "class", "reviewer", "code", "level", "note")
LEVELS = {"", "nang", "chinh", "nhe"}
MIN_SAMPLE = 8
REPEAT_SHARE = 0.30


def draw(lots, group, n, per_lot):
    rng = random.Random(group)
    pools = {name: read_lot(path) for name, (_, path) in lots.items()}
    chosen = []
    for name, boxes in pools.items():
        if len(boxes) < per_lot:
            raise ValueError(f"{name}: chỉ có {len(boxes)} box, ít hơn --per-lot {per_lot}")
        chosen.extend((name, b) for b in rng.sample(boxes, per_lot))
    taken = {(name, b["frame"], b["box_id"]) for name, b in chosen}
    rest = [(name, b) for name, boxes in pools.items() for b in boxes
            if (name, b["frame"], b["box_id"]) not in taken]
    chosen.extend(rng.sample(rest, min(max(n - len(chosen), 0), len(rest))))
    chosen.sort(key=lambda item: (int(item[0][2:]), item[1]["frame"], int(item[1]["box_id"][1:])))
    return [{"lot": name, "frame": b["frame"], "box_id": b["box_id"], "class": b["label"],
             "reviewer": "", "code": "", "level": "", "note": ""} for name, b in chosen]


def summary(rows):
    out = {}
    for row in rows:
        level = row["level"].strip()
        if level not in LEVELS:
            raise ValueError(f"{row['lot']} {row['box_id']}: level {level!r} ngoài {sorted(LEVELS - {''})}")
        lot = out.setdefault(row["lot"], {"n": 0, "nang": 0, "chinh": 0, "codes": {}})
        lot["n"] += 1
        if level in ("nang", "chinh"):
            lot[level] += 1
            code = row["code"].strip().upper() or "?"
            lot["codes"][code] = lot["codes"].get(code, 0) + 1
    for lot in out.values():
        codes = lot.pop("codes")
        lot["ti_le_loi_chinh"] = round((lot["nang"] + lot["chinh"]) / lot["n"], 3)
        top = max(codes, key=codes.get) if codes else ""
        lot["lap_nhieu_nhat"] = f"{top} {codes[top]}/{lot['n']}" if top else "-"
        if lot["n"] < MIN_SAMPLE:
            lot["goi_y"] = "Hold"
        elif top and codes[top] / lot["n"] > REPEAT_SHARE:
            lot["goi_y"] = "Rework"
        else:
            lot["goi_y"] = "Release"
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("draw", help="rút mẫu QC có seed")
    d.add_argument("data", type=Path)
    d.add_argument("--group", required=True, help="mã nhóm, dùng làm seed")
    d.add_argument("--n", type=int, default=60)
    d.add_argument("--per-lot", type=int, default=8)
    d.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json")
    d.add_argument("--out", type=Path, default=Path("qc.csv"))
    s = sub.add_parser("summary", help="tổng hợp mẫu đã chấm")
    s.add_argument("qc", type=Path)
    args = parser.parse_args()
    try:
        if args.cmd == "draw":
            if args.out.exists():
                raise ValueError(f"{args.out} đã có; xoá hoặc chọn --out khác để không mất phần đã chấm")
            rows = draw(find_lots(args.data, args.fixed), args.group, args.n, args.per_lot)
            with args.out.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, FIELDS)
                writer.writeheader()
                writer.writerows(rows)
            print(f"seed = {args.group!r}: {len(rows)} box -> {args.out}", file=sys.stderr)
        else:
            with args.qc.open(newline="", encoding="utf-8-sig") as handle:
                reader = csv.DictReader(handle)
                if not set(FIELDS) <= set(reader.fieldnames or ()):
                    raise ValueError(f"{args.qc}: thiếu cột, cần {','.join(FIELDS)}")
                result = summary(list(reader))
            print("lot | n | nang | chinh | ti_le_loi_chinh | lap_nhieu_nhat | goi_y")
            for lot in sorted(result, key=lambda name: (len(name), name)):
                r = result[lot]
                print(f"{lot} | {r['n']} | {r['nang']} | {r['chinh']} | {r['ti_le_loi_chinh']} | {r['lap_nhieu_nhat']} | {r['goi_y']}")
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
