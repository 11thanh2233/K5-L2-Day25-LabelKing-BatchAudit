"""Summarise audit_log.csv: codes per reviewer and pass, codes per lot, and the 40-opening budget.

    python scripts/audit_report.py ket-qua/audit_log.csv
    python scripts/audit_report.py ket-qua/audit_log.csv --json ket-qua/audit_summary.json

Only rows with opened=Y count against the budget. Script flags and T6 QC rows are not openings.
"""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

FIELDS = ("lot", "frame", "box_id", "class", "pass", "reviewer", "opened", "code", "level", "scope", "fixed", "note")
BUDGET = 40
CODES = {"", "OK", "E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8"}


def read_rows(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle, strict=True)
        header = reader.fieldnames or []
        if len(header) != len(set(header)) or not set(FIELDS) <= set(header):
            raise ValueError(f"{path}: cần đủ cột {','.join(FIELDS)}")
        rows = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path} dòng {reader.line_num}: số cột không khớp tiêu đề")
            row = {k: (v or "").strip() for k, v in row.items()}
            if row["opened"] not in ("Y", "N"):
                raise ValueError(f"{path} dòng {reader.line_num}: opened phải là Y hoặc N")
            if row["code"] not in CODES:
                raise ValueError(f"{path} dòng {reader.line_num}: mã {row['code']!r} ngoài E1–E8/OK")
            rows.append(row)
    return rows


def summarise(rows):
    opened = [r for r in rows if r["opened"] == "Y"]
    found = [r for r in rows if r["code"] not in ("", "OK")]
    return {
        "opened": len(opened),
        "budget_left": BUDGET - len(opened),
        "opened_by_lot": dict(sorted(Counter(r["lot"] for r in opened).items())),
        "opened_by_reviewer": dict(sorted(Counter(r["reviewer"] for r in opened).items())),
        "code_by_reviewer_pass": {f"{code}|{who}|{p}": n for (code, who, p), n in
                                  sorted(Counter((r["code"], r["reviewer"], r["pass"]) for r in found).items())},
        "code_by_lot": {f"{lot}|{code}": n for (lot, code), n in
                        sorted(Counter((r["lot"], r["code"]) for r in found).items())},
        "fixed": sum(r["fixed"] == "Y" for r in found),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("audit_log", type=Path)
    parser.add_argument("--json", type=Path, help="ghi bảng tổng hợp ra JSON")
    args = parser.parse_args()
    try:
        result = summarise(read_rows(args.audit_log))
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.json:
        args.json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if result["budget_left"] < 0:
        print(f"Vượt ngân sách {-result['budget_left']} lượt soi (trừ 1 điểm mỗi 5 lượt).", file=sys.stderr)


if __name__ == "__main__":
    main()
