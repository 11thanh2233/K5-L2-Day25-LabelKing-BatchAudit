import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run(*args, cwd=ROOT):
    return subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=cwd,
                          capture_output=True, encoding="utf-8")

class ReleaseChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp_path = Path(temp.name)

    def test_vertical_only_edit_counts(self):
        tmp_path = self.tmp_path
        fields = "frame,id,class,x,y,z,l,w,h,yaw,occluded"
        for name, z in (("pre", -0.5), ("final", -0.9)):
            (tmp_path / f"{name}.csv").write_text(
                f"{fields}\ns01f00,p1,Car,10,0,{z},4.4,1.8,1.5,0,0\n", encoding="utf-8")
        result = run("scripts/prelabel.py", "cost", tmp_path / "pre.csv", tmp_path / "final.csv")
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout)["chi_phi_sua"] == 0.5

    def test_qc_incomplete_never_releases(self):
        tmp_path = self.tmp_path
        qc = tmp_path / "qc.csv"
        with qc.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(("lot", "frame", "box_id", "class", "lot_sha256", "reviewer", "code", "level", "note"))
            writer.writerows(("lo1", "s01f00", f"p{i}", "Car", "a" * 64, "", "", "", "") for i in range(1, 9))
        result = run("scripts/qc_sample.py", "summary", qc)
        assert "Release" not in result.stdout

    def test_setup_rejects_incomplete_full_package(self):
        tmp_path = self.tmp_path
        lot = tmp_path / "lo1"
        (lot / "lidar").mkdir(parents=True)
        (lot / "lidar" / "s01f00.bin").write_bytes(bytes(16))
        (lot / "prelabel.json").write_text('{"frames":{"s01f00":[]}}', encoding="utf-8")
        (lot / "calib.json").write_text("{}", encoding="utf-8")
        (lot / "cvat.zip").touch()
        result = run("check_setup.py", "--data", tmp_path)
        assert result.returncode != 0
        assert "lo6" in result.stderr

    def test_setup_flags_raw_data_names_staged_in_public_fork(self):
        tmp_path = self.tmp_path
        for name in (".gitignore",):
            (tmp_path / name).write_bytes((ROOT / name).read_bytes())
        subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
        (tmp_path / "ket-qua").mkdir()
        (tmp_path / "ket-qua" / "calib.json").write_text("{}", encoding="utf-8")
        result = subprocess.run(["git", "check-ignore", "ket-qua/calib.json"], cwd=tmp_path)
        assert result.returncode == 0

    def test_qc_cannot_reuse_review_after_geometry_changed(self):
        tmp_path = self.tmp_path
        from labkit.qc_contract import population, valid_reviews

        path = tmp_path / "prelabel.json"
        frames = {"s01f00": [{"x": 10.0, "y": 0.0, "z": -0.95, "label": "Car"}]}
        path.write_text(json.dumps({"frames": frames}), encoding="utf-8")
        keys = population({"lo1": path})
        lot, frame, box, label, digest = keys[0]
        row = {"lot": lot, "frame": frame, "box_id": box, "class": label, "reviewer": "P1",
               "code": "OK", "level": "", "lot_sha256": digest}
        assert valid_reviews([row], set(keys))
        frames[frame][0]["z"] += 0.4
        path.write_text(json.dumps({"frames": frames}), encoding="utf-8")
        assert not valid_reviews([row], set(population({"lo1": path})))
