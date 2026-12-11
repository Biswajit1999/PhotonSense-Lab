import argparse,json,hashlib
from pathlib import Path
import numpy as np
import rasterio

def ndvi(red,nir):
    r,n=np.broadcast_arrays(np.asarray(red,dtype=float),np.asarray(nir,dtype=float))
    den=n+r
    good=np.isfinite(r)&np.isfinite(n)&(r>=0)&(n>=0)&(den>1e-8)
    return np.divide(n-r,den,out=np.full(r.shape,np.nan),where=good)

def same_grid(a,b):
    return a.crs is not None and a.crs==b.crs and a.shape==b.shape and a.transform.almost_equals(b.transform)

def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1048576),b''): h.update(chunk)
    return h.hexdigest()

def process(red,nir,mask,out,sr,sn,orr,on):
    if sr<=0 or sn<=0: raise ValueError('Reflectance scale must be positive')
    with rasterio.open(red) as r,rasterio.open(nir) as n,rasterio.open(mask) as m:
        if not same_grid(r,n) or not same_grid(r,m): raise ValueError('Inputs must share CRS, transform and shape')
        a=r.read(1,masked=True).astype(float).filled(np.nan)*sr+orr
        b=n.read(1,masked=True).astype(float).filled(np.nan)*sn+on
        clear=m.read(1,masked=True).filled(0)!=0
        z=ndvi(a,b); z[~clear]=np.nan
        profile=r.profile.copy(); profile.update(driver='GTiff',dtype='float32',count=1,nodata=-9999,compress='deflate')
        out=Path(out); out.parent.mkdir(parents=True,exist_ok=True)
        with rasterio.open(out,'w',**profile) as dst: dst.write(np.where(np.isfinite(z),z,-9999).astype('float32'),1)
    valid=z[np.isfinite(z)]
    out.with_suffix('.json').write_text(json.dumps(dict(inputs={str(p):digest(p) for p in [red,nir,mask]},
        scale_red=sr,scale_nir=sn,offset_red=orr,offset_nir=on,valid_pixels=int(valid.size),
        mean=float(valid.mean()) if valid.size else None,median=float(np.median(valid)) if valid.size else None),indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('red'); p.add_argument('nir'); p.add_argument('--mask',required=True); p.add_argument('--out',required=True)
    for name in ['scale-red','scale-nir','offset-red','offset-nir']: p.add_argument('--'+name,type=float,required=True)
    a=p.parse_args(); process(a.red,a.nir,a.mask,a.out,a.scale_red,a.scale_nir,a.offset_red,a.offset_nir)
