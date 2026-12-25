"""Flow pictures of a finished run:  python scripts/figures.py work/case 500

Writes centreline.png, floor_level.png, wake.png and surface_pressure.png into the folder above the case.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyvista as pv

SPEED = 50.0
CASE, TIME = Path(sys.argv[1]), sys.argv[2]
VTK = CASE / "VTK" / f"{CASE.name}_{TIME}"
mesh = pv.read(VTK / "internal.vtu")


def plane(axis, value, first, second, n):
    """Sample U and p on a plane. first and second are the ranges of the two other axes, n the points along the first."""
    others = [i for i in range(3) if i != "xyz".index(axis)]
    m = int(n * (second[1] - second[0]) / (first[1] - first[0])) + 1
    dims, spacing, origin = [1, 1, 1], [1.0, 1.0, 1.0], [0.0, 0.0, 0.0]
    origin["xyz".index(axis)] = value
    for i, (a, b), k in zip(others, (first, second), (n, m)):
        dims[i], spacing[i], origin[i] = k, (b - a) / (k - 1), a
    s = pv.ImageData(dimensions=dims, spacing=spacing, origin=origin).sample(mesh)
    ok = np.asarray(s["vtkValidPointMask"]).astype(bool).reshape(m, n)
    return (np.linspace(*first, n), np.linspace(*second, m), np.asarray(s["U"]).reshape(m, n, 3), np.asarray(s["p"]).reshape(m, n), ok)


def draw(ax, x, y, field, ok, cmap, limits, title):
    ax.set_facecolor("#2b2f38")
    im = ax.pcolormesh(x, y, np.ma.masked_where(~ok, field), cmap=cmap, vmin=limits[0], vmax=limits[1], shading="auto")
    ax.set_aspect("equal")
    ax.set_title(title, loc="left", fontsize=10)
    plt.colorbar(im, ax=ax, shrink=0.8, pad=0.01)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(CASE.parent / name, dpi=120, facecolor="white")
    plt.close(fig)


x, y, U, p, ok = plane("z", 0.0, (-3.6, 6.0), (0.0, 1.6), 900)
fig, ax = plt.subplots(3, 1, figsize=(11, 9.5))
draw(ax[0], x, y, np.linalg.norm(U, axis=2), ok, "turbo", (0, 95), "Speed (m/s) on the centre line")
draw(ax[1], x, y, 2 * p / SPEED ** 2, ok, "RdBu_r", (-3, 1), "Pressure coefficient")
draw(ax[2], x, y, U[..., 0], ok, "coolwarm", (-20, 95), "Speed along the car (m/s), blue where the air is slow or flows back")
save(fig, "centreline.png")

x, z, U, p, ok = plane("y", 0.07, (-3.6, 6.0), (-1.6, 1.6), 800)
fig, ax = plt.subplots(2, 1, figsize=(11, 7.5))
draw(ax[0], x, z, np.linalg.norm(U, axis=2), ok, "turbo", (0, 95), "Speed (m/s), 70 mm above the road, seen from above")
draw(ax[1], x, z, 2 * p / SPEED ** 2, ok, "RdBu_r", (-3, 1), "Pressure coefficient, 70 mm above the road")
save(fig, "floor_level.png")

fig, ax = plt.subplots(2, 3, figsize=(14, 6.4))
for j, xv in enumerate((0.8, 2.6, 5.0)):
    y, z, U, p, ok = plane("x", xv, (0.0, 1.4), (-1.2, 1.2), 281)
    spin = np.gradient(U[..., 2], y, axis=1) - np.gradient(U[..., 1], z, axis=0)
    draw(ax[0, j], z, y, np.linalg.norm(U, axis=2).T, ok.T, "turbo", (0, 95), f"Speed (m/s), x = {xv} m")
    draw(ax[1, j], z, y, spin.T, ok.T, "PuOr", (-300, 300), f"Rotation (1/s), x = {xv} m")
save(fig, "wake.png")

centre, normal, cp = [], [], []
for name in ("body", "wheelFront", "wheelRear"):
    s = pv.read(VTK / "boundary" / f"{name}.vtp").triangulate()
    a, b, c = (np.asarray(s.points)[s.faces.reshape(-1, 4)[:, i]] for i in (1, 2, 3))
    n = np.cross(b - a, c - a)
    centre.append((a + b + c) / 3)
    normal.append(-n / (np.linalg.norm(n, axis=1)[:, None] + 1e-30))
    cp.append(2 * np.asarray(s.cell_data["p"], float) / SPEED ** 2)
centre, normal, cp = np.vstack(centre), np.vstack(normal), np.concatenate(cp)
fig, ax = plt.subplots(3, 1, figsize=(11, 10.5))
for a, title, i, j, k, sign in ((ax[0], "Pressure coefficient, seen from the side", 0, 1, 2, 1), (ax[1], "from above", 0, 2, 1, 1), (ax[2], "from below", 0, 2, 1, -1)):
    seen = np.where(sign * normal[:, k] > 0.2)[0]
    seen = seen[np.argsort(sign * centre[seen, k])]
    im = a.scatter(centre[seen, i], centre[seen, j], c=cp[seen], s=2.2, cmap="RdBu_r", vmin=-2, vmax=1, marker="s", linewidths=0)
    a.set_aspect("equal")
    a.set_title(title, loc="left", fontsize=10)
    plt.colorbar(im, ax=a, shrink=0.8, pad=0.01)
save(fig, "surface_pressure.png")
