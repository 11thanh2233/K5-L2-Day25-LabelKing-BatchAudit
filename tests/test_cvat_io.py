"""push and fetch-job against tests/fake_cvat, which mimics CVAT 2.83 frame numbering."""

import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def env_for(tmp_path, **extra):
    state = tmp_path / "cvat.json"
    env = dict(os.environ, PYTHONPATH=str(ROOT / "tests" / "fake_cvat"), FAKE_CVAT_STATE=str(state),
               CVAT_PASSWORD="fake", **extra)
    return state, env


def cli(script, *args, env):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                          env=env, capture_output=True, text=True)


def box(label="Car", x=10.0, **kw):
    return dict(label=label, x=x, y=0.0, z=-0.9, length=4.2, width=1.8, height=1.6, yaw=0.1, **kw)


def push(tmp_path, doc, env):
    pre = tmp_path / "prelabel.json"
    pre.write_text(json.dumps(doc))
    return cli("prelabel.py", "push", pre, "--host", "fake", "--user", "u", "--task", "1", env=env)


def test_push_json_carries_pp_id_score_and_warn(tmp_path):
    state, env = env_for(tmp_path)
    doc = {"frames": {"s01f12": [box(pp_id=7, score=0.834, warn="near_edge")], "s01f20": [box("Pedestrian", 5.0, pp_id=3, score=0.4)],
                      "s01f99": [box(pp_id=1, score=0.9)]}}
    res = push(tmp_path, doc, env)
    assert res.returncode == 0, res.stderr
    rows = json.loads(state.read_text())
    # s01f12 is source frame 12 = task index 1; s01f99 is not in the task and is skipped
    assert [(r["frame"], r["label_id"], r["points"][0]) for r in rows] == [(1, 1, 10.0), (5, 5, 5.0)]
    assert rows[0]["attributes"] == [{"spec_id": 11, "value": "7"}, {"spec_id": 12, "value": "0.83"},
                                     {"spec_id": 13, "value": "near_edge"}]
    assert len(rows[0]["points"]) == 16 and "bỏ qua 1" in res.stdout


def test_push_null_score_never_writes_a_default_score(tmp_path):
    state, env = env_for(tmp_path)
    # a box may ship with score = null; the other frame keeps its score
    doc = {"frames": {"s01f10": [box(pp_id=4, score=0.7)], "s01f12": [box(pp_id=5, score=None, warn=None)]}}
    assert push(tmp_path, doc, env).returncode == 0
    rows = json.loads(state.read_text())
    assert rows[0]["attributes"] == [{"spec_id": 11, "value": "4"}, {"spec_id": 12, "value": "0.70"}]
    assert rows[1]["attributes"] == [{"spec_id": 11, "value": "5"}]


def test_to_csv_keeps_null_score_boxes_under_min_score(tmp_path):
    pre, out = tmp_path / "p.json", tmp_path / "p.csv"
    pre.write_text(json.dumps({"frames": {"s01f10": [box(score=None), box(x=20.0, score=0.1), box(x=30.0, score=0.9)]}}))
    res = cli("prelabel.py", "to-csv", pre, "--out", out, "--min-score", "0.3", env=dict(os.environ))
    assert res.returncode == 0, res.stderr
    assert [float(r["x"]) for r in csv.DictReader(out.open(encoding="utf-8"))] == [10.0, 30.0]


def test_push_warns_when_task_has_no_attributes(tmp_path):
    state, env = env_for(tmp_path, FAKE_CVAT_NO_ATTRS="1")
    res = push(tmp_path, {"frames": {"s01f10": [box(pp_id=4, score=0.5)]}}, env)
    assert res.returncode == 0 and "templates/cvat_labels.json" in res.stdout
    assert json.loads(state.read_text())[0]["attributes"] == []


def test_push_refuses_a_task_that_already_has_boxes(tmp_path):
    state, env = env_for(tmp_path)
    doc = {"frames": {"s01f10": [box()]}}
    assert push(tmp_path, doc, env).returncode == 0
    res = push(tmp_path, doc, env)
    assert res.returncode == 2 and "Task đã có hộp" in res.stderr
    assert len(json.loads(state.read_text())) == 1


def test_label_template_matches_push_attributes():
    labels = json.loads((ROOT / "templates" / "cvat_labels.json").read_text(encoding="utf-8"))
    assert [l["name"] for l in labels] == ["Car", "Truck", "Bus", "Cyclist", "Pedestrian"]
    for l in labels:
        assert l["type"] == "cuboid"
        assert [(a["name"], a["input_type"], a["mutable"]) for a in l["attributes"]] == \
            [("pp_id", "text", True), ("pp_score", "text", True), ("warn", "text", True)]


def seed(state, frames):
    cuboid = lambda f: dict(type="cuboid", frame=f, label_id=1, points=[float(f), 0, -0.9, 0, 0, 0.1, 4.2, 1.8, 1.6] + [0] * 7)
    state.write_text(json.dumps([cuboid(f) for f in frames]))


def fetch(tmp_path, job, env):
    out = tmp_path / f"job{job}.csv"
    res = cli("quality_3d.py", "fetch-job", "--host", "fake", "--user", "u", "--job", job, "--out", out, env=env)
    assert res.returncode == 0, res.stderr
    rows = [(r["frame"], float(r["x"])) for r in csv.DictReader(out.open(encoding="utf-8"))]
    return rows, Path(f"{out}.frames.txt").read_text().split()


def test_fetch_gt_job_maps_absolute_included_frames_and_drops_deleted(tmp_path):
    state, env = env_for(tmp_path)
    seed(state, range(6))
    rows, frames = fetch(tmp_path, 2, env)
    # included source frames 12, 16, 20 -> indices 1, 3, 5; index 3 (s01f16) is deleted
    assert frames == ["s01f12", "s01f20"]
    assert rows == [("s01f12", 1.0), ("s01f20", 5.0)]


def test_fetch_annotation_job_covers_its_frame_range(tmp_path):
    state, env = env_for(tmp_path)
    seed(state, (0, 4))
    rows, frames = fetch(tmp_path, 1, env)
    assert frames == [f"s01f{n}" for n in (10, 12, 14, 16, 18, 20)]
    assert rows == [("s01f10", 0.0), ("s01f18", 4.0)]


def make_lots(data, lots=range(1, 7)):
    for n in lots:
        lot = data / f"lo{n}"
        lot.mkdir(parents=True)
        (lot / "cvat.zip").write_bytes(b"zip")
        (lot / "prelabel.json").write_text(json.dumps({"frames": {"s01f12": [box(pp_id=n, score=0.9)]}}))


def create(tmp_path, *extra, env):
    return cli("prelabel.py", "create", "--group", "n07", "--data", tmp_path / "data",
               "--host", "fake", "--user", "u", *extra, env=env)


def test_create_makes_one_named_task_per_lot_and_pushes_prelabels(tmp_path):
    state, env = env_for(tmp_path)
    make_lots(tmp_path / "data")
    res = create(tmp_path, env=env)
    assert res.returncode == 0, res.stderr
    tasks = json.loads(state.with_suffix(".tasks.json").read_text())
    assert [t["name"] for t in tasks] == [f"D25-N07-lo{n}" for n in range(1, 7)]
    assert tasks[0]["labels"] == ["Car", "Truck", "Bus", "Cyclist", "Pedestrian"]
    assert Path(tasks[2]["resources"][0]) == tmp_path / "data" / "lo3" / "cvat.zip"
    shapes = json.loads((tmp_path / "task3.json").read_text())
    assert len(shapes) == 1 and shapes[0]["frame"] == 1


def test_create_skips_existing_task_instead_of_duplicating(tmp_path):
    state, env = env_for(tmp_path)
    make_lots(tmp_path / "data")
    assert create(tmp_path, "--lot", "2", env=env).returncode == 0
    res = create(tmp_path, "--lot", "2", "--lot", "4", env=env)
    assert res.returncode == 0, res.stderr
    assert "đã có" in res.stdout
    names = [t["name"] for t in json.loads(state.with_suffix(".tasks.json").read_text())]
    assert names == ["D25-N07-lo2", "D25-N07-lo4"]
    assert len(json.loads((tmp_path / "task1.json").read_text())) == 1


def test_create_ignores_repeated_lot_arguments(tmp_path):
    state, env = env_for(tmp_path)
    make_lots(tmp_path / "data")
    res = create(tmp_path, "--lot", "3", "--lot", "1", "--lot", "3", env=env)
    assert res.returncode == 0, res.stderr
    tasks = json.loads(state.with_suffix(".tasks.json").read_text())
    assert [t["name"] for t in tasks] == ["D25-N07-lo3", "D25-N07-lo1"]


@pytest.mark.parametrize("has_frames", [True, False])
def test_create_recovers_existing_empty_task_in_place(tmp_path, has_frames):
    state, env = env_for(tmp_path)
    data = tmp_path / "data"
    make_lots(data)
    registry = state.with_suffix(".tasks.json")
    resource = str(data / "lo2" / "cvat.zip")
    existing = dict(name="D25-N07-lo2", resources=[resource] if has_frames else [])
    registry.write_text(json.dumps([existing]))
    res = create(tmp_path, "--lot", "2", env=env)
    assert res.returncode == 0, res.stderr
    assert json.loads(registry.read_text()) == [dict(existing, resources=[resource])]
    shapes = json.loads((tmp_path / "task1.json").read_text())
    assert len(shapes) == 1 and shapes[0]["frame"] == 1


def test_create_reports_existing_duplicate_names_before_writing(tmp_path):
    state, env = env_for(tmp_path)
    make_lots(tmp_path / "data")
    registry = state.with_suffix(".tasks.json")
    duplicates = [dict(name="D25-N07-lo2", resources=["existing.zip"])] * 2
    registry.write_text(json.dumps(duplicates))
    res = create(tmp_path, "--lot", "1", "--lot", "2", env=env)
    assert res.returncode == 2 and "D25-N07-lo2" in res.stderr and "1, 2" in res.stderr
    assert json.loads(registry.read_text()) == duplicates
    assert not (tmp_path / "task1.json").exists()


def test_create_rejects_incompatible_empty_task_without_partial_upload(tmp_path):
    state, env = env_for(tmp_path)
    data = tmp_path / "data"
    make_lots(data, [2])
    prelabel = data / "lo2" / "prelabel.json"
    prelabel.write_text(json.dumps({"frames": {"s01f12": [box()], "s01f99": [box()]}}))
    registry = state.with_suffix(".tasks.json")
    registry.write_text(json.dumps([dict(name="D25-N07-lo2", resources=["existing.zip"])]))
    res = create(tmp_path, "--lot", "2", env=env)
    assert res.returncode == 2 and "D25-N07-lo2" in res.stderr and "s01f99" in res.stderr
    assert not (tmp_path / "task1.json").exists()


def test_create_before_unlock_points_to_vault(tmp_path):
    _, env = env_for(tmp_path)
    res = create(tmp_path, env=env)
    assert res.returncode == 2
    assert "labkit.vault unlock" in res.stderr
