#!/bin/bash
# The whole car from the closed surface to the forces. Everything is written under work/.
#   NP=4 ./run/run_case.sh            as in the report: 150 iterations upwind, then second order up to iteration 500
#   NP=4 ./run/run_case.sh --short    stop after 20 iterations, to test the installation
set -e
source "${FOAM_BASHRC:-/usr/share/openfoam/etc/bashrc}" > /dev/null 2>&1 || true
ROOT="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
cd "$ROOT"
NP=${NP:-2}
rm -rf work/case; mkdir -p work/case/0 work/case/constant/triSurface
cp -r case/. work/case/
gunzip -c geometry/car_surface.stl.gz > work/car_surface.stl
python3 scripts/split_surface.py work/car_surface.stl work/case/constant/triSurface/car.stl
cd work/case
blockMesh > log.blockMesh 2>&1
snappyHexMesh -overwrite > log.snappyHexMesh 2>&1
python3 ../../scripts/boundary_conditions.py
checkMesh > log.checkMesh 2>&1
printf 'FoamFile{version 2.0;format ascii;class dictionary;object decomposeParDict;}\nnumberOfSubdomains %s;method simple;simpleCoeffs{n (%s 1 1);delta 0.001;}\n' "$NP" "$NP" > system/decomposeParDict
decomposePar -force > log.decomposePar 2>&1
scheme() { sed -i "s/div(phi,U) bounded Gauss [^;]*;/div(phi,U) bounded Gauss $1;/" system/fvSchemes; }
until_iteration() { sed -i "s/endTime [0-9]*;/endTime $1;/; s/writeInterval [0-9]*;purgeWrite [0-9]*;/writeInterval $2;purgeWrite $3;/" system/controlDict; }
solve() { mpirun --allow-run-as-root -np "$NP" simpleFoam -parallel > "$1" 2>&1; }
if [ "$1" = "--short" ]; then
  scheme upwind; until_iteration 20 20 0; solve log.upwind; SAVED="20"
else
  scheme upwind; until_iteration 150 50 0; solve log.upwind
  scheme "limitedLinearV 1"; until_iteration 500 20 5; solve log.second_order; SAVED="460 480 500"
fi
reconstructPar -time "${SAVED// /,}" > log.reconstructPar 2>&1
foamToVTK -time "${SAVED// /,}" > log.foamToVTK 2>&1
cd ../..
python3 scripts/forces.py work/case $SAVED
