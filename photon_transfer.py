"""Teaching-level paired-frame photon-transfer analysis for linear NPY arrays."""
import argparse, csv, json
from pathlib import Path
import numpy as np

def pair_statistics(f1,f2,d1,d2,saturation):
    a,b,c,d=[np.asarray(x,float) for x in (f1,f2,d1,d2)]
    if a.ndim!=2 or any(x.shape!=a.shape for x in (b,c,d)):
        raise ValueError("All arrays must be same-shape 2D linear ROI")
    if not np.isfinite(saturation) or saturation<=0:
        raise ValueError("Saturation threshold must be positive")
    good=np.isfinite(a)&np.isfinite(b)&np.isfinite(c)&np.isfinite(d)
    good &= (a<saturation)&(b<saturation)&(c<saturation)&(d<saturation)
    if good.sum()<100:
        raise ValueError("Too few valid pixels")
    a,b,c,d=[x[good] for x in (a,b,c,d)]
    signal=float(np.mean((a+b-c-d)/2))
    flat_var=float(np.var(a-b,ddof=1)/2)
    dark_var=float(np.var(c-d,ddof=1)/2)
    return dict(signal_dn=signal,flat_variance_dn2=flat_var,
                dark_variance_dn2=dark_var,photo_variance_dn2=flat_var-dark_var,
                valid_pixels=int(good.sum()),valid_fraction=float(good.mean()))

def fit_gain(rows,min_signal=0,max_signal=np.inf):
    selected=[r for r in rows if min_signal<r["signal_dn"]<max_signal
              and r["valid_fraction"]>=.95]
    if len(selected)<4:
        raise ValueError("Need >=4 mostly valid, predefined linear-region levels")
    x=np.asarray([r["signal_dn"] for r in selected])
    y=np.asarray([r["photo_variance_dn2"] for r in selected])
    if np.ptp(x)<=0:
        raise ValueError("Require distinct signal levels")
    slope=float(x@y/(x@x))
    if slope<=0 or not np.isfinite(slope):
        raise ValueError("Nonpositive or invalid fitted gain")
    residual=y-slope*x
    se=float(np.sqrt(np.sum(residual**2)/(len(x)-1)/(x@x)))
    dark_dn=float(np.sqrt(np.median([r["dark_variance_dn2"] for r in selected])))
    return dict(gain_dn_per_e=slope,gain_e_per_dn=1/slope,
                slope_formal_se=se,gain_formal_se_e_per_dn=se/slope**2,
                temporal_dark_noise_dn=dark_dn,
                temporal_dark_noise_e=dark_dn/slope,
                fit_rmse_dn2=float(np.sqrt(np.mean(residual**2))),n_levels=len(x),
                warning="Formal fit errors omit systematics; dark noise includes dark current.")

def run(manifest,saturation,out,min_signal=0,max_signal=np.inf):
    manifest=Path(manifest); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    rows=[]
    with manifest.open() as f:
        for row in csv.DictReader(f):
            arrays=[np.load(manifest.parent/row[k],allow_pickle=False)
                    for k in ("flat1","flat2","dark1","dark2")]
            rows.append(pair_statistics(*arrays,saturation))
    result=fit_gain(rows,min_signal,max_signal)
    (out/"metrics.json").write_text(json.dumps(dict(fit=result,levels=rows),indent=2,allow_nan=False))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x=np.array([r["signal_dn"] for r in rows]); y=np.array([r["photo_variance_dn2"] for r in rows])
    fig,ax=plt.subplots(figsize=(7,4),layout="constrained")
    ax.scatter(x,y,label="paired-frame estimates")
    xx=np.linspace(0,max(x),100)
    ax.plot(xx,result["gain_dn_per_e"]*xx,label="linear model")
    ax.set(xlabel="Dark-corrected mean (DN)",ylabel="Photo-induced variance (DN²)")
    ax.legend(); fig.savefig(out/"photon_transfer.png",dpi=160); plt.close(fig)

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("manifest"); p.add_argument("--saturation-dn",type=float,required=True)
    p.add_argument("--out",required=True); p.add_argument("--min-signal",type=float,default=0)
    p.add_argument("--max-signal",type=float,default=np.inf)
    a=p.parse_args(); run(a.manifest,a.saturation_dn,a.out,a.min_signal,a.max_signal)
