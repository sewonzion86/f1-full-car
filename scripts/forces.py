"""Downforce and drag of the car and of its parts, from the pressure on the surface.

    python scripts/forces.py work/case 460 480 500        mean of the saved iterations

Writes work/car_forces.json. Needs numpy and pyvista.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pyvista as pv

RHO, SPEED, FRONTAL_AREA = 1.225, 50.0, 1.64          # kg/m3, m/s, m2
FRONT_AXLE, REAR_AXLE = -1.966, 1.456                 # m


def faces(case, time, patch):
    """Centres of the triangles and the pressure force on each of them (N)."""
    s = pv.read(f"{case}/VTK/{Path(case).name}_{time}/boundary/{patch}.vtp").triangulate()
    a, b, c = (np.asarray(s.points, float)[s.faces.reshape(-1, 4)[:, i]] for i in (1, 2, 3))
    return (a + b + c) / 3, RHO * np.asarray(s.cell_data["p"], float)[:, None] * 0.5 * np.cross(b - a, c - a)


def forces(case, time):
    centre, force = faces(case, time, "body")
    wing = centre[:, 0] < -2.35
    rear = (centre[:, 0] > 1.65) & (centre[:, 1] > 0.55)
    parts = {"front wing": force[wing].sum(0), "body and floor": force[~wing & ~rear].sum(0), "rear wing region": force[rear].sum(0)}
    moment = (force[:, 1] * centre[:, 0]).sum()
    for name, patch in (("front wheels", "wheelFront"), ("rear wheels", "wheelRear")):
        c, f = faces(case, time, patch)
        parts[name] = f.sum(0)
        moment += (f[:, 1] * c[:, 0]).sum()
    return parts, moment


def main(case, times):
    runs = [forces(case, t) for t in times]
    total = [sum(p.values()) for p, _ in runs]
    drag, down = np.mean([f[0] for f in total]), -np.mean([f[1] for f in total])
    centre = np.mean([m / f[1] for (_, m), f in zip(runs, total)])
    q = 0.5 * RHO * SPEED ** 2 * FRONTAL_AREA
    result = {"iterations": times, "downforce_N": down, "drag_N": drag, "Cl": down / q, "Cd": drag / q,
              "front_share_percent": 100 * (REAR_AXLE - centre) / (REAR_AXLE - FRONT_AXLE),
              "parts": {k: {"downforce_N": -np.mean([p[k][1] for p, _ in runs]), "drag_N": np.mean([p[k][0] for p, _ in runs])} for k in runs[0][0]}}
    json.dump(result, open(Path(case).parent / "car_forces.json", "w"), indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
