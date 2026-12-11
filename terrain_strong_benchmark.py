"""Exploratory stronger-baseline comparison; same Autzen acquisition."""
import argparse, sqlite3, json, hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import LinearNDInterpolator
MODELS=('plane','robust_plane','quadratic','idw16','idw64','local_plane32','local_plane128','tin_fallback')
def design(x,m):
    u,v=x.T;a=np.column_stack([np.ones(len(x)),u,v]);return np.column_stack([a,u*u,u*v,v*v]) if m=='quadratic' else a

def local(x,z,t,k,linear=False):
    d,i=cKDTree(x).query(t,k=min(k,len(x))); w=1/np.maximum(d,.01)**2
    if not linear:return np.sum(w*z[i],axis=1)/w.sum(axis=1)
    scale=np.maximum(d[:,-1],.01); offsets=(x[i]-t[:,None,:])/scale[:,None,None]
    a=np.concatenate([np.ones((*i.shape,1)),offsets],axis=2); w=w/w.sum(axis=1,keepdims=True)
    normal=np.einsum('nki,nk,nkj->nij',a,w,a); normal[:,1,1]+=1e-6;normal[:,2,2]+=1e-6
    rhs=np.einsum('nki,nk,nk->ni',a,w,z[i]);return np.linalg.solve(normal,rhs[...,None])[:,0,0]

def predict(x,z,t,m,width):
    if m.startswith('idw'):return local(x,z,t,int(m[3:]))
    if m.startswith('local_plane'):return local(x,z,t,int(m[11:]),True)
    if m=='tin_fallback':
        v=LinearNDInterpolator(x,z)(t);bad=~np.isfinite(v)
        if bad.any():v[bad]=local(x,z,t[bad],32,True)
        return v
    a=design(2*x/width-1,m);b=design(2*t/width-1,m);coef=np.linalg.lstsq(a,z,rcond=None)[0]
    if m=='robust_plane':
        for _ in range(30):
            r=z-a@coef;s=1.4826*np.median(np.abs(r-np.median(r)))
            if s<1e-10:break
            w=np.sqrt(np.minimum(1,1.345*s/np.maximum(np.abs(r),1e-12)));new=np.linalg.lstsq(a*w[:,None],z*w,rcond=None)[0]
            if np.linalg.norm(new-coef)<1e-9:coef=new;break
            coef=new
    return b@coef

def blocks(x,width,allowed):
    idx=np.clip(np.floor(3*x/width).astype(int),0,2)
    for i in range(3):
        for j in range(3):
            low=width*np.array([i,j])/3;high=width*np.array([i+1,j+1])/3
            test=allowed&(idx[:,0]==i)&(idx[:,1]==j);train=allowed&~np.all((x>=low-1)&(x<=high+1),axis=1)
            if test.sum()>=10 and train.sum()>=60:yield (i,j),train,test

def evaluate(pts,width):
    x,z=pts[:,:2],pts[:,2];names=(*MODELS,'nested_original','nested_extended');r={m:np.full(len(z),np.nan) for m in names};folds=[]
    for b,tr,te in blocks(x,width,np.ones(len(x),bool)):
        loss={m:[] for m in MODELS}
        for _,itr,ite in blocks(x,width,tr):
            assert not np.any((itr|ite)&te)
            for m in MODELS:loss[m].append(float(np.sqrt(np.mean((predict(x[itr],z[itr],x[ite],m,width)-z[ite])**2))))
        if min(map(len,loss.values()))<3:continue
        orig=min(MODELS[:4],key=lambda m:np.mean(loss[m]));ext=min(MODELS,key=lambda m:np.mean(loss[m]));pred={m:predict(x[tr],z[tr],x[te],m,width) for m in MODELS}
        pred.update(nested_original=pred[orig],nested_extended=pred[ext]);folds.append({'block':b,'n':int(te.sum()),'original':orig,'extended':ext})
        for m in names:r[m][te]=pred[m]-z[te]
    valid=np.isfinite(r['nested_extended']);assert valid.any() and all(np.array_equal(valid,np.isfinite(v)) for v in r.values());return {'n_test':int(valid.sum()),'coverage':float(valid.mean()),'rmse':{m:float(np.sqrt(np.mean(v[valid]**2))) for m,v in r.items()},'folds':folds}

def run(db,out):
    con=sqlite3.connect(f'file:{Path(db).resolve()}?mode=ro',uri=True);recs=[]
    for rid,p,x0,y0,x1,y1,sx,sy,sz in con.execute('SELECT run_id,patch,min_x,min_y,max_x,max_y,x_to_m,y_to_m,z_to_m FROM terrain_patch ORDER BY patch'):
        a=np.array(con.execute('SELECT x_native,y_native,z_native FROM lidar_point WHERE run_id=? AND patch=? AND classification=2 ORDER BY point_index',(rid,p)).fetchall());pts=(a-[x0,y0,0])*[sx,sy,sz];w=np.array([(x1-x0)*sx,(y1-y0)*sy]);d={'patch':p,**evaluate(pts,w)};recs.append(d);print(p,d['rmse'],flush=True)
    con.close();avg={m:float(np.mean([r['rmse'][m] for r in recs])) for m in recs[0]['rmse']};result={'evidence':'EXPLORATORY_SAME_ACQUISITION_STRONGER_BASELINES','database_sha256':hashlib.sha256(Path(db).read_bytes()).hexdigest(),'patches':recs,'mean_patch_rmse_m':avg,'warning':'Previously studied patches. TIN uses local-plane fallback outside convex hull. No external validation.'};Path(out).write_text(json.dumps(result,indent=2));print(avg)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('db');p.add_argument('--out',required=True);a=p.parse_args();run(a.db,a.out)
