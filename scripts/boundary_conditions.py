"""Write the 0/ fields into the case folder and make top and sides symmetry planes. Run it inside the case.

The ground moves with the air at 50 m/s and the wheels turn at speed / radius.
"""
import re
U=50.0; k=1.5*(0.01*U)**2; om=k/(10*1.5e-5)
wf=U/0.409; wr=U/0.416
def f(name,cls,dim,internal,bf):
    return f"FoamFile{{version 2.0;format ascii;class {cls};object {name};}}\ndimensions {dim};\ninternalField uniform {internal};\nboundaryField\n{{\n{bf}}}\n"
sym="    top{type symmetry;}\n    sides{type symmetry;}\n"
walls=["body","wheelFront","wheelRear"]
Ub="    inlet{type fixedValue;value uniform (50 0 0);}\n    outlet{type zeroGradient;}\n    ground{type fixedValue;value uniform (50 0 0);}\n    body{type noSlip;}\n"
Ub+=f"    wheelFront{{type rotatingWallVelocity;origin (-1.966 0.409 0);axis (0 0 1);omega {wf:.4f};}}\n"
Ub+=f"    wheelRear{{type rotatingWallVelocity;origin (1.456 0.416 0);axis (0 0 1);omega {wr:.4f};}}\n"
open("0/U","w").write(f("U","volVectorField","[0 1 -1 0 0 0 0]","(50 0 0)",Ub+sym))
pb="    inlet{type zeroGradient;}\n    outlet{type fixedValue;value uniform 0;}\n    ground{type zeroGradient;}\n"+"".join(f"    {w}{{type zeroGradient;}}\n" for w in walls)
open("0/p","w").write(f("p","volScalarField","[0 2 -2 0 0 0 0]","0",pb+sym))
kb=f"    inlet{{type fixedValue;value uniform {k};}}\n    outlet{{type zeroGradient;}}\n    ground{{type kqRWallFunction;value uniform {k};}}\n"+"".join(f"    {w}{{type kqRWallFunction;value uniform {k};}}\n" for w in walls)
open("0/k","w").write(f("k","volScalarField","[0 2 -2 0 0 0 0]",k,kb+sym))
ob=f"    inlet{{type fixedValue;value uniform {om};}}\n    outlet{{type zeroGradient;}}\n    ground{{type omegaWallFunction;value uniform {om};}}\n"+"".join(f"    {w}{{type omegaWallFunction;value uniform {om};}}\n" for w in walls)
open("0/omega","w").write(f("omega","volScalarField","[0 0 -1 0 0 0 0]",om,ob+sym))
nb="    inlet{type calculated;value uniform 0;}\n    outlet{type calculated;value uniform 0;}\n    ground{type nutkWallFunction;value uniform 0;}\n"+"".join(f"    {w}{{type nutkWallFunction;value uniform 0;}}\n" for w in walls)
open("0/nut","w").write(f("nut","volScalarField","[0 2 -1 0 0 0 0]","0",nb+sym))
bp="constant/polyMesh/boundary"; s=open(bp).read()
for n,t in {"top":"symmetry","sides":"symmetry"}.items():
    s=re.sub(r"(\b%s\s*\{[^}]*?type\s+)\w+;"%n,r"\1%s;"%t,s,count=1,flags=re.S)
open(bp,"w").write(s)
