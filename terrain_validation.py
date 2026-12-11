"""Spatially blocked terrain interpolation on public classified LiDAR ground points.
Prediction targets are withheld measurements from the same dataset, not surveyed truth.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from copc_pilot import run as acquire

def metric_points(xyz,classes,metadata):
    a=np.asarray(xyz,float); c=np.asarray(classes)
    if a.ndim!=2 or a.shape[1]!=3 or c.shape!=(len(a),): raise ValueError("invalid point arrays")
    axes=metadata["axes"]
    if len(axes)!=3 or [x["unit"] for x in axes]!=["foot","foot","US survey foot"]:
        raise ValueError("unexpected Autzen compound CRS units; review explicitly")
    scales=np.asarray([x["unit_conversion"] for x in axes],float)
    if not np.allclose(scales,[.3048,.3048,1200/3937],rtol=1e-8,atol=1e-12):
        raise ValueError("unexpected axis conversion")
    b=np.asarray(metadata["bounds_native"],float)
    if b.shape!=(4,) or not np.isfinite(b).all() or np.any(b[2:]<=b[:2]): raise ValueError("invalid bounds")
    ground=a[c==2]
    if len(ground)<100 or not np.isfinite(ground).all(): raise ValueError("insufficient ground data")
    origin=np.array([b[0],b[1],0.])
    return (ground-origin)*scales,(b[2:]-b[:2])*scales[:2]

def design(xy,kind):
    x,y=np.asarray(xy,float).T
    if kind in ("plane","robust_plane"): return np.column_stack([np.ones(len(x)),x,y])
    if kind=="quadratic": return np.column_stack([np.ones(len(x)),x,y,x*x,x*y,y*y])
    raise ValueError("unknown model")

def fit(xy,z,kind):
    a=design(xy,kind); z=np.asarray(z,float)
    if np.linalg.matrix_rank(a)<a.shape[1]: raise ValueError("degenerate design")
    coef=np.linalg.lstsq(a,z,rcond=None)[0]
    if kind=="robust_plane":
        for _ in range(30):
            r=z-a@coef; s=1.4826*np.median(np.abs(r-np.median(r)))
            if s<1e-10: break
            weights=np.minimum(1,1.345*s/np.maximum(np.abs(r),1e-12))
            w=np.sqrt(weights)
            new=np.linalg.lstsq(a*w[:,None],z*w,rcond=None)[0]
            if np.linalg.norm(new-coef)<1e-9: coef=new; break
            coef=new
    return coef

def metrics(res):
    r=np.asarray(res,float)
    return {"n":int(len(r)),"bias_m":float(r.mean()),"rmse_m":float(np.sqrt(np.mean(r*r))),
        "mae_m":float(np.mean(np.abs(r))),"p95_abs_m":float(np.percentile(np.abs(r),95))}

def blocked_validate(points,width,buffer_m=1.):
    a=np.asarray(points,float); w=np.asarray(width,float)
    if a.ndim!=2 or a.shape[1]!=3 or len(a)<100 or w.shape!=(2,) or np.any(w<=0) or not np.isfinite(a).all():
        raise ValueError("invalid input")
    if not 0<=buffer_m<min(w)/3: raise ValueError("invalid buffer")
    xy=a[:,:2]; z=a[:,2]
    if np.any(xy< -1e-6) or np.any(xy>w+1e-6): raise ValueError("points outside window")
    scaled=xy/w*2-1
    idx=np.minimum(2,np.maximum(0,np.floor(xy/w*3).astype(int)))
    models=("plane","robust_plane","quadratic")
    residual={k:np.full(len(a),np.nan) for k in models}; folds=[]
    for i in range(3):
        for j in range(3):
            test=(idx[:,0]==i)&(idx[:,1]==j)
            low=w*np.array([i,j])/3; high=w*np.array([i+1,j+1])/3
            gap=np.all((xy>=low-buffer_m)&(xy<=high+buffer_m),axis=1)
            train=~gap
            if test.sum()<10 or train.sum()<60: continue
            fold={"block":[i,j],"n_train":int(train.sum()),"n_test":int(test.sum()),"models":{}}
            for k in models:
                coef=fit(scaled[train],z[train],k)
                r=design(scaled[test],k)@coef-z[test]
                residual[k][test]=r; fold["models"][k]=metrics(r)
            folds.append(fold)
    if len(folds)<5: raise ValueError("too few valid spatial folds")
    valid=np.isfinite(residual["plane"])
    if not all(np.array_equal(np.isfinite(v),valid) for v in residual.values()):
        raise ValueError("unequal model test sets")
    scores={k:metrics(r[valid]) for k,r in residual.items()}
    return {"models":scores,"folds":folds,"coverage":float(valid.mean()),
       "buffer_m":buffer_m,"warning":"Spatial holdout within one acquisition; no independent surveyed reference or sensor accuracy claim."},residual

def run(out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    acq=out/"acquisition"
    acquire(acq,[637200,851150,637300,851250],2)
    meta=json.loads((acq/"metrics.json").read_text())
    data=acq/"points.npz"
    if hashlib.sha256(data.read_bytes()).hexdigest()!=meta["points_sha256"]: raise ValueError("source checksum mismatch")
    with np.load(data,allow_pickle=False) as d: pts,width=metric_points(d["xyz"],d["classification"],meta)
    result,residual=blocked_validate(pts,width)
    result.update(evidence="REAL_LIDAR_SPATIAL_HOLDOUT",source=meta["source"],points_sha256=meta["points_sha256"],
                  native_bounds=meta["bounds_native"],width_m=width.tolist(),vertical_datum="NAVD88")
    (out/"validation.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,3,figsize=(13,4),layout="constrained")
    q=ax[0].scatter(pts[:,0],pts[:,1],c=pts[:,2],s=4,cmap="terrain")
    fig.colorbar(q,ax=ax[0],label="NAVD88 elevation (m)")
    ax[0].set(xlabel="East offset (m)",ylabel="North offset (m)",title="Ground samples",aspect="equal")
    for t in width[0]*np.arange(1,3)/3: ax[0].axvline(t,color="k",lw=.6)
    for t in width[1]*np.arange(1,3)/3: ax[0].axhline(t,color="k",lw=.6)
    for k,r in residual.items():
        v=r[np.isfinite(r)]; ax[1].hist(v,bins=35,histtype="step",density=True,label=k)
    ax[1].set(xlabel="Held-out vertical residual (m)",ylabel="Density",title="Spatial cross-validation"); ax[1].legend(fontsize=8)
    names=list(result["models"]); ax[2].bar(names,[result["models"][k]["rmse_m"] for k in names])
    ax[2].tick_params(axis="x",rotation=25); ax[2].set(ylabel="Held-out RMSE (m)",title="Same test points")
    fig.savefig(out/"terrain_validation.png",dpi=180); plt.close(fig)
    print("TERRAIN_VALIDATION_RESULT "+json.dumps({k:v for k,v in result.items() if k!="folds"},allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--out",default="runs/terrain"); a=p.parse_args(); run(a.out)
