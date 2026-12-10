"""Lock and unlock the Day 25 lot package with a password the coach reads out in class.

The six lots for the whole class ship as one encrypted file on the repo's GitHub Release, so
anyone can download it early but nobody can open it before the coach announces the password.
Only the Python standard library is used: PBKDF2-HMAC-SHA256 derives the keys, SHAKE-256
produces the keystream, and HMAC-SHA256 over the whole file rejects a wrong password or a
damaged download before anything is written.

  python -m labkit.vault unlock d25-lots.enc --out data       # học viên, sau khi coach đọc mật khẩu
  python -m labkit.vault lock out/K5ALL/lots --out d25-lots.enc  # coach, trước buổi học

File layout: MAGIC | salt (16) | nonce (16) | ciphertext | tag (32). The plaintext is a tar of
lo1 ... lo6.
"""

import argparse
import getpass
import hashlib
import hmac
import io
import os
from pathlib import Path
import secrets
import sys
import tarfile

MAGIC = b"D25LOTS1"
ITERATIONS = 600_000
CHUNK = 1 << 20
LOTS = tuple(f"lo{i}" for i in range(1, 7))


def _keys(password: str, salt: bytes) -> tuple[bytes, bytes]:
    raw = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS, dklen=64)
    return raw[:32], raw[32:]


def _xor(data: bytes, key: bytes, nonce: bytes) -> bytes:
    out = bytearray()
    for n, start in enumerate(range(0, len(data), CHUNK)):
        block = data[start:start + CHUNK]
        stream = hashlib.shake_256(key + nonce + n.to_bytes(8, "big")).digest(len(block))
        out += (int.from_bytes(block, "big") ^ int.from_bytes(stream, "big")).to_bytes(len(block), "big")
    return bytes(out)


def lock(lots_dir: Path, out: Path, password: str) -> None:
    missing = [lot for lot in LOTS if not (lots_dir / lot / "prelabel.json").is_file()]
    if missing:
        raise ValueError(f"{lots_dir} thiếu lô: {' '.join(missing)}")
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        for lot in LOTS:
            tar.add(lots_dir / lot, arcname=lot)
    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(16)
    enc_key, mac_key = _keys(password, salt)
    body = MAGIC + salt + nonce + _xor(buf.getvalue(), enc_key, nonce)
    out.write_bytes(body + hmac.new(mac_key, body, "sha256").digest())


def unlock(archive: Path, out: Path, password: str) -> list[str]:
    blob = archive.read_bytes()
    head = len(MAGIC) + 32
    if not blob.startswith(MAGIC) or len(blob) < head + 32:
        raise ValueError(f"{archive} không phải gói lô Day 25")
    salt, nonce = blob[len(MAGIC):len(MAGIC) + 16], blob[len(MAGIC) + 16:head]
    enc_key, mac_key = _keys(password, salt)
    if not hmac.compare_digest(hmac.new(mac_key, blob[:-32], "sha256").digest(), blob[-32:]):
        raise ValueError("Sai mật khẩu, hoặc file tải về bị hỏng. Chờ coach công bố mật khẩu rồi thử lại.")
    existing = [lot for lot in LOTS if (out / lot).exists()]
    if existing:
        raise ValueError(f"{out} đã có {' '.join(existing)}. Xoá hoặc đổi tên trước khi mở lại.")
    with tarfile.open(fileobj=io.BytesIO(_xor(blob[head:-32], enc_key, nonce)), mode="r") as tar:
        members = tar.getmembers()
        if any(m.name.split("/")[0] not in LOTS for m in members):
            raise ValueError("gói có đường dẫn lạ, dừng lại")
        out.mkdir(parents=True, exist_ok=True)
        tar.extractall(out, filter="data")
    return [lot for lot in LOTS if (out / lot).is_dir()]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("unlock", help="giải mã gói lô vào data/")
    u.add_argument("archive", type=Path)
    u.add_argument("--out", type=Path, default=Path("data"))
    k = sub.add_parser("lock", help="(coach) mã hoá thư mục lots/ thành một file")
    k.add_argument("lots", type=Path)
    k.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    password = os.environ.get("D25_PASSWORD") or getpass.getpass("Mật khẩu coach công bố: ")
    try:
        if args.cmd == "lock":
            lock(args.lots, args.out, password)
            print(f"Đã ghi {args.out} ({args.out.stat().st_size / 1e6:.1f} MB)")
        else:
            lots = unlock(args.archive, args.out, password)
            print(f"Đã mở {len(lots)} lô vào {args.out}: {' '.join(lots)}")
    except (OSError, ValueError, tarfile.TarError) as exc:
        print(exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
