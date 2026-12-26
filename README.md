# Airflow around a complete Formula 1 car

[![tests](https://github.com/sewonzion86/f1-full-car/actions/workflows/tests.yml/badge.svg)](https://github.com/sewonzion86/f1-full-car/actions/workflows/tests.yml)
[![OpenFOAM v1912](https://github.com/sewonzion86/f1-full-car/actions/workflows/openfoam.yml/badge.svg)](https://github.com/sewonzion86/f1-full-car/actions/workflows/openfoam.yml)

From a 3D model made for display to forces and flow pictures: this project repairs the surface of a fan-made 2023-style car, meshes it with two million cells and calculates the air around it at 180 km/h, with a moving road and turning wheels.

![Pressure on the car, from the side, from above and from below](images/surface_pressure.jpg)

*Pressure on the car. Red: the air pushes. Blue: it pulls.*

## Results at 50 m/s

| Part of the car | Downforce (N) | Drag (N) |
|---|---:|---:|
| Front wing | 580 | 149 |
| Front wheels | −178 | 324 |
| Body and floor | 863 | 920 |
| Rear wing region | 501 | 279 |
| Rear wheels | −192 | 394 |
| **Whole car** | **1,573** | **2,065** |

- The front wing is the most efficient part: almost 4 N of downforce for each newton of drag.
- The wheels lift the car and cause about 35% of the drag.
- A real car makes three to four times more downforce than drag. This one makes less than its drag, mainly because the repair smoothed the edges, tunnels and diffuser of the floor.

The whole calculation also runs on GitHub in about 35 minutes, from the surface to the forces. It gives 1,564 N of downforce and 2,064 N of drag. That is 0.6% and 0.05% away from the table. The difference comes from the rear wing region.

![Air speed on the centre line](images/centreline.jpg)

![Air speed close to the road](images/floor_level.jpg)

| The wake behind the car | How the force builds up from nose to tail |
|---|---|
| ![Speed and rotation in the wake](images/wake.jpg) | ![Force along the car](images/force_along_the_car.jpg) |

## From a display model to a mesh

The model came as seven open surfaces with 675,000 triangles. A mesher cannot tell the inside from the outside of such a model, and my first attempt put cells inside the car and blew up. So I filled a grid of 5 mm cells with the car and drew one closed surface around it.

![The repaired surface](images/car.jpg)

| | |
|---|---|
| Mesh | 1.99 million cells with `snappyHexMesh`, 12.5 mm on the car |
| Air and road | 50 m/s |
| Wheels | 122 rad/s in front and 120 rad/s behind, so that they roll without slipping |
| Solver | OpenFOAM v1912, `simpleFoam`, k-ω SST, 500 iterations |

## Run it

You need OpenFOAM v1912 (`sudo apt install openfoam` on Ubuntu), Python and about 8 GB of memory.

```bash
pip install -r requirements.txt
NP=4 ./run/run_case.sh --short
NP=4 ./run/run_case.sh
python scripts/figures.py work/case 500
python -m pytest -q
```

`--short` makes the mesh and stops after 20 iterations, to test the installation. The second line is the calculation of the report. The last one checks the surface, the wheels and the forces without OpenFOAM.

| Path | Content |
|---|---|
| `geometry/` | The repaired surface, and where it comes from |
| `case/` | OpenFOAM settings: mesh, schemes, solver |
| `scripts/` | Surface repair, split into body and wheels, boundary conditions, forces, pictures |
| `results/forces.csv` | Forces of the report |
| `reports/full-car-cfd-report.pdf` | The full report |

## Limits

- This is not the real car. The model is fan-made, the repair thickened its thin parts, and no team data is used.
- The forces come from pressure only. They settled to within 0.1% (drag) and 0.5% (downforce), but the pressure residual stayed high.
- One mesh, no layers along the walls, no wind-tunnel data. The value of the project is the method, not the absolute numbers.

## Credit

The car is based on [Oracle Red Bull F1 Car RB19 2023](https://sketchfab.com/3d-models/oracle-red-bull-f1-car-rb19-2023-e4afe46f3aab4b23a418da06fc163821) by Redgrund, licence CC BY 4.0. What I changed is listed in [geometry/](geometry/README.md).

---

Sewon Zion S, B.E. Aeronautical Engineering. More projects: [github.com/sewonzion86](https://github.com/sewonzion86)
