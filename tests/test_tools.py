"""Selftest of the Day 25 student tools on six synthetic lots: no VF data needed.

Run: python -m unittest discover tests
"""

import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
FRAMES = ("s01f00", "s01f20", "s02f00", "s02f20")
CAR_X = (10.0, 20.0, -12.0)
AUDIT_FIELDS = "lot,frame,box_id,class,pass,reviewer,opened,code,level,scope,fixed,note".split(",")


def scene():
    """Flat ground at z=-1.7 plus three solid cars along the x axis."""
    rng = np.random.default_rng(0)
    ground = np.c_[rng.uniform(-30, 30, (20000, 2)), np.full(20000, -1.7)]
    cars = [np.c_[rng.uniform(cx - 2.2, cx + 2.2, 800), rng.uniform(-0.9, 0.9, 800),
                  rng.uniform(-1.7, -0.2, 800)] for cx in CAR_X]
    pts = np.vstack([ground, *cars])
    return np.c_[pts, np.zeros(len(pts))].astype("<f4")


def lot_doc(name, lift=0.0):
    box = {"y": 0.0, "length": 4.4, "width": 1.8, "height": 1.5, "yaw": 0.0, "label": "Car", "score": 0.9}
    frames = {f: [dict(box, x=x, z=-0.95 + lift) for x in CAR_X] for f in FRAMES}
    return {"meta": {"lot": name}, "frames": frames}


def run(*args, check=True):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, check=check, cwd=ROOT)


class ToolTest(unittest.TestCase):
    LIFTED = "lo5"

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.data = cls.tmp / "data"
        cloud = scene()
        for i in range(1, 7):
            name = f"lo{i}"
            lidar = cls.data / name / "lidar"
            lidar.mkdir(parents=True)
            for frame in FRAMES:
                cloud.tofile(lidar / f"{frame}.bin")
            doc = lot_doc(name, lift=0.6 if name == cls.LIFTED else 0.0)
            (cls.data / name / "prelabel.json").write_text(json.dumps(doc), encoding="utf-8")
        cls.out = cls.tmp / "ket-qua"
        cls.out.mkdir()

    def batch(self, out, fixed=None):
        args = [ROOT / "src" / "batch_checks.py", self.data, "--out", out, "--flags", self.tmp / "flags.csv"]
        run(*args, *(["--fixed", fixed] if fixed else []))
        return {e["lot"]: e for e in json.loads(out.read_text(encoding="utf-8"))}

    def test_starter_flags_only_the_lifted_lot(self):
        report = self.batch(self.tmp / "report.json")
        self.assertEqual(sorted(report), [f"lo{i}" for i in range(1, 7)])
        for name, entry in report.items():
            self.assertEqual(entry["type"], "L-Z" if name == self.LIFTED else "L-NONE", name)
            self.assertEqual(entry["flag"], name == self.LIFTED, name)
        self.assertIn("median_base_car", report[self.LIFTED]["evidence"])
        with (self.tmp / "flags.csv").open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertTrue(rows and all(r["lot"] == self.LIFTED and r["code"] == "E2" for r in rows))

    def test_fix_lot_then_recheck_clears_the_flag(self):
        fixed = self.tmp / "fixed"
        fixed.mkdir()
        target = fixed / f"{self.LIFTED}_fixed.json"
        run(SCRIPTS / "fix_lot.py", self.data / self.LIFTED / "prelabel.json", "--out", target, "--dz", "-0.6")
        doc = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(set(doc["frames"]), set(FRAMES))
        self.assertAlmostEqual(doc["frames"][FRAMES[0]][0]["z"], -0.95, places=6)
        self.assertNotEqual(run(SCRIPTS / "fix_lot.py", self.data / self.LIFTED / "prelabel.json",
                                "--out", target, "--dz", "-0.6", check=False).returncode, 0)
        report = self.batch(self.tmp / "report_fixed.json", fixed=fixed)
        self.assertTrue(all(e["type"] == "L-NONE" for e in report.values()))

    def test_qc_draw_is_seeded_and_covers_every_lot(self):
        first, second = self.tmp / "qc1.csv", self.tmp / "qc2.csv"
        run(SCRIPTS / "qc_sample.py", "draw", self.data, "--group", "N07", "--out", first)
        run(SCRIPTS / "qc_sample.py", "draw", self.data, "--group", "N07", "--out", second)
        self.assertEqual(first.read_text(encoding="utf-8"), second.read_text(encoding="utf-8"))
        with first.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertGreaterEqual(len(rows), 60)
        for i in range(1, 7):
            self.assertGreaterEqual(sum(r["lot"] == f"lo{i}" for r in rows), 8)
        for row in rows:
            row.update(reviewer='A', code='OK')
        lot = [r for r in rows if r["lot"] == "lo1"]
        lot[0].update(reviewer="A", code="E1", level="nang")  # one scattered box error
        for r in [r for r in rows if r["lot"] == "lo2"][:4]:  # the same error on half the sample
            r.update(reviewer="A", code="e2", level="chinh")
        with first.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        summary = run(SCRIPTS / "qc_sample.py", "summary", first).stdout
        verdict = {line.split(" | ")[0]: line.rsplit(" | ", 1)[1] for line in summary.splitlines()[1:]}
        self.assertEqual((verdict["lo1"], verdict["lo2"], verdict["lo3"]), ("Release", "Rework", "Release"))
        self.assertIn("E2 4/", next(line for line in summary.splitlines() if line.startswith("lo2 ")))

    def test_audit_report_counts_openings_only(self):
        log = self.tmp / "audit_log.csv"
        rows = [dict.fromkeys(AUDIT_FIELDS, "") | {"lot": "lo1", "frame": FRAMES[0], "box_id": f"p{k}",
                                                   "class": "Car", "pass": "2", "reviewer": "A",
                                                   "opened": "Y" if k < 3 else "N", "code": "E2" if k == 1 else "OK"}
                for k in range(1, 6)]
        with log.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, AUDIT_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        result = json.loads(run(SCRIPTS / "audit_report.py", log).stdout)
        self.assertEqual((result["opened"], result["budget_left"]), (2, 38))
        self.assertEqual(result["code_by_lot"], {"lo1|E2": 1})

    def test_labkit_checks_files_per_checkpoint(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        self.assertEqual(run("-m", "labkit", "--checkpoint", "plan", "--out-dir", empty, check=False).returncode, 1)
        plan = self.tmp / "plan"
        plan.mkdir()
        (plan / "audit_plan.md").write_text("# Kế hoạch\n", encoding="utf-8")
        self.assertEqual(run("-m", "labkit", "--checkpoint", "plan", "--out-dir", plan, check=False).returncode, 0)
        self.assertEqual(run("-m", "labkit", "--checkpoint", "script", "--out-dir", plan, check=False).returncode, 1)


if __name__ == "__main__":
    unittest.main()
