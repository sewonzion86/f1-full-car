"""Second step: one closed surface around the filled grid, scaled to a width of 2 m.

    python scripts/repair_2_surface.py <blur in grid cells> <level 0..1> <zoom>
"""
import numpy as np, scipy.ndimage as ndi, trimesh, time, sys
from skimage import measure
sig=float(sys.argv[1]); iso=float(sys.argv[2]); z=float(sys.argv[3])
d=np.load("solid.npz"); A=d["A"]; lo=d["lo"]; p=float(d["pitch"])
f=ndi.gaussian_filter(A.astype(np.float32),sig)
g=ndi.zoom(f,z,order=1) if z<1 else f; p2=p/z if z<1 else p
v,fc,_,_=measure.marching_cubes(g,iso,spacing=(p2,p2,p2),allow_degenerate=False); v=v+lo
M=trimesh.Trimesh(v,fc,process=True)
cc=M.split(only_watertight=False); keep=[c for c in cc if len(c.faces)>1500]
M=trimesh.util.concatenate(keep)
e=np.sort(M.edges,axis=1); u,inv,c=np.unique(e,axis=0,return_inverse=True,return_counts=True)
bad_f=np.unique(np.where((c[inv]>2).reshape(-1,3).any(1))[0]); nm=len(bad_f)
if nm:
    m=np.ones(len(M.faces),bool); m[bad_f]=False; M.update_faces(m); M.remove_unreferenced_vertices(); trimesh.repair.fix_normals(M); trimesh.repair.fill_holes(M)
print("faces",len(M.faces),"comps kept",len(keep),"nonmanifold removed",nm,"watertight",M.is_watertight)
w=M.bounds[1][0]-M.bounds[0][0]; s=2.0/w; P=M.vertices
M.vertices=np.c_[-P[:,2]*s,P[:,1]*s,P[:,0]*s]; M.vertices[:,1]-=0.003
trimesh.repair.fix_normals(M)
if M.volume<0: M.invert()
print("scale",round(s,4),"bounds",M.bounds.round(3).tolist(),"volume",round(M.volume,4))
M.export("car_closed2.stl")
