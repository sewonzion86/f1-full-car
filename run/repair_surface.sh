#!/bin/bash
# Turn a car model made for display (.glb) into one closed surface:   ./run/repair_surface.sh car.glb <blur> <level> <zoom>
set -e
ROOT="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
MODEL=$(readlink -f "${1:?path to the .glb file}")
mkdir -p "$ROOT/work"; cd "$ROOT/work"
python3 ../scripts/repair_1_voxels.py "$MODEL"
python3 ../scripts/repair_2_surface.py "${2:?blur in grid cells}" "${3:?level between 0 and 1}" "${4:?zoom factor}"
