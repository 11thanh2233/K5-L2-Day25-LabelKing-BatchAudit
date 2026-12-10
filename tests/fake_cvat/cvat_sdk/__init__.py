"""Minimal stand-in for cvat_sdk so push and fetch-job can be tested without a CVAT server.

One 3D task built from source frames 10, 12, ..., 20, like a real task created with
data_params={"start_frame": 10, "frame_step": 2}: meta.start_frame=10, frame_filter="step=2".
As in CVAT 2.83:
  - annotation `frame` values and a job's start_frame/stop_frame are task-relative indices
    into meta.frames (0..5); shapes outside that range are dropped;
  - a GT job's included_frames are absolute source frame numbers (12 -> index 1);
  - job metadata deleted_frames are task-relative indices.
Job 1 is a normal annotation job over the whole task. Job 2 is the GT job over source frames
12, 16, 20 with frame 16 (index 3) deleted. Each label carries text attributes pp_id, pp_score
and warn (spec ids 10*label+1..3) unless FAKE_CVAT_NO_ATTRS is set. Shapes live in the JSON file named by FAKE_CVAT_STATE.
"""

import json
import os
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace as NS

START_FRAME, STEP = 10, 2
FRAMES = [f"s01f{START_FRAME + STEP * i:02d}.pcd" for i in range(6)]
CLASSES = ("Car", "Truck", "Bus", "Cyclist", "Pedestrian")


def _state():
    return Path(os.environ["FAKE_CVAT_STATE"])


def _rows(path):
    return json.loads(path.read_text()) if path.exists() else []


def _labels():
    labels = []
    for i, name in enumerate(CLASSES, 1):
        names = () if os.environ.get("FAKE_CVAT_NO_ATTRS") else ("pp_id", "pp_score", "warn")
        attrs = [NS(name=a, id=10 * i + k) for k, a in enumerate(names, 1)]
        labels.append(NS(name=name, id=i, attributes=attrs))
    return labels


def _annotations(path):
    shapes = [NS(id=n, type=NS(value=r["type"]), frame=r["frame"], label_id=r["label_id"],
                 points=r["points"], occluded=False) for n, r in enumerate(_rows(path), 1)]
    return NS(shapes=shapes, tracks=[], tags=[])


class _Task:
    def __init__(self, task_id=1, record=None):
        self.id = task_id
        self.state = _state() if record is None else _state().with_name(f"task{task_id}.json")
        if record is None or record["resources"]:
            self.size = len(FRAMES)

    def upload_data(self, resources):
        path, tasks = _created()
        tasks[self.id - 1]["resources"] = [str(r) for r in resources]
        path.write_text(json.dumps(tasks))

    def fetch(self):
        self.size = len(FRAMES) if _created()[1][self.id - 1]["resources"] else 0

    def get_meta(self):
        size = getattr(self, "size", 0)
        return NS(start_frame=START_FRAME, frame_filter=f"step={STEP}", size=size,
                  frames=[NS(name=n) for n in FRAMES[:size]])

    def get_labels(self):
        return _labels()

    def get_annotations(self):
        return _annotations(self.state)

    def update_annotations(self, data):
        rows = _rows(self.state)
        for s in data.shapes:
            if 0 <= s.frame < len(FRAMES):
                rows.append(dict(type=s.type, frame=s.frame, label_id=s.label_id, points=s.points,
                                 attributes=[vars(a) for a in s.attributes]))
        self.state.write_text(json.dumps(rows))


class _Job:
    def __init__(self, job_id):
        self.id, self.task_id = job_id, 1
        if job_id == 1:
            self.type, self.start_frame, self.stop_frame = "annotation", 0, len(FRAMES) - 1
            self._meta = NS(included_frames=None, deleted_frames=[])
        else:
            self.type, self.start_frame, self.stop_frame = "ground_truth", 1, 5
            self._meta = NS(included_frames=[12, 16, 20], deleted_frames=[3])

    def get_meta(self):
        return self._meta

    def get_annotations(self):
        return _annotations(_state())


def _created():
    path = Path(os.environ["FAKE_CVAT_REGISTRY"])
    return path, (json.loads(path.read_text()) if path.exists() else [])


def _list_tasks():
    return [NS(name=t["name"], id=n) for n, t in enumerate(_created()[1], 1)]


def _retrieve_task(task_id):
    tasks = _created()[1]
    return _Task(task_id, tasks[task_id - 1] if tasks else None)


def _create_from_data(spec, resources, **kw):
    """Record the created task; each new task gets its own empty shape file."""
    path, tasks = _created()
    tasks.append({"name": spec["name"], "labels": [label["name"] for label in spec["labels"]],
                  "resources": [str(r) for r in resources]})
    path.write_text(json.dumps(tasks))
    return _retrieve_task(len(tasks))


@contextmanager
def make_client(host, credentials):
    os.environ.setdefault("FAKE_CVAT_REGISTRY", str(_state().with_suffix(".tasks.json")))
    yield NS(tasks=NS(retrieve=_retrieve_task, list=_list_tasks, create_from_data=_create_from_data),
             jobs=NS(retrieve=_Job))


models = NS(LabeledShapeRequest=lambda **kw: NS(**kw),
            PatchedLabeledDataRequest=lambda **kw: NS(**kw),
            AttributeValRequest=lambda **kw: NS(**kw))
