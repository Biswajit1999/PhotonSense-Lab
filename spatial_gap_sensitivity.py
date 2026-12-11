"""PS-04: fixed-model sensitivity to spatial exclusion buffer on real LiDAR."""
import argparse,base64,gzip,hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree,Delaunay
from terrain_strong_benchmark import predict
MODELS=('plane','quadratic','idw64','local_plane128','tin_fallback')
BUFFERS=(0.,1.,2.,4.)
def evaluate(xyz,width):
    x,z=xyz[:,:2],xyz[:,2];idx=np.clip(np.floor(3*x/width).astype(int),0,2)
    results=[]
    for gap in BUFFERS:
        r={m:np.full(len(z),np.nan) for m in MODELS};nearest=np.full(len(z),np.nan);fallback=np.zeros(len(z),bool);folds=[]
        for i in range(3):
            for j in range(3):
                lo=width*np.array([i,j])/3;hi=width*np.array([i+1,j+1])/3
                te=(idx[:,0]==i)&(idx[:,1]==j)
                tr=~np.all((x>=lo-gap)&(x<=hi+gap),axis=1)&~te
                if te.sum()==0:continue
                if tr.sum()<128:raise ValueError('insufficient training at frozen gap')
                assert not np.any(tr&te)
                nearest[te]=cKDTree(x[tr]).query(x[te])[0]
                fallback[te]=Delaunay(x[tr]).find_simplex(x[te])<0
                for m in MODELS:r[m][te]=predict(x[tr],z[tr],x[te],m,width)-z[te]
                folds.append({'block':[i,j],'n_train':int(tr.sum()),'n_test':int(te.sum()),'nearest_median_m':float(np.median(nearest[te])),'rmse_m':{m:float(np.sqrt(np.mean(r[m][te]**2))) for m in MODELS}})
        assert np.isfinite(nearest).all() and all(np.isfinite(v).all() for v in r.values())
        results.append({'buffer_m':gap,'n_test':len(z),'nearest_train_median_m':float(np.median(nearest)),'nearest_train_p90_m':float(np.quantile(nearest,.9)),'tin_fallback_fraction':float(np.mean(fallback)),'rmse_m':{m:float(np.sqrt(np.mean(v*v))) for m,v in r.items()},'folds':folds})
    return results
def main(root,out):
    rec=json.loads((root/'manifest.json').read_text())['datasets'][0];raw=(root/rec['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==rec['sha256']
    d=json.loads(gzip.decompress(raw));assert d['kind']=='real_lidar_class2'
    patches=[]
    for p in d['patches']:
        a=np.frombuffer(base64.b64decode(p['points']),dtype='<f4').reshape(-1,3).astype(float)
        assert len(a)==p['n'] and np.isfinite(a).all()
        patches.append({'patch':p['patch'],'n':len(a),'source_npz_sha256':p['npz_sha256'],'results':evaluate(a,np.asarray(p['size_xy_m']))})
    assert sum(p['n'] for p in patches)==15375
    means=[]
    for i,g in enumerate(BUFFERS):
        rr=[p['results'][i] for p in patches]
        means.append({'buffer_m':g,'mean_patch_rmse_m':{m:float(np.mean([r['rmse_m'][m] for r in rr])) for m in MODELS},'mean_patch_median_nearest_m':float(np.mean([r['nearest_train_median_m'] for r in rr])),'mean_patch_tin_fallback_fraction':float(np.mean([r['tin_fallback_fraction'] for r in rr]))})
    report={'evidence':'EXPLORATORY_REAL_SPATIAL_GAP_SENSITIVITY','bundle_sha256':rec['sha256'],'patches':patches,'equal_patch_summary':means,'warning':'Three patches from one previously inspected acquisition, float32 browser copies. Same test returns for all methods and buffers. Within-acquisition holdout error, not independent surveyed accuracy; no acquisition-level inference. TIN falls back to local plane32 outside training hull. Buffer is an additional exclusion around a whole held-out block, not the exact nearest-training distance.'}
    out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');print('RESEARCH_RESULT '+json.dumps({'evidence':report['evidence'],'equal_patch_summary':means,'patch_counts':[p['n'] for p in patches]},separators=(',',':')))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('docs/data'));p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.data,a.out)
