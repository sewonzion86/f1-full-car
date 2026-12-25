"""Split the closed car surface into body, front wheels and rear wheels, so that the wheels can turn.

    python scripts/split_surface.py <closed surface.stl> <car.stl>

A wheel is everything within 10 mm of the rolling radius around the axle and more than 0.70 m from the centre line.
"""
import sys

import numpy as np
import trimesh

FRONT, REAR = (-1.966, 0.409), (1.456, 0.416)         # axle position and rolling radius in m


def split(mesh):
    """Boolean masks of the faces: body, front wheels, rear wheels."""
    c = mesh.triangles_center

    def wheel(axle, radius):
        return (np.abs(c[:, 2]) > 0.70) & ((c[:, 0] - axle) ** 2 + (c[:, 1] - radius) ** 2 < (radius + 0.01) ** 2)
    front, rear = wheel(*FRONT), wheel(*REAR)
    return {"body": ~(front | rear), "wheelFront": front, "wheelRear": rear}


def write_stl(mesh, parts, path):
    with open(path, "w") as out:
        for name, mask in parts.items():
            t = mesh.triangles[mask]
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            n /= np.linalg.norm(n, axis=1)[:, None] + 1e-30
            out.write(f"solid {name}\n")
            for (a, b, c), m in zip(t, n):
                out.write("facet normal %.5g %.5g %.5g\nouter loop\n" % tuple(m)
                          + "".join("vertex %.6g %.6g %.6g\n" % tuple(p) for p in (a, b, c)) + "endloop\nendfacet\n")
            out.write(f"endsolid {name}\n")


if __name__ == "__main__":
    car = trimesh.load(sys.argv[1], process=True)
    parts = split(car)
    write_stl(car, parts, sys.argv[2])
    print("faces:", {k: int(v.sum()) for k, v in parts.items()})
