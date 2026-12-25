"""Checks without OpenFOAM: the car surface, the split into body and wheels, the moving parts and the table of forces."""
import csv
import gzip
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import trimesh

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from split_surface import split  # noqa: E402

ROWS = {r["part"]: (float(r["downforce_N"]), float(r["drag_N"])) for r in csv.DictReader(open(ROOT / "results" / "forces.csv"))}


@pytest.fixture(scope="module")
def car():
    with gzip.open(ROOT / "geometry" / "car_surface.stl.gz") as f:
        return trimesh.load(f, file_type="stl", process=True)


def test_surface_is_closed(car):
    assert car.is_watertight
    assert car.volume == pytest.approx(0.532, abs=0.002)
    assert car.extents == pytest.approx([5.36, 1.16, 2.0], abs=0.01)       # length, height, width in m


def test_frontal_area(car):
    """Shadow of the car on grids of 10 and 20 mm, extrapolated to a perfectly fine grid."""
    p = np.vstack([car.triangles_center, car.vertices])[:, 1:]
    p = p[p[:, 0] > 0]                                 # above the road
    area = [len(np.unique(np.floor(p / h).astype(int), axis=0)) * h * h for h in (0.01, 0.02)]
    assert 2 * area[0] - area[1] == pytest.approx(1.64, rel=0.02)


def test_wheels_are_found(car):
    parts = split(car)
    assert sum(m.sum() for m in parts.values()) == len(car.faces)
    for name, x in (("wheelFront", -1.966), ("wheelRear", 1.456)):
        c = car.triangles_center[parts[name]]
        assert abs(c[:, 0].mean() - x) < 0.05
        assert abs((c[:, 2] > 0).mean() - 0.5) < 0.05                       # as much on the left as on the right


def test_wheels_roll_without_slipping(tmp_path):
    (tmp_path / "0").mkdir()
    (tmp_path / "constant" / "polyMesh").mkdir(parents=True)
    boundary = tmp_path / "constant" / "polyMesh" / "boundary"
    boundary.write_text("2(top{type patch;nFaces 1;startFace 0;}sides{type patch;nFaces 1;startFace 1;})")
    subprocess.run([sys.executable, ROOT / "scripts" / "boundary_conditions.py"], cwd=tmp_path, check=True)
    text = (tmp_path / "0" / "U").read_text()
    wheels = re.findall(r"origin \((\S+) (\S+) 0\);axis \(0 0 1\);omega (\S+);", text)
    assert len(wheels) == 2
    for _, radius, omega in wheels:
        assert float(radius) * float(omega) == pytest.approx(50, abs=0.01)
    assert boundary.read_text().count("type symmetry;") == 2


def test_parts_add_up_to_the_car():
    whole = ROWS.pop("whole car")
    for i in (0, 1):
        assert sum(v[i] for v in ROWS.values()) == pytest.approx(whole[i], abs=2)
