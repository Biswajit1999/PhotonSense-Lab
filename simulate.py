import argparse,json
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
C=299792458.0

def tof_range(delay_s,n=1.0):
    if n<=0: raise ValueError('n must be positive')
    return C*np.asarray(delay_s)/(2*n)

def gsd(height_m,pitch_m,focal_m):
    if focal_m<=0 or pitch_m<=0 or height_m<0: raise ValueError('Invalid geometry')
    return height_m*pitch_m/focal_m

def gaussian_mtf(frequency,sigma):
    return np.exp(-2*np.pi**2*sigma**2*np.asarray(frequency)**2)

def snr(electrons,dark,read):
    e=np.asarray(electrons,dtype=float)
    if np.any(e<0) or dark<0 or read<0: raise ValueError('Negative noise input')
    d=np.sqrt(e+dark+read**2)
    return np.divide(e,d,out=np.zeros_like(e),where=d>0)

def run(out,seed=42):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(seed)
    truth=np.zeros((128,128)); truth[25:100,35:90]=1; truth[60:65,100:105]=.6
    blurred=gaussian_filter(truth,1.5)
    noisy=rng.poisson(100*blurred)/100+rng.normal(0,.02,truth.shape)
    distances=np.linspace(1,30,1000); jitter=100e-12
    delay=2*distances/C+rng.normal(0,jitter,len(distances))
    err=tof_range(delay)-distances
    f=np.linspace(0,.5,200); e=np.logspace(0,5,200)
    fig,ax=plt.subplots(2,3,figsize=(12,7),layout='constrained')
    for a,im,title in zip(ax[0],[truth,blurred,noisy],['Synthetic truth','Gaussian PSF','Poisson + read noise']):
        a.imshow(im,cmap='gray',vmin=0,vmax=1); a.set_title(title); a.axis('off')
    for sigma in [.8,1.5,3]: ax[1,0].plot(f,gaussian_mtf(f,sigma),label=str(sigma)+' px')
    ax[1,0].set(xlabel='cycles/pixel',ylabel='MTF'); ax[1,0].legend()
    ax[1,1].loglog(e,snr(e,5,3)); ax[1,1].set(xlabel='Signal (electrons)',ylabel='SNR')
    ax[1,2].hist(err*100,bins=30); ax[1,2].set(xlabel='Simulated range error (cm)',ylabel='Count')
    fig.savefig(out/'optics_and_ranging.png',dpi=180); plt.close(fig)
    (out/'metrics.json').write_text(json.dumps(dict(kind='SYNTHETIC',seed=seed,
        range_bias_m=float(err.mean()),range_std_m=float(err.std(ddof=1)),
        expected_std_m=C*jitter/2,image_rmse=float(np.sqrt(np.mean((noisy-truth)**2)))),indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--out',default='runs/sim'); p.add_argument('--seed',type=int,default=42)
    a=p.parse_args(); run(a.out,a.seed)
