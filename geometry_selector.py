"""PS-05: leave-one-patch-out geometry-conditioned model selection.
No held-out patch errors enter fitting of the selector. Exploratory, same acquisition.
"""
import argparse,base64,gzip,hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree,Delaunay
from terrain_strong_benchmark import predict
from spatial_gap_sensitivity import BUFFERS,MODELS

def features(x,z,t):
    d,i=cKDTree(x).query(t,k=64)
    offsets=x[i]-t[:,None,:]
    unit=offsets/np.maximum(d[:,:,None],1e-9)
    imbalance=np.linalg.norm(unit.mean(axis=1),axis=1)
    radius=np.maximum(d[:,-1],.01)
    a=np.concatenate([np.ones((*d.shape,1)),offsets/radius[:,None,None]],axis=2)
    zz=z[i]-z[i].mean(axis=1,keepdims=True)
    normal=np.einsum('nki,nkj->nij',a,a)+np.eye(3)*1e-6
    beta=np.linalg.solve(normal,np.einsum('nki,nk->ni',a,zz)[...,None])[...,0]
    rough=np.sqrt(np.mean((zz-np.einsum('nki,ni->nk',a,beta))**2,axis=1))
    outside=(Delaunay(x).find_simplex(t)<0).astype(float)
    return np.column_stack([np.log1p(d[:,0]),np.log1p(radius),imbalance,np.log1p(rough),outside])

def patch_rows(xyz,width):
    x,z=xyz[:,:2],xyz[:,2];idx=np.clip(np.floor(3*x/width).astype(int),0,2);rows=[]
    for gap in BUFFERS:
        for i in range(3):
            for j in range(3):
                lo=width*np.array([i,j])/3;hi=width*np.array([i+1,j+1])/3
                te=(idx[:,0]==i)&(idx[:,1]==j)
                tr=~np.all((x>=lo-gap)&(x<=hi+gap),axis=1)&~te
                if not te.any():continue
                assert tr.sum()>=128 and not np.any(te&tr)
                f=features(x[tr],z[tr],x[te]);r=np.column_stack([predict(x[tr],z[tr],x[te],m,width)-z[te] for m in MODELS])
                assert np.isfinite(f).all() and np.isfinite(r).all()
                rows.append((gap,f,r))
    assert sum(len(r) for _,_,r in rows)==len(z)*len(BUFFERS)
    return rows

def fit(f,r,weights):
    # Weighted ridge regression for squared residual, fixed penalty and feature scaling.
    w=weights/weights.sum();mu=np.sum(f*w[:,None],axis=0)
    scale=np.sqrt(np.sum((f-mu)**2*w[:,None],axis=0));scale=np.maximum(scale,1e-6)
    a=np.column_stack([np.ones(len(f)),np.clip((f-mu)/scale,-5,5)])
    ridge=np.diag([0.,.1,.1,.1,.1,.1])
    b=np.linalg.solve(a.T@(a*w[:,None])+ridge,a.T@((r*r)*w[:,None]))
    fixed=int(np.argmin(np.sum(r*r*w[:,None],axis=0)))
    return mu,scale,b,fixed

def choose(f,model):
    mu,s,b,_=model;a=np.column_stack([np.ones(len(f)),np.clip((f-mu)/s,-5,5)])
    return np.argmin(a@b,axis=1)

def main(root,out):
    rec=json.loads((root/'manifest.json').read_text())['datasets'][0];raw=(root/rec['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==rec['sha256']
    d=json.loads(gzip.decompress(raw));assert d['kind']=='real_lidar_class2'
    patches={}
    for p in d['patches']:
        a=np.frombuffer(base64.b64decode(p['points']),dtype='<f4').reshape(-1,3).astype(float)
        assert len(a)==p['n'] and np.isfinite(a).all()
        patches[p['patch']]=patch_rows(a,np.asarray(p['size_xy_m']))
    results=[]
    for key,rows in patches.items():
        train=[rr for k,rr in patches.items() if k!=key]
        fs=[];rs=[];ws=[]
        for rr in train:
            f=np.concatenate([v[1] for v in rr]);r=np.concatenate([v[2] for v in rr])
            fs.append(f);rs.append(r);ws.append(np.full(len(f),1/len(f)))
        model=fit(np.concatenate(fs),np.concatenate(rs),np.concatenate(ws))
        per=[]
        for gap in BUFFERS:
            rr=[v for v in rows if v[0]==gap];f=np.concatenate([v[1] for v in rr]);r=np.concatenate([v[2] for v in rr])
            ids=choose(f,model);adaptive=r[np.arange(len(r)),ids];glob=r[:,model[3]];ensemble=r.mean(axis=1)
            vals={m:float(np.sqrt(np.mean(r[:,i]**2))) for i,m in enumerate(MODELS)}
            vals.update(geometry_selector=float(np.sqrt(np.mean(adaptive**2))),training_global=float(np.sqrt(np.mean(glob**2))),equal_mean=float(np.sqrt(np.mean(ensemble**2))))
            per.append({'buffer_m':gap,'n':len(r),'rmse_m':vals,'choices':{m:int((ids==i).sum()) for i,m in enumerate(MODELS)}})
        results.append({'heldout_patch':key,'training_patches':[k for k in patches if k!=key],'training_global_model':MODELS[model[3]],'buffers':per})
    means=[]
    for i,gap in enumerate(BUFFERS):
        rr=[r['buffers'][i] for r in results];means.append({'buffer_m':gap,'n_test':sum(r['n'] for r in rr),'equal_patch_rmse_m':{k:float(np.mean([r['rmse_m'][k] for r in rr])) for k in rr[0]['rmse_m']}})
    report={'evidence':'REAL_LEAVE_ONE_PATCH_OUT_GEOMETRY_SELECTOR','bundle_sha256':rec['sha256'],'features':['log1p nearest distance','log1p 64th distance','angular imbalance','log1p local plane residual RMS','outside convex hull'],'ridge':.1,'patches':results,'summary':means,'warning':'Previously inspected patches of one acquisition. Target XY and training elevations are used, never target elevation for selection. Training errors computed from disjoint spatial folds in other patches. No independent acquisition validation or reliable generalization uncertainty. Repeated buffers are not independent observations. Fixed comparators include the full PS-04 set.'}
    out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');print('RESEARCH_RESULT '+json.dumps(report,separators=(',',':'),allow_nan=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('docs/data'));p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.data,a.out)
