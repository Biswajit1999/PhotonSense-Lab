"""Bounded public Autzen LiDAR range query and descriptive terrain statistics.
Coordinates remain in source native units. No surveyed ground truth.
"""
import argparse,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
from pointcloud import fit_plane
AUTZEN="https://s3.amazonaws.com/hobu-lidar/autzen-classified.copc.laz"
def summarize(xyz,classes,bounds):
    a=np.asarray(xyz,dtype=float); c=np.asarray(classes)
    b=np.asarray(bounds,float)
    if a.ndim!=2 or a.shape[1]!=3 or len(a)==0 or c.shape!=(len(a),):
        raise ValueError("need nonempty XYZ and classification")
    if b.shape!=(4,) or not np.isfinite(b).all() or b[2]<=b[0] or b[3]<=b[1] or not np.isfinite(a).all():
        raise ValueError("invalid bounds or points")
    if np.any(a[:,0]<b[0]) or np.any(a[:,0]>b[2]) or np.any(a[:,1]<b[1]) or np.any(a[:,1]>b[3]):
        raise ValueError("points outside requested bounds")
    area=(b[2]-b[0])*(b[3]-b[1]); codes,counts=np.unique(c,return_counts=True)
    ground=a[c==2]
    result={"n_points":int(len(a)),"area_native_xy_squared":float(area),
        "sampled_points_per_native_xy_squared":float(len(a)/area),
        "classes":{str(int(k)):int(v) for k,v in zip(codes,counts)},
        "z_percentiles_native":np.percentile(a[:,2],[0,5,25,50,75,95,100]).tolist(),
        "ground_points":int(len(ground))}
    if len(ground)>=10:
        # Regression in original native axes, not an orthogonal metric plane
        # unless the horizontal and vertical units have been verified identical.
        center=ground.mean(axis=0); q=ground-center
        design=q[:,:2]
        if np.linalg.matrix_rank(design)==2:
            coef=np.linalg.lstsq(design,q[:,2],rcond=None)[0]
            res=q[:,2]-design@coef
            result["ground_plane_vertical_residual_rms_native"]=float(np.sqrt(np.mean(res**2)))
            result["ground_plane_median_abs_residual_native"]=float(np.median(np.abs(res)))
    return result
def run(out,bounds,resolution):
    import laspy
    from laspy import Bounds,CopcReader
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    b=np.asarray(bounds,float)
    if b.shape!=(4,) or not np.isfinite(b).all() or b[2]<=b[0] or b[3]<=b[1] or max(b[2]-b[0],b[3]-b[1])>100:
        raise ValueError("request a finite box at most 100 native coordinate units per side")
    if not np.isfinite(resolution) or resolution<1: raise ValueError("resolution must be >=1 native coordinate unit")
    with CopcReader.open(AUTZEN,http_num_threads=2) as reader:
        h=reader.header; crs=h.parse_crs()
        if crs is None or not crs.is_projected: raise ValueError("missing projected CRS")
        if np.any(b[:2]<h.mins[:2]) or np.any(b[2:]>h.maxs[:2]): raise ValueError("bounds exceed dataset extent")
        points=reader.query(bounds=Bounds(mins=b[:2],maxs=b[2:]),resolution=resolution)
        xyz=np.column_stack([points.x,points.y,points.z]); classes=np.asarray(points.classification)
        wkt=crs.to_wkt(); axes=[{"name":ax.name,"unit":ax.unit_name,"unit_conversion":ax.unit_conversion_factor} for ax in crs.axis_info]
    # Some node queries include points beyond bounds; exact filter is explicit.
    keep=(xyz[:,0]>=b[0])&(xyz[:,0]<=b[2])&(xyz[:,1]>=b[1])&(xyz[:,1]<=b[3])
    xyz=xyz[keep]; classes=classes[keep]
    if len(xyz)>250000: raise ValueError("unexpectedly large returned sample")
    m=summarize(xyz,classes,b)
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out/"points.npz",xyz=xyz,classification=classes)
    m.update(source=AUTZEN,evidence="PUBLIC_LIDAR_DESCRIPTIVE",retrieved_utc=datetime.now(timezone.utc).isoformat(),
        bounds_native=b.tolist(),requested_resolution_native=resolution,crs_wkt=wkt,axes=axes,
        points_sha256=hashlib.sha256((out/"points.npz").read_bytes()).hexdigest(),
        warning="COPC sample density is not full-density acquisition; residuals are not absolute elevation accuracy. Vertical units not inferred.")
    (out/"metrics.json").write_text(json.dumps(m,indent=2,allow_nan=False))
    fig,ax=plt.subplots(figsize=(7,5),layout="constrained")
    q=ax.scatter(xyz[:,0]-b[0],xyz[:,1]-b[1],c=xyz[:,2],s=4,cmap="terrain")
    ax.set_aspect("equal"); ax.set(xlabel="X offset (native units)",ylabel="Y offset (native units)",title="Public Autzen LiDAR — bounded COPC sample")
    fig.colorbar(q,ax=ax,label="Z (native units)"); fig.savefig(out/"autzen_elevation.png",dpi=160); plt.close(fig)
    print(json.dumps(m,allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--out",required=True)
    p.add_argument("--bounds",nargs=4,type=float,default=[637200,851150,637300,851250])
    p.add_argument("--resolution",type=float,default=2)
    a=p.parse_args(); run(a.out,a.bounds,a.resolution)
