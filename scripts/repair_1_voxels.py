"""First step of the surface repair: fill a 5 mm grid with the car.   python scripts/repair_1_voxels.py <model.glb>"""
import sys, trimesh, numpy as np, time, scipy.ndimage as ndi
t0=time.time()
sc=trimesh.load(sys.argv[1],force="scene")
tris=[]
for nd in sc.graph.nodes_geometry:
    T,gn=sc.graph[nd]; g=sc.geometry[gn]; v=trimesh.transform_points(g.vertices,T); tris.append(v[g.faces])
tris=np.vstack(tris).astype(np.float32); print("tris",len(tris),flush=True)
pitch=0.005
lo=tris.reshape(-1,3).min(0)-4*pitch; hi=tris.reshape(-1,3).max(0)+4*pitch
n=np.ceil((hi-lo)/pitch).astype(int)+1; print("grid",n,flush=True)
A=np.zeros(n,bool)
area=0.5*np.linalg.norm(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]),axis=1); print("area",area.sum(),flush=True)
rng=np.random.default_rng(0)
for s in range(0,len(tris),40000):
    T=tris[s:s+40000]; a=area[s:s+40000]
    k=np.maximum(1,np.ceil(a/(pitch*pitch)*4)).astype(int)
    idx=np.repeat(np.arange(len(T)),k)
    r1=np.sqrt(rng.random(len(idx),dtype=np.float32)); r2=rng.random(len(idx),dtype=np.float32)
    P=(1-r1)[:,None]*T[idx,0]+(r1*(1-r2))[:,None]*T[idx,1]+(r1*r2)[:,None]*T[idx,2]
    ijk=np.floor((P-lo)/pitch).astype(int); A[ijk[:,0],ijk[:,1],ijk[:,2]]=True
    del P,idx,ijk
print("sampled",A.sum(),time.time()-t0,flush=True)
st=ndi.generate_binary_structure(3,3)
A=ndi.binary_closing(A,structure=st,iterations=1); print("closed",A.sum(),flush=True)
A=ndi.binary_fill_holes(A); print("filled",A.sum(),time.time()-t0,flush=True)
np.savez_compressed("solid.npz",A=A,lo=lo,pitch=pitch)
