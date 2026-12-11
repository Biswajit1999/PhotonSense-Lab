import argparse,json
from pathlib import Path
import numpy as np
import laspy

def fit_plane(xyz):
    a=np.asarray(xyz,dtype=float)
    if a.ndim!=2 or a.shape[1]!=3 or len(a)<3 or not np.isfinite(a).all(): raise ValueError('Need finite XYZ points')
    center=a.mean(axis=0); _,s,v=np.linalg.svd(a-center,full_matrices=False)
    if s[1]<=1e-10*s[0]: raise ValueError('Degenerate point geometry')
    normal=v[-1]
    if normal[2]<0: normal=-normal
    residual=(a-center)@normal
    return center,normal,residual

def process(path,out,max_points=100000):
    with laspy.open(path) as reader:
        if reader.header.point_count>max_points: raise ValueError('Crop to a small planar patch first')
        crs=reader.header.parse_crs()
        if crs is None or not crs.is_projected: raise ValueError('Require projected metric CRS; verify vertical units separately')
        if any(abs(a.unit_conversion_factor-1)>1e-8 for a in crs.axis_info[:2]): raise ValueError('Horizontal units must be metres')
        las=reader.read()
    xyz=np.column_stack([las.x,las.y,las.z])
    center,normal,res=fit_plane(xyz)
    out=Path(out); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(dict(source=str(path),crs=str(crs),n=len(xyz),centroid=center.tolist(),
        normal=normal.tolist(),rms_orthogonal=float(np.sqrt(np.mean(res**2))),
        median_absolute_residual=float(np.median(np.abs(res))),warning='Assumes vertical coordinates also metres. Plane residual is not absolute accuracy.'),indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('path'); p.add_argument('--out',required=True)
    a=p.parse_args(); process(a.path,a.out)
