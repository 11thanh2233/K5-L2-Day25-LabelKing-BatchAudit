"""Offline checks for scripts/quality_3d.py on a synthetic six-lot batch with made-up systematic errors."""

import csv
import json
import math
import random
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import quality_3d as q  # noqa: E402

SIZES = {"Car": (4.2, 1.8, 1.6), "Cyclist": (1.8, 0.6, 1.7), "Pedestrian": (0.8, 0.7, 1.75)}
LOTS = ("lo1", "lo2", "lo3", "lo4", "lo5", "lo6")


def gold_batch(seed=7):
    rng = random.Random(seed)
    rows = []
    for lot in LOTS:
        for f in range(1, 7):
            frame = f"{lot}_f{f:02d}"
            for k, cls in enumerate(("Car", "Car", "Car", "Cyclist", "Pedestrian")):
                l, w, h = SIZES[cls]
                rows.append(dict(frame=frame, id=f"g{k}", cls=cls, occluded="0", x=-20 + 9 * k, y=rng.uniform(-15, 15),
                                 z=-1.7 + h / 2, l=l, w=w, h=h, yaw=rng.uniform(0, math.tau)))
    return rows


def inject(gold, seed=11):
    """Annotation = gold + small noise + one systematic error per lot, ghosts and deletions everywhere but lo6."""
    rng = random.Random(seed)
    ann = []
    for g in gold:
        a = dict(g, id="a" + g["id"])
        for key in ("x", "y", "z"):
            a[key] += rng.gauss(0, 0.03)
        lot = g["frame"][:3]
        if lot == "lo1" and g["cls"] == "Pedestrian":
            a["yaw"] = (a["yaw"] + math.pi) % math.tau
        if lot == "lo2" and g["cls"] == "Car":
            a.update(l=g["l"] * 1.12, w=g["w"] * 1.12, h=g["h"] * 1.12, z=a["z"] + 0.06 * g["h"])
        if lot == "lo3":
            a["z"] += 0.35
        if lot == "lo4":
            a["x"] += 0.42
            a["y"] -= 0.3
        ann.append(a)
    for lot in LOTS[:5]:
        frame = f"{lot}_f01"
        drop = [a for a in ann if a["frame"] == frame and a["cls"] == "Pedestrian"][0]
        ann.remove(drop)  # deleted object -> missing
        ann.append(dict(frame=f"{lot}_f02", id="ghost1", cls="Car", occluded="0", x=40, y=40, z=-0.9,
                        l=4.2, w=1.8, h=1.6, yaw=0.3))  # ghost -> extra
    return ann


def run(mode="bev"):
    gold = gold_batch()
    frames = sorted({b["frame"] for b in gold})
    summary, pairs, mismatches = q.compare(gold, inject(gold), frames, 0.5, mode, 80.0, r"^(lo\d)_")
    return summary, q.bias_table(pairs), mismatches


def flags(bias, lot, cls):
    return next(b for b in bias if b["lot"] == lot and b["cls"] == cls)["flags"]


def test_clean_lot_is_perfect_and_unflagged():
    summary, bias, _ = run()
    lo6 = summary["lots"]["lo6"]
    assert (lo6["precision"], lo6["recall"], lo6["accuracy"], lo6["chi_phi_sua"]) == (1.0, 1.0, 1.0, 0.0)
    assert all(not b["flags"] for b in bias if b["lot"] == "lo6")


def test_ghosts_and_deletions_count_as_extra_and_missing():
    summary, _, mismatches = run()
    for lot in ("lo1", "lo2", "lo3", "lo5"):
        assert summary["lots"][lot]["fp"] == 1 and summary["lots"][lot]["fn"] == 1
    assert {m["kind"] for m in mismatches if m["lot"] == "lo5"} == {"missing", "extra"}


def test_each_injected_bias_lands_in_its_own_cell():
    _, bias, _ = run()
    assert "heading_flip" in flags(bias, "lo1", "Pedestrian")
    assert {"rl", "rw", "rh"} <= set(flags(bias, "lo2", "Car"))
    assert "dz" in flags(bias, "lo3", "Car") and "dz" in flags(bias, "lo3", "Pedestrian")
    assert {"dx", "dy"} <= set(flags(bias, "lo4", "Car"))
    assert not flags(bias, "lo1", "Car") and not flags(bias, "lo5", "Car")


def test_bev_iou_is_blind_to_height_but_3d_iou_is_not():
    bev, _, _ = run("bev")
    three_d, _, _ = run("3d")
    assert bev["lots"]["lo3"]["fn"] == bev["lots"]["lo5"]["fn"] == 1  # only the deleted pedestrian
    assert bev["lots"]["lo3"]["edited"] == 0  # the cost formula does not see the lift at all
    # a 0.35 m lift on a 0.8 x 0.7 x 1.75 pedestrian leaves 3D-IoU ~0.67 and still matches,
    # but the cost now counts it as an edit
    assert three_d["lots"]["lo3"]["edited"] > bev["lots"]["lo3"]["edited"]


def test_large_shift_breaks_matching_for_small_classes():
    """A 0.52 m shift moves a 0.8 x 0.7 pedestrian or a 0.6 m wide cyclist below BEV-IoU 0.5:
    the box shows up as one missing plus one extra (cost 1.3), not as an edit (0.5). Cars still match."""
    summary, bias, mismatches = run()
    lo4 = [m for m in mismatches if m["lot"] == "lo4" and m["kind"] in ("missing", "extra")]
    assert {m["cls"] for m in lo4 if m["kind"] == "missing"} == {"Cyclist", "Pedestrian"}
    assert summary["lots"]["lo4"]["fn"] == 12  # 6 cyclists + 6 pedestrians (one of them also deleted)
    assert {"dx", "dy"} <= set(flags(bias, "lo4", "Car"))


def test_size_bias_of_12_percent_is_not_an_edit_under_bev_cost():
    """Car x1.12 keeps BEV-IoU at 1/1.12**2 = 0.80 > EDIT_IOU 0.7: only the bias table catches it."""
    summary, bias, _ = run()
    assert summary["lots"]["lo2"]["edited"] == 0
    assert next(b for b in bias if b["lot"] == "lo2" and b["cls"] == "Car")["rl"] == 1.12


def test_class_mismatch_is_not_a_true_positive():
    g = dict(frame="f", id="1", cls="Car", occluded="0", x=0, y=0, z=0, l=4, w=2, h=1.5, yaw=0)
    summary, _, mismatches = q.compare([g], [dict(g, id="2", cls="Truck")], ["f"])
    assert summary["total"]["tp"] == 0 and summary["total"]["class_mismatch"] == 1
    assert summary["total"]["precision"] == 0.0 and summary["total"]["f1"] == 0.0
    assert {m["kind"] for m in mismatches} == {"class_mismatch", "edit"}


def test_hungarian_beats_greedy_on_a_crossed_pair():
    base = dict(frame="f", cls="Car", occluded="0", z=0, w=2, h=1.5, yaw=0, l=4)
    gt = [dict(base, id="g1", x=0, y=0), dict(base, id="g2", x=2.6, y=0)]
    ann = [dict(base, id="a1", x=1.0, y=0), dict(base, id="a2", x=-1.6, y=0)]
    # greedy takes the best single pair (g1,a1, IoU 0.6) and leaves g2/a2 with nothing;
    # Hungarian pairs g1-a2 and g2-a1 (0.43 each)
    summary, _, _ = q.compare(gt, ann, ["f"], threshold=0.3)
    assert summary["total"]["matched"] == 2


def test_frame_list_counts_extras_on_frames_without_gt():
    g = dict(frame="f1", id="1", cls="Car", occluded="0", x=0, y=0, z=0, l=4, w=2, h=1.5, yaw=0)
    extra = dict(g, frame="f2", id="2")
    assert q.compare([g], [g, extra], ["f1"])[0]["total"]["fp"] == 0
    assert q.compare([g], [g, extra], ["f1", "f2"])[0]["total"]["fp"] == 1


def test_max_range_drops_far_boxes():
    g = dict(frame="f", id="1", cls="Car", occluded="0", x=60, y=0, z=0, l=4, w=2, h=1.5, yaw=0)
    assert q.compare([g], [], ["f"], max_range=50.0)[0]["total"]["fn"] == 0
    assert q.compare([g], [], ["f"], max_range=None)[0]["total"]["fn"] == 1


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(q.FIELDS)
        for b in rows:
            writer.writerow([b["frame"], b["id"], b["cls"], b["x"], b["y"], b["z"], b["l"], b["w"], b["h"],
                             b["yaw"], b["occluded"]])


def test_cli_end_to_end(tmp_path):
    gold = gold_batch()
    write(tmp_path / "gt.csv", gold)
    write(tmp_path / "ann.csv", inject(gold))
    out = subprocess.run([sys.executable, str(SCRIPTS / "quality_3d.py"), "compare", str(tmp_path / "gt.csv"),
                          str(tmp_path / "ann.csv"), "--lot-regex", r"^(lo\d)_", "--max-range", "0",
                          "--json", str(tmp_path / "q.json"), "--mismatches", str(tmp_path / "m.csv")],
                         capture_output=True, text=True, check=True)
    assert "TỔNG" in out.stdout and "lo1 Cyclist" in out.stdout
    report = json.loads((tmp_path / "q.json").read_text(encoding="utf-8"))
    assert report["total"]["fn"] == 5 + 11 and report["max_range"] is None
    assert sum(1 for _ in (tmp_path / "m.csv").open(encoding="utf-8")) > 10


def test_below_threshold_pairs_never_displace_a_valid_match():
    """Same crossed geometry at the default 0.5: IoU [[0.6, 0.43], [0.43, 0]]. Maximising the raw sum
    would pick the two 0.43 pairs and then drop both; only the 0.6 pair is eligible."""
    base = dict(frame="f", cls="Car", occluded="0", z=0, w=2, h=1.5, yaw=0, l=4)
    gt = [dict(base, id="g1", x=0, y=0), dict(base, id="g2", x=2.6, y=0)]
    ann = [dict(base, id="a1", x=1.0, y=0), dict(base, id="a2", x=-1.6, y=0)]
    total = q.compare(gt, ann, ["f"], threshold=0.5)[0]["total"]
    assert (total["matched"], total["fn"], total["fp"]) == (1, 1, 1)


def test_class_row_accuracy_excludes_cross_class_matches():
    g = dict(frame="f", cls="Car", occluded="0", y=0, z=0, l=4, w=2, h=1.5, yaw=0)
    gt = [dict(g, id="1", x=0), dict(g, id="2", x=10)]
    ann = [dict(g, id="a", x=0), dict(g, id="b", x=10, cls="Truck")]
    car = q.compare(gt, ann, ["f"])[0]["classes"]["Car"]
    assert car["accuracy"] == 0.5  # 1 tp / (2 gt + 1 ann - 1 same-class match)


def test_duplicate_frames_are_rejected():
    import pytest
    with pytest.raises(ValueError):
        q.read_frames("f1,f2,f1", [])


def test_frame_step_parsing():
    assert q.frame_step("") == 1 and q.frame_step(None) == 1 and q.frame_step("step=3") == 3


def test_outputs_never_alias_inputs_or_each_other(tmp_path):
    gold = gold_batch()
    write(tmp_path / "gt.csv", gold)
    write(tmp_path / "ann.csv", gold)
    before = (tmp_path / "gt.csv").read_bytes()
    cli = [sys.executable, str(SCRIPTS / "quality_3d.py"), "compare", str(tmp_path / "gt.csv"), str(tmp_path / "ann.csv")]
    for extra in (["--json", str(tmp_path / "gt.csv")],
                  ["--json", str(tmp_path / "o"), "--mismatches", str(tmp_path / "o")]):
        assert subprocess.run(cli + extra, capture_output=True).returncode == 2
    assert (tmp_path / "gt.csv").read_bytes() == before and not (tmp_path / "o").exists()


def test_non_finite_or_flat_boxes_are_rejected(tmp_path):
    import pytest
    g = dict(frame="f", id="1", cls="Car", occluded="0", x=float("nan"), y=0, z=0, l=4, w=2, h=1.5, yaw=0)
    write(tmp_path / "nan.csv", [g])
    write(tmp_path / "flat.csv", [dict(g, x=0, l=0)])
    for name in ("nan.csv", "flat.csv"):
        with pytest.raises(ValueError):
            q.read_snapshot(tmp_path / name)


def test_invalid_numeric_options_are_rejected(tmp_path):
    gold = gold_batch()
    write(tmp_path / "gt.csv", gold)
    write(tmp_path / "ann.csv", gold)
    cli = [sys.executable, str(SCRIPTS / "quality_3d.py"), "compare", str(tmp_path / "gt.csv"), str(tmp_path / "ann.csv")]
    for extra in (["--iou", "nan"], ["--iou", "0"], ["--iou", "1.5"], ["--max-range", "-1"],
                  ["--max-range", "nan"], ["--tol-yaw", "inf"], ["--tol-size", "-0.1"]):
        assert subprocess.run(cli + extra, capture_output=True).returncode == 2, extra
    assert subprocess.run(cli + ["--max-range", "0"], capture_output=True).returncode == 0


def test_cost_counts_deletions_on_frames_left_empty(tmp_path):
    box = dict(id="1", cls="Car", occluded="0", x=10, y=0, z=0, l=4, w=2, h=1.5, yaw=0)
    write(tmp_path / "pre.csv", [dict(box, frame="f1"), dict(box, frame="f2")])
    write(tmp_path / "fin.csv", [dict(box, frame="f2")])
    out = subprocess.run([sys.executable, str(SCRIPTS / "prelabel.py"), "cost", str(tmp_path / "pre.csv"),
                          str(tmp_path / "fin.csv")], capture_output=True, text=True, check=True)
    total = json.loads(out.stdout)
    assert total["deleted"] == 1 and total["kept"] == 1 and total["chi_phi_sua"] == 0.3
