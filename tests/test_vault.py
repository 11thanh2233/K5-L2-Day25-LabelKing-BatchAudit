"""The shared lot package opens only with the coach's password and round-trips byte for byte."""

import pytest

from labkit import vault


@pytest.fixture(autouse=True)
def fast_kdf(monkeypatch):
    monkeypatch.setattr(vault, "ITERATIONS", 1000)


def make_lots(root):
    for n in range(1, 7):
        lot = root / f"lo{n}"
        (lot / "lidar").mkdir(parents=True)
        (lot / "prelabel.json").write_text(f'{{"lot": {n}}}')
        (lot / "lidar" / "a.bin").write_bytes(bytes(range(256)) * (5000 if n == 1 else 1))


def test_round_trip(tmp_path):
    make_lots(tmp_path / "lots")
    enc = tmp_path / "d25-lots.enc"
    vault.lock(tmp_path / "lots", enc, "đúng-mật-khẩu")
    assert b"prelabel" not in enc.read_bytes()
    assert vault.unlock(enc, tmp_path / "data", "đúng-mật-khẩu") == list(vault.LOTS)
    for n in range(1, 7):
        for rel in ("prelabel.json", "lidar/a.bin"):
            assert (tmp_path / "data" / f"lo{n}" / rel).read_bytes() == (tmp_path / "lots" / f"lo{n}" / rel).read_bytes()


def test_wrong_password_writes_nothing(tmp_path):
    make_lots(tmp_path / "lots")
    enc = tmp_path / "d25-lots.enc"
    vault.lock(tmp_path / "lots", enc, "right")
    with pytest.raises(ValueError, match="Sai mật khẩu"):
        vault.unlock(enc, tmp_path / "data", "wrong")
    assert not (tmp_path / "data").exists()


def test_tampered_file_is_rejected(tmp_path):
    make_lots(tmp_path / "lots")
    enc = tmp_path / "d25-lots.enc"
    vault.lock(tmp_path / "lots", enc, "pw")
    blob = bytearray(enc.read_bytes())
    blob[100] ^= 1
    enc.write_bytes(bytes(blob))
    with pytest.raises(ValueError):
        vault.unlock(enc, tmp_path / "data", "pw")


def test_lock_refuses_incomplete_package(tmp_path):
    make_lots(tmp_path / "lots")
    (tmp_path / "lots" / "lo6" / "prelabel.json").unlink()
    with pytest.raises(ValueError, match="lo6"):
        vault.lock(tmp_path / "lots", tmp_path / "x.enc", "pw")


def test_unlock_does_not_overwrite_existing_lots(tmp_path):
    make_lots(tmp_path / "lots")
    enc = tmp_path / "d25-lots.enc"
    vault.lock(tmp_path / "lots", enc, "pw")
    (tmp_path / "data" / "lo1").mkdir(parents=True)
    with pytest.raises(ValueError, match="lo1"):
        vault.unlock(enc, tmp_path / "data", "pw")
