"""Predeclared disjoint Autzen patch replication; same acquisition, not external validation."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from copc_pilot import run as acquire
from terrain_validation import metric_points,blocked_validate

PATCHES={
    "west":[636900,851150,637000,851250],
    "east":[637500,851150,637600,851250],
    "south":[637200,850850,637300,850950],
    "north":[637200,851450,637300,851550],
}
def aggregate(records):
    valid=[r for r in records if r["status"]=="SUCCESS"]
    if not valid: return {"n_success":0,"n_attempted":len(records),"models":{}}
    names=["plane","robust_plane","quadratic"]
    means={k:float(np.mean([r["models"][k]["rmse_m"] for r in valid])) for k in names}
    delta=np.array([r["models"]["quadratic"]["rmse_m"]-r["models"]["plane"]["rmse_m"] for r in valid])
    return {"n_success":len(valid),"n_attempted":len(records),"mean_patch_rmse_m":means,
        "quadratic_better_patches":int(np.sum(delta<0)),"paired_patch_differences_m":delta.tolist(),
        "mean_paired_difference_m":float(delta.mean())}
def run(out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True); records=[]
    for name,bounds in PATCHES.items():
        rec={"patch":name,"bounds_native":bounds}
        try:
            folder=out/name
            acquire(folder,bounds,2)
            metadata=json.loads((folder/"metrics.json").read_text())
            path=folder/"points.npz"
            if hashlib.sha256(path.read_bytes()).hexdigest()!=metadata["points_sha256"]:
                raise ValueError("checksum mismatch")
            with np.load(path,allow_pickle=False) as d:
                pts,width=metric_points(d["xyz"],d["classification"],metadata)
            result,_=blocked_validate(pts,width,buffer_m=1.)
            rec.update(status="SUCCESS",n_ground=len(pts),coverage=result["coverage"],models=result["models"],
                       points_sha256=metadata["points_sha256"])
            (folder/"validation.json").write_text(json.dumps(result,indent=2,allow_nan=False))
        except Exception as exc:
            rec.update(status="FAILED",error=str(exc)[:500])
        records.append(rec)
    report={"evidence":"REAL_LIDAR_DISJOINT_PATCH_REPLICATION","patches":records,
        "aggregate":aggregate(records),"warning":"Same Autzen source acquisition. Fixed spatially separate regions; not independently surveyed or separate-flight validation."}
    (out/"replication.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    print("TERRAIN_REPLICATION_RESULT "+json.dumps(report,allow_nan=False))
    good=[r for r in records if r["status"]=="SUCCESS"]
    if good:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig,ax=plt.subplots(figsize=(9,4.5),layout="constrained")
        x=np.arange(len(good))
        for i,k in enumerate(["plane","robust_plane","quadratic"]):
            ax.bar(x+(i-1)*.25,[r["models"][k]["rmse_m"] for r in good],.24,label=k)
        ax.set(xticks=x,xticklabels=[r["patch"] for r in good],ylabel="Held-out vertical RMSE (m)",title="Disjoint Autzen patches — same source acquisition")
        ax.legend();fig.savefig(out/"patch_comparison.png",dpi=170);plt.close(fig)
    if len(good)<2: raise RuntimeError("Fewer than two successful disjoint patches; preserve failures")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",default="runs/terrain_replication");a=p.parse_args();run(a.out)
