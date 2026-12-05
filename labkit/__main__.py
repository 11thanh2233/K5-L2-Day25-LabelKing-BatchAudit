"""Check the local Day 25 submission structure at a chosen checkpoint."""

import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
LOTS = tuple(f"lo{i}" for i in range(1, 7))
LOT_TYPES = {"L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE"}
VERDICTS = {"Release", "Hold", "Rework"}
ROOT_CAUSES = {"nhãn", "model", "cảm biến", "quy trình"}
FORBIDDEN = re.compile(r"(\.(bin|pcd|jpe?g|png|zip|xml)$|manifest|(^|/)coach_)", re.IGNORECASE)
CHECKPOINTS = {
    "plan": ("audit_plan.md",),
    "script": ("batch_checks.py", "script_note.md"),
    "audit": ("audit_log.csv", "fix_log.csv"),
    "submit": ("prelabel_report.md", "model_defect_report.md", "decision.md", "present.pdf"),
}
ORDER = ("plan", "script", "audit", "submit")


def read_csv(path, fields):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle, strict=True)
        header = reader.fieldnames or []
        if len(header) != len(set(header)) or not fields <= set(header):
            raise ValueError("cột CSV thiếu hoặc trùng")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"dòng {reader.line_num}: số cột không khớp tiêu đề")
            yield row


def template_fields(path):
    with (ROOT / path).open(newline="", encoding="utf-8") as handle:
        return set(next(csv.reader(handle)))


def nonempty(path):
    return path.is_file() and path.stat().st_size > 0


def verify_csv(out_dir, name, fields, problems):
    try:
        return list(read_csv(out_dir / name, fields))
    except (OSError, ValueError, csv.Error) as exc:
        problems.append(f"{name}: {exc}")
        return None


def load_json(path, problems):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        problems.append(f"{path.name}: {exc}")
        return None


def check_batch_report(out_dir, problems):
    doc = load_json(out_dir / "batch_report.json", problems)
    if doc is None:
        return
    if not isinstance(doc, list) or not doc:
        problems.append("batch_report.json: cần một danh sách mục {lot, flag, type, evidence}")
        return
    for i, entry in enumerate(doc):
        if (not isinstance(entry, dict) or entry.get("lot") not in LOTS or not isinstance(entry.get("flag"), bool)
                or entry.get("type") not in LOT_TYPES or not isinstance(entry.get("evidence"), dict)):
            problems.append(f"batch_report.json mục {i}: cần lot lo1–lo6, flag true/false, type L-*, evidence là dict")
    missing = set(LOTS) - {e.get("lot") for e in doc if isinstance(e, dict)}
    if missing:
        problems.append(f"batch_report.json thiếu lô {', '.join(sorted(missing))}")


def check_diagnosis(out_dir, problems):
    doc = load_json(out_dir / "diagnosis.json", problems)
    if doc is None:
        return
    if not isinstance(doc, dict) or not str(doc.get("group", "")).strip() or "verdict_revised" not in doc:
        problems.append("diagnosis.json: cần group và khóa verdict_revised")
    lots = doc.get("lots") if isinstance(doc, dict) else None
    if not isinstance(lots, dict) or set(lots) != set(LOTS):
        problems.append("diagnosis.json: lots cần đúng lo1 … lo6")
        return
    for name in LOTS:
        lot = lots[name]
        if not isinstance(lot, dict):
            problems.append(f"diagnosis.json {name}: cần một object")
            continue
        if not isinstance(lot.get("flag"), bool) or lot.get("type") not in LOT_TYPES:
            problems.append(f"diagnosis.json {name}: cần flag true/false và type L-*")
        if lot.get("verdict") not in VERDICTS:
            problems.append(f"diagnosis.json {name}: verdict là Release, Hold hoặc Rework")
        if lot.get("verdict") in {"Hold", "Rework"} and lot.get("root_cause") not in ROOT_CAUSES:
            problems.append(f"diagnosis.json {name}: Hold/Rework cần root_cause trong {sorted(ROOT_CAUSES)}")
        final = lot.get("final_file")
        if final and not nonempty(out_dir / final):
            problems.append(f"diagnosis.json {name}: không thấy {final}")


def check_qc(out_dir, problems):
    rows = verify_csv(out_dir, "qc.csv", template_fields("templates/qc.csv"), problems)
    if rows is None:
        return
    if len(rows) < 60:
        problems.append(f"qc.csv: {len(rows)} box, cần ít nhất 60")
    per_lot = {name: sum(r["lot"] == name for r in rows) for name in LOTS}
    thin = [f"{name}={n}" for name, n in per_lot.items() if n < 8]
    if thin:
        problems.append(f"qc.csv: cần ít nhất 8 box mỗi lô ({', '.join(thin)})")
    decision = out_dir / "decision.md"
    if decision.is_file() and "seed" not in decision.read_text(encoding="utf-8").lower():
        problems.append("decision.md: ghi seed đã dùng để rút mẫu QC")


def tracked_leaks():
    try:
        result = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return []
    return [name for name in result.stdout.splitlines() if FORBIDDEN.search(name)]


def check_submission(out_dir, checkpoint):
    problems = []
    for cp in ORDER[:ORDER.index(checkpoint) + 1]:
        for name in CHECKPOINTS[cp]:
            if not nonempty(out_dir / name):
                problems.append(f"thiếu hoặc trống {name}")
        if cp == "script":
            check_batch_report(out_dir, problems)
        if cp == "audit":
            verify_csv(out_dir, "audit_log.csv", template_fields("templates/audit_log.csv"), problems)
            verify_csv(out_dir, "fix_log.csv", template_fields("templates/fix_log.csv"), problems)
        if cp == "submit":
            if len([p for p in out_dir.glob("tickets/TK-*.md") if nonempty(p)]) < 3:
                problems.append("cần ít nhất 3 tickets/TK-*.md")
            check_qc(out_dir, problems)
            check_diagnosis(out_dir, problems)
            problems.extend(f"không commit dữ liệu hay tệp coach: {name}" for name in tracked_leaks())
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", choices=ORDER, default="submit")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "ket-qua")
    args = parser.parse_args()
    problems = check_submission(args.out_dir, args.checkpoint)
    if problems:
        for issue in problems:
            print(f"✗ {issue}", file=sys.stderr)
        return 1
    print(f"Đủ cấu trúc hồ sơ ở mốc {args.checkpoint}. Đối chiếu nội dung trước khi gửi.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
