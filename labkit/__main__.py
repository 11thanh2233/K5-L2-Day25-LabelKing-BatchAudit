"""Check Day 25 deliverables before tagging the audit and final submission."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re
import sys

from .git_gate import check_after_lock, check_member_reports, git, team_members
from .qc_contract import (
    LOTS, MIN_QC_TOTAL, ROOT_CAUSES, VERDICTS, population, qc_targets,
    read_revision, require_sparse_hold, valid_reviews, valid_root_cause,
)


ROOT = Path(__file__).resolve().parents[1]
LOT_TYPES = {"L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE"}
# Allow the exact public diagram shipped with the starter, not replacement image data.
STARTER_DIAGRAM = "docs/assets/vf_axes_kitti.jpg"
STARTER_DIAGRAM_BLOB = "9967c88daa81efd4e6de975e45f9f9ed2e40038a"
PROTECTED = re.compile(
    r"(^|/)(?:data|gold|local|coach_data)(?:/|$)|(^|/)\.env(?:\.|$)|"
    r"(^|/)(?:prelabel|calib)\.json$|(^|/)coach_|manifest|\.((?:bin|pcd|jpe?g|png|zip|xml|enc))$",
    re.IGNORECASE,
)
PUBLIC_ARTIFACT = re.compile(
    r"ket-qua/(?:audit_log\.csv|fix_log\.csv|qc\.csv|flags\.csv|batch_report(?:_sau_sua)?\.json|"
    r"diagnosis\.json|lo[1-6]_fixed\.json|present\.pdf|verdict_revised\.json)|templates/[^/]+\.(?:csv|json)"
)
CHECKPOINTS = {
    "plan": ("audit_plan.md",),
    "script": ("script_note.md",),
    "audit": ("audit_log.csv", "fix_log.csv"),
    "lock": ("prelabel_report.md", "model_defect_report.md", "decision.md"),
    "submit": ("present.pdf",),
}
ORDER = tuple(CHECKPOINTS)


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


def template_fields(name):
    with (ROOT / "templates" / name).open(newline="", encoding="utf-8") as handle:
        return set(next(csv.reader(handle)))


def nonempty(path):
    return path.is_file() and path.stat().st_size > 0


def verify_csv(out_dir, name, problems):
    try:
        return list(read_csv(out_dir / name, template_fields(name)))
    except (OSError, ValueError, csv.Error) as exc:
        problems.append(f"{name}: {exc}")
        return []


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_batch_report(out_dir, name, problems):
    try:
        doc = read_json(out_dir / name)
        if not isinstance(doc, list) or not doc:
            raise ValueError("cần danh sách {lot, flag, type, evidence}")
        seen = set()
        for i, entry in enumerate(doc):
            if (not isinstance(entry, dict) or entry.get("lot") not in LOTS or not isinstance(entry.get("flag"), bool)
                    or entry.get("type") not in LOT_TYPES or not isinstance(entry.get("evidence"), dict)):
                raise ValueError(f"mục {i} cần lot lo1–lo6, flag true/false, type L-*, evidence là dict")
            seen.add(entry["lot"])
        if seen != set(LOTS):
            raise ValueError(f"thiếu lô {', '.join(sorted(set(LOTS) - seen))}")
    except (OSError, ValueError) as exc:
        problems.append(f"{name}: {exc}")


def warn_root_cause(artifact, name, lot, *, checkpoint):
    if lot.get("verdict") in ("Hold", "Rework") and not valid_root_cause(lot.get("root_cause")):
        choices = ", ".join(sorted(ROOT_CAUSES))
        if checkpoint == "lock":
            impact = ("Ở lock-d25, đây chỉ là cảnh báo. "
                      "Coach tính điểm theo phán quyết cuối tại submit-d25.")
        else:
            impact = "Theo phán quyết cuối tại submit-d25, lô này nhận nửa điểm ô."
        print(f"Cảnh báo {artifact} {name}: root_cause cần là một trong {choices}. {impact}",
              file=sys.stderr)


def check_diagnosis(out_dir, problems, *, warn=True):
    try:
        doc = read_json(out_dir / "diagnosis.json")
        if not isinstance(doc, dict) or not isinstance(doc.get("group"), str) or not doc["group"].strip():
            raise ValueError("cần group")
        lots = doc.get("lots")
        if not isinstance(lots, dict) or set(lots) != set(LOTS):
            raise ValueError("lots cần đúng lo1 … lo6")
        if doc.get("verdict_revised") is not None:
            raise ValueError("đổi phán quyết ở verdict_revised.json sau mốc khóa")
        for name, lot in lots.items():
            if not isinstance(lot, dict) or not isinstance(lot.get("flag"), bool) or lot.get("type") not in LOT_TYPES:
                problems.append(f"diagnosis.json {name}: cần flag true/false và type L-*")
                continue
            if lot["flag"] != (lot["type"] != "L-NONE"):
                problems.append(f"diagnosis.json {name}: flag phải khớp type")
            if lot.get("verdict") not in VERDICTS:
                problems.append(f"diagnosis.json {name}: verdict là Release, Hold hoặc Rework")
            if warn:
                warn_root_cause("diagnosis.json", name, lot, checkpoint="lock")
            fixed = f"{name}_fixed.json"
            expected = fixed if nonempty(out_dir / fixed) else ""
            if lot.get("final_file") != expected:
                problems.append(f"diagnosis.json {name}: final_file cần là {expected!r} theo file đã dùng để rút QC")
        return doc
    except (OSError, ValueError) as exc:
        problems.append(f"diagnosis.json: {exc}")
        return None


def check_qc(out_dir, data_dir, doc, problems):
    rows = verify_csv(out_dir, "qc.csv", problems)
    if not doc:
        return {}
    try:
        files = {name: out_dir / f"{name}_fixed.json" if (out_dir / f"{name}_fixed.json").is_file()
                 else data_dir / name / "prelabel.json" for name in LOTS}
        for name, path in files.items():
            frames = read_json(path)["frames"]
            raw_frames = read_json(data_dir / name / "prelabel.json")["frames"]
            if set(frames) != set(raw_frames):
                raise ValueError(f"{name}: danh sách frame của file cuối phải khớp lô gốc")
        eligible = set(population(files))
        reviews = valid_reviews(rows, eligible)
        minimum, targets = qc_targets(eligible)
        sparse = require_sparse_hold(eligible, doc["lots"])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        problems.append(f"QC: {exc}")
        return {}
    if len(reviews) != len(rows):
        problems.append(f"qc.csv: {len(rows) - len(reviews)} dòng chưa chấm, trùng hoặc sai ID/lớp trên file cuối")
    if len(reviews) < minimum:
        problems.append(f"qc.csv: {len(reviews)} box đã kiểm, cần ít nhất {minimum}")
    counts = Counter(r["lot"] for r in reviews)
    thin = [f"{lot}={counts[lot]}/{targets[lot]}" for lot in LOTS if counts[lot] < targets[lot]]
    if thin:
        problems.append(f"qc.csv: chưa đủ box đã kiểm ({', '.join(thin)})")
    if sparse:
        detail = ", ".join(f"{lot}={n}" for lot, n in sparse.items())
        print(f"QC: giữ Hold cho lô thiếu box đủ điều kiện ({detail}). Rubric vẫn tính theo ngưỡng đủ mẫu.",
              file=sys.stderr)
    if minimum < MIN_QC_TOTAL:
        print(f"QC: tổng chỉ có {minimum} box đủ điều kiện. Kiểm toàn bộ, điểm QC vẫn theo rubric.",
              file=sys.stderr)
    decision = out_dir / "decision.md"
    seed = r"""seed\(\s*["']""" + re.escape(doc["group"]) + r"""["']\s*\)"""
    if decision.is_file() and not re.search(seed, decision.read_text(encoding="utf-8")):
        problems.append("decision.md: ghi seed theo mẫu random.seed(\"MÃ_NHÓM\")")
    return sparse


def check_staged_files(out_dir, checkpoint):
    try:
        relative = out_dir.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError as exc:
        raise ValueError("mốc lock/submit cần --out-dir nằm trong repo Git") from exc
    paths = ("TEAM.md", "src", relative)
    if checkpoint == "submit":
        paths += ("report/team",)
    changes = git(ROOT, "diff", "--name-only", "-z", "--", *paths)
    untracked = git(ROOT, "ls-files", "--others", "--exclude-standard", "-z", "--", *paths)
    tracked = git(ROOT, "ls-files", "-z", "--", *paths)
    if any(result.returncode for result in (changes, untracked, tracked)):
        raise ValueError("không so được nội dung đang làm với vùng stage")
    pending = sorted(set((changes.stdout + untracked.stdout).split("\0")) - {""})
    if pending:
        raise ValueError("hãy chạy git add lại sau khi lưu tệp: chưa stage bản hiện tại của " + ", ".join(pending))
    return set(tracked.stdout.rstrip("\0").split("\0"))


def tracked_leaks():
    result = git(ROOT, "ls-files", "--stage", "-z")
    if result.returncode:
        raise ValueError("không đọc được danh sách tệp đã stage")
    for item in result.stdout.split("\0"):
        if not item:
            continue
        metadata, name = item.split("\t", 1)
        mode, blob, stage = metadata.split()
        if name == STARTER_DIAGRAM and mode == "100644" and blob == STARTER_DIAGRAM_BLOB and stage == "0":
            continue
        if (not mode.startswith("100") or PROTECTED.search(name)
                or (Path(name).suffix.lower() in {".json", ".csv", ".pdf"} and not PUBLIC_ARTIFACT.fullmatch(name))):
            yield name


def check_submission(out_dir, checkpoint, data_dir):
    problems = []
    if checkpoint in {"lock", "submit"}:
        try:
            staged_files = check_staged_files(out_dir, checkpoint)
        except ValueError as exc:
            return [str(exc)]
    for cp in ORDER[:ORDER.index(checkpoint) + 1]:
        for name in CHECKPOINTS[cp]:
            if not nonempty(out_dir / name):
                problems.append(f"thiếu hoặc trống {name}")
        if cp == "script":
            if not nonempty(ROOT / "src" / "batch_checks.py"):
                problems.append("thiếu hoặc trống src/batch_checks.py")
            check_batch_report(out_dir, "batch_report.json", problems)
        if cp == "audit":
            audit = verify_csv(out_dir, "audit_log.csv", problems)
            if any(row["opened"] not in {"Y", "N"} or (row["opened"] == "Y" and not row["reviewer"].strip())
                   for row in audit):
                problems.append("audit_log.csv: opened là Y hoặc N, lượt Y cần reviewer")
            verify_csv(out_dir, "fix_log.csv", problems)
            check_batch_report(out_dir, "batch_report_sau_sua.json", problems)
        if cp == "lock":
            if len([p for p in out_dir.glob("tickets/TK-*.md") if nonempty(p)]) < 3:
                problems.append("cần ít nhất 3 tickets/TK-*.md")
            doc = check_diagnosis(out_dir, problems, warn=checkpoint == "lock")
            sparse = check_qc(out_dir, data_dir, doc, problems)
            try:
                if "TEAM.md" not in staged_files:
                    raise ValueError("thiếu TEAM.md trong vùng stage")
                team_members(ROOT)
            except (OSError, ValueError) as exc:
                problems.append(str(exc))
            problems.extend(f"tệp không được đưa lên fork public: {name}" for name in tracked_leaks())
            if checkpoint == "lock" and (out_dir / "verdict_revised.json").exists():
                problems.append("verdict_revised.json chỉ tạo sau lock-d25")
        if cp == "submit":
            report = ROOT / "report" / "team"
            if not nonempty(report / "group_report.md"):
                problems.append("thiếu report/team/group_report.md")
            check_member_reports(ROOT, staged_files)
            if doc:
                revised = read_revision(out_dir / "verdict_revised.json", doc["group"], doc["lots"], sparse) or {}
                for name, original in doc["lots"].items():
                    if name in revised:
                        warn_root_cause("verdict_revised.json", name, revised[name], checkpoint="submit")
                    elif isinstance(original, dict):
                        warn_root_cause("diagnosis.json", name, original, checkpoint="submit")
            check_after_lock(ROOT, "HEAD")
            # Also compare the proposed staged submission, before it has a commit or tag.
            tree = git(ROOT, "write-tree")
            if tree.returncode:
                raise ValueError("không đọc được nội dung đã stage")
            check_after_lock(ROOT, tree.stdout.strip(), staged=True)
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", choices=ORDER, default="submit")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "ket-qua")
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    try:
        problems = check_submission(args.out_dir, args.checkpoint, args.data)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        problems = [str(exc)]
    if problems:
        for issue in problems:
            print(f"✗ {issue}", file=sys.stderr)
        return 1
    print(f"Đủ cấu trúc hồ sơ ở mốc {args.checkpoint}. Đối chiếu nội dung trước khi gửi.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
