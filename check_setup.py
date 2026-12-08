#!/usr/bin/env python3
"""Check Python, starter commands, and optional Day 25 inputs."""

import argparse
from collections import Counter
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import urlopen
from zipfile import is_zipfile

from labkit.qc_contract import LOTS


ROOT = Path(__file__).resolve().parent
SCRIPTS = (
    "src/batch_checks.py", "scripts/prelabel.py", "scripts/quality_3d.py",
    "scripts/fix_lot.py", "scripts/qc_sample.py", "scripts/audit_report.py",
)


def check_data(data, required):
    problems = []
    for lot in required:
        folder = data / lot
        try:
            frames = json.loads((folder / "prelabel.json").read_text(encoding="utf-8"))["frames"]
            if not isinstance(frames, dict) or not frames:
                raise ValueError("prelabel.json cần danh sách frame")
            for frame, boxes in frames.items():
                if not re.fullmatch(r"s\d{2}f\d{2}", frame) or not isinstance(boxes, list):
                    raise ValueError(f"frame không hợp lệ: {frame}")
                lidar = folder / "lidar" / f"{frame}.bin"
                size = lidar.stat().st_size
                if not size or size % 16:
                    raise ValueError(f"BIN sai kích thước: {lidar.name}")
            if not (folder / "calib.json").is_file() or not is_zipfile(folder / "cvat.zip"):
                raise ValueError("thiếu calib.json hoặc cvat.zip hợp lệ")
        except (OSError, TypeError, KeyError, ValueError) as exc:
            problems.append(f"{lot}: {exc}")
    return problems


def version_pair(value):
    match = re.match(r"^(\d+)\.(\d+)", value)
    return tuple(map(int, match.groups())) if match else ()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, help="thư mục chứa gói lô")
    parser.add_argument("--lots", nargs="+", choices=LOTS, help="chỉ kiểm các lô được giao sau khi chia máy")
    parser.add_argument("--counts", action="store_true", help="in số frame và box theo lớp cho kế hoạch T2")
    parser.add_argument("--cvat-url", help="địa chỉ CVAT local")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.exit(1, "Cần Python 3.10 trở lên.\n")
    if (args.lots or args.counts) and not args.data:
        parser.error("--lots và --counts cần --data")
    if args.counts and args.lots:
        parser.error("T2 cần thống kê đủ sáu lô trên máy giữ gói đầy đủ")

    problems = []
    for script in SCRIPTS:
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(ROOT / script), "--help"],
            capture_output=True, text=True, encoding="utf-8",
        )
        if result.returncode:
            details = result.stderr.strip().splitlines()
            problems.append(f"{script}: {details[-1] if details else result.returncode}")
    sdk = None
    try:
        sdk = version("cvat-sdk")
    except PackageNotFoundError:
        problems.append("Thiếu cvat-sdk. Cài phụ thuộc trong requirements.txt.")
    if args.data:
        problems.extend(check_data(args.data, args.lots or LOTS))
    if args.cvat_url:
        try:
            url = urlsplit(args.cvat_url)
            if url.scheme not in {"http", "https"} or not url.netloc or url.query or url.fragment:
                raise ValueError("Cần địa chỉ bắt đầu bằng http:// hoặc https://")
            with urlopen(args.cvat_url.rstrip("/") + "/api/server/about", timeout=5) as response:
                server = str(json.load(response).get("version", ""))
            server_pair = version_pair(server)
            if not server_pair or server_pair[0] != 2 or server_pair < (2, 83):
                raise ValueError(f"CVAT {server or '?'} cần nâng lên 2.83.x hoặc bản 2.x mới hơn")
            if sdk and version_pair(sdk) != server_pair:
                major, minor = server_pair
                raise ValueError(f'CVAT {server} và SDK {sdk} lệch nhánh. Chạy python -m pip install "cvat-sdk=={major}.{minor}.*".')
        except (URLError, OSError, ValueError) as exc:
            problems.append(f"Chưa xác minh được CVAT: {exc}")
    if problems:
        for issue in problems:
            print(f"✗ {issue}", file=sys.stderr)
        parser.exit(1, "Chưa sẵn sàng.\n")
    print("Sẵn sàng. Các lệnh starter mở được.")
    if args.counts:
        for lot in LOTS:
            frames = json.loads((args.data / lot / "prelabel.json").read_text(encoding="utf-8"))["frames"]
            counts = Counter(box["label"] for boxes in frames.values() for box in boxes)
            print(f"{lot}: {len(frames)} frame, {dict(sorted(counts.items()))}")
    if not (args.data and args.cvat_url):
        print("Kiểm thêm CVAT local bằng --cvat-url http://localhost:8080 và gói lô bằng --data data.")


if __name__ == "__main__":
    main()
