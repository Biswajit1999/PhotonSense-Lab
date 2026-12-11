"""Nested spatial model selection with fixed buffered blocks and IDW comparator.
Same-acquisition exploratory benchmark; no external surveyed reference.
"""
import argparse,hashlib,json,sqlite3
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
MODELS=('plane','robust_plane','quadratic','idw16')

def design(x,model):
    u,v=x.T; a=np.column_stack([np.ones(len(x)),u,v]); return np.column_stack([a,u*u,u*v,v*v]) if model=='quadratic' else a

def predict(x,z,t,model,width):
    if model=='idw16':
        d,i=cKDTree(x).query(t,k=min(16,len(x))); w=1/np.maximum(d,1e-6)**2; return (w*z[i]).sum(axis=1)/w.sum(axis=1)
    a=design(2*x/width-1,model); b=design(2*t/width-1,model)
    if np.linalg.matrix_rank(a)<a.shape[1]: raise ValueError('degenerate model')
    coef=np.linalg.lstsq(a,z,rcond=None)[0]
    if model=='robust_plane':
        for _ in range(30):
            r=z-a@coef; s=1.4826*np.median(np.abs(r-np.median(r)))
            if s<1e-10: break
            w=np.sqrt(np.minimum(1,1.345*s/np.maximum(np.abs(r),1e-12))); new=np.linalg.lstsq(a*w[:,None],z*w,rcond=None)[0]
            if np.linalg.norm(new-coef)<1e-9: coef=new;break
            coef=new
    return b@coef

def blocks(x,width,allowed):
    for i in range(3):
        for j in range(3):
            low=width*np.array([i,j])/3; high=width*np.array([i+1,j+1])/3
            idx=np.minimum(2,np.maximum(0,np.floor(3*x/width).astype(int)))
            test=allowed&(idx[:,0]==i)&(idx[:,1]==j)
            train=allowed&~np.all((x>=low-1)&(x<=high+1),axis=1)
            if test.sum()>=10 and train.sum()>=60: yield (i,j),train,test

def evaluate(pts,width):
    x,z=pts[:,:2],pts[:,2]; names=(*MODELS,'nested'); residual={k:np.full(len(z),np.nan) for k in names}; folds=[]
    for block,train,test in blocks(x,width,np.ones(len(z),bool)):
        loss={m:[] for m in MODELS}
        for _,tr,te in blocks(x,width,train):
            assert not np.any((tr|te)&test)
            for m in MODELS: loss[m].append(float(np.sqrt(np.mean((predict(x[tr],z[tr],x[te],m,width)-z[te])**2))))
        if min(map(len,loss.values()))<3: continue
        selected=min(MODELS,key=lambda m:np.mean(loss[m])); row={'block':block,'selected':selected,'n_test':int(test.sum()),'inner_rmse':{m:float(np.mean(v)) for m,v in loss.items()},'rmse':{}}
        for m in names:
            r=predict(x[train],z[train],x[test],selected if m=='nested' else m,width)-z[test];residual[m][test]=r;row['rmse'][m]=float(np.sqrt(np.mean(r*r)))
        folds.append(row)
    valid=np.isfinite(residual['nested']); assert valid.any() and all(np.array_equal(np.isfinite(r),valid) for r in residual.values())
    return {'n_test':int(valid.sum()),'coverage':float(valid.mean()),'folds':folds,'rmse':{m:float(np.sqrt(np.mean(r[valid]**2))) for m,r in residual.items()}}

def run(db,out):
    db=Path(db); con=sqlite3.connect(f'file:{db.resolve()}?mode=ro',uri=True); records=[]
    for rid,patch,x0,y0,x1,y1,sx,sy,sz in con.execute('SELECT run_id,patch,min_x,min_y,max_x,max_y,x_to_m,y_to_m,z_to_m FROM terrain_patch ORDER BY run_id,patch'):
        a=np.array(con.execute('SELECT x_native,y_native,z_native FROM lidar_point WHERE run_id=? AND patch=? AND classification=2 ORDER BY point_index',(rid,patch)).fetchall()); pts=(a-[x0,y0,0])*[sx,sy,sz]; width=np.array([(x1-x0)*sx,(y1-y0)*sy]); records.append({'patch':patch,'run_id':rid,**evaluate(pts,width)})
    con.close(); names=(*MODELS,'nested'); summary={m:float(np.mean([r['rmse'][m] for r in records])) for m in names}
    result={'evidence':'EXPLORATORY_NESTED_SPATIAL_HOLDOUT','database_sha256':hashlib.sha256(db.read_bytes()).hexdigest(),'patches':records,'mean_patch_rmse_m':summary,'limitations':'Previously examined same-acquisition patches; model selection uses only outer training data, but not an independent acquisition or surveyed accuracy. No novelty claim.'};Path(out).write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({'mean_patch_rmse_m':summary,'patches':[{k:r[k] for k in ('patch','n_test','coverage','rmse')} for r in records]},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('database');p.add_argument('--out',required=True);a=p.parse_args();run(a.database,a.out)
