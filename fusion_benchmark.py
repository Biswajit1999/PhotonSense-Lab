"""Synthetic controlled optical sensor fusion with PSF-aware inversion.

Periodic boundary conditions and known blur/noise are deliberately idealized.
Train seeds choose regularization; disjoint test seeds measure comparisons.
"""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter

def response(shape,sigma):
    if sigma<=0: raise ValueError("positive Gaussian width required")
    impulse=np.zeros(shape); impulse[0,0]=1
    return np.fft.rfft2(gaussian_filter(impulse,sigma,mode="wrap"))

def fuse(images,psf_sigmas,noise_sigmas,alpha):
    a=np.asarray(images,float); b=np.asarray(psf_sigmas,float); n=np.asarray(noise_sigmas,float)
    if a.ndim!=3 or b.shape!=(len(a),) or n.shape!=b.shape or not np.isfinite(a).all() or np.any(b<=0) or np.any(n<=0) or not np.isfinite([*b,*n,alpha]).all() or alpha<=0:
        raise ValueError("invalid images, noise, blur or regularization")
    H=np.array([response(a.shape[1:],q) for q in b])
    Y=np.fft.rfft2(a,axes=(-2,-1)); w=1/n**2
    numerator=np.sum(H.conj()*Y*w[:,None,None],axis=0)
    denom=np.sum(np.abs(H)**2*w[:,None,None],axis=0)
    # Zeroth-order Tikhonov, preserve DC exactly rather than suppress mean.
    reg=np.full(denom.shape,float(alpha)); reg[0,0]=0
    return np.fft.irfft2(numerator/(denom+reg),s=a.shape[1:])

def scene(seed):
    rng=np.random.default_rng(seed); y,x=np.indices((64,64))
    truth=.12+.10*np.sin(x/6)*np.cos(y/9)
    truth=truth.copy(); truth[10:32,12:27]+=.35
    truth[36:55,35:55]+=.25
    for _ in range(8):
        cx,cy=rng.uniform(7,57,2)
        truth+=rng.uniform(.08,.28)*np.exp(-((x-cx)**2+(y-cy)**2)/(2*1.1**2))
    blur=[.8,2.1]; noise=[.09,.03]
    obs=np.array([gaussian_filter(truth,s,mode="wrap")+rng.normal(0,n,truth.shape) for s,n in zip(blur,noise)])
    return truth,obs,blur,noise

def rmse(a,b): return float(np.sqrt(np.mean((np.asarray(a)-np.asarray(b))**2)))
def run(out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    alphas=[.1,1,3,10,30,100,300]
    dev=list(range(10)); test=list(range(100,130))
    loss={}
    for alpha in alphas:
        loss[str(alpha)]=float(np.mean([rmse(truth,fuse(obs,blur,noise,alpha))
            for truth,obs,blur,noise in map(scene,dev)]))
    alpha=min(alphas,key=lambda a:loss[str(a)])
    results=[]
    for seed in test:
        truth,obs,blur,noise=scene(seed)
        methods={"arithmetic":obs.mean(axis=0),
            "inverse_variance":np.average(obs,axis=0,weights=1/np.array(noise)**2),
            "psf_aware":fuse(obs,blur,noise,alpha)}
        results.append({"seed":seed,**{k:rmse(truth,v) for k,v in methods.items()}})
    names=["arithmetic","inverse_variance","psf_aware"]
    means={k:float(np.mean([r[k] for r in results])) for k in names}
    rng=np.random.default_rng(404); diffs={}
    for k in names[:2]:
        d=np.array([r["psf_aware"]-r[k] for r in results])
        ix=rng.integers(0,len(d),(2000,len(d)))
        diffs[k]={"mean_paired_rmse_difference":float(d.mean()),
                  "bootstrap95":np.percentile(d[ix].mean(axis=1),[2.5,97.5]).tolist()}
    report={"evidence":"SYNTHETIC_FUSION_HOLDOUT","dev_seeds":dev,"test_seeds":test,
        "alpha":alpha,"dev_rmse":loss,"mean_test_rmse":means,"paired_comparisons":diffs,
        "per_scene":results,"warning":"Known PSFs, independent Gaussian noise and periodic boundary conditions; not real cross-sensor validation."}
    (out/"fusion_results.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    truth,obs,blur,noise=scene(test[0]); fused=fuse(obs,blur,noise,alpha)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(2,3,figsize=(12,7),layout="constrained")
    for p,img,title in zip(ax.flat[:5],[truth,obs[0],obs[1],np.average(obs,axis=0,weights=1/np.array(noise)**2),fused],
            ["Synthetic truth","Sensor A","Sensor B","Inverse variance","PSF-aware fusion"]):
        p.imshow(img,cmap="gray",vmin=0,vmax=.65); p.set_title(title); p.axis("off")
    ax.flat[5].boxplot([[r[k] for r in results] for k in names],tick_labels=["Mean","IVW","PSF-aware"])
    ax.flat[5].set(ylabel="RMSE",title="30 held-out synthetic scenes")
    fig.savefig(out/"fusion_benchmark.png",dpi=180); plt.close(fig)
    print("FUSION_RESULT "+json.dumps({k:v for k,v in report.items() if k not in ("per_scene","dev_seeds","test_seeds")},allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--out",default="runs/fusion"); a=p.parse_args(); run(a.out)
