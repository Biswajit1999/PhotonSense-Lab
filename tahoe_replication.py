"""PS-06: fixed external ensemble replication, Lake Tahoe 2010.
Anonymous public OpenTopography bulk archive. Do not select on elevations/errors.
"""
import argparse, hashlib, json, math
from pathlib import Path
import boto3
from botocore import UNSIGNED
from botocore.config import Config
import laspy
import numpy as np
from pyproj import CRS
from scipy.spatial import cKDTree
from terrain_strong_benchmark import predict
from spatial_gap_sensitivity import BUFFERS, MODELS
ENDPOINT='https://opentopography.s3.sdsc.edu'
BUCKET='pc-bulk'
PREFIX='TAHOE/'
SOURCE='https://doi.org/10.5069/G9PN93H2'
CAP=150_000_000
SIDE=30.48
FRACTIONS=(.2,.5,.8)
NAMES=(*MODELS,'equal_mean','median_ensemble','local_pair_mean','local_triple_mean')
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
def select_tiles(entries):
    a=sorted((r for r in entries if r['Key'].lower().endswith(('.las','.laz')) and 0<r['Size']<=CAP),key=lambda r:r['Key'])
    if len(a)<3:raise ValueError('fewer than three bounded LAS/LAZ tiles')
    return [a[math.floor(f*(len(a)-1))] for f in FRACTIONS]
def check_crs(h):
    # Authoritative collection metadata explicitly declares NAD83 UTM10N, NAVD88, metres.
    # Reject conflicting embedded CRS; legacy LAS may omit vertical or all CRS metadata.
    c=h.parse_crs()
    if c is None:return {'embedded_wkt':None,'unit_basis':'collection metadata only; no embedded CRS'}
    horizontal=c.sub_crs_list[0] if c.is_compound else c
    if not horizontal.to_2d().equals(CRS.from_epsg(26910),ignore_axis_order=True):
        raise ValueError('embedded horizontal CRS conflicts with published EPSG:26910')
    for a in c.axis_info:
        if not np.isclose(a.unit_conversion_factor,1,rtol=0,atol=1e-9):raise ValueError('embedded non-metric axis')
    if c.is_compound:
        v=c.sub_crs_list[1]
        if not v.equals(CRS.from_epsg(5703),ignore_axis_order=True):raise ValueError('embedded vertical CRS conflicts with NAVD88')
    return {'embedded_wkt':c.to_wkt(),'unit_basis':'embedded horizontal plus published vertical metadata (embedded vertical checked if compound)'}
def read_patch(path):
    with laspy.open(path) as f:
        h=f.header; crs=check_crs(h);lo=np.asarray(h.mins);hi=np.asarray(h.maxs)
        center=(lo[:2]+hi[:2])/2;b=np.stack([center-SIDE/2,center+SIDE/2])
        if np.any(b[0]<lo[:2]) or np.any(b[1]>hi[:2]):raise ValueError('tile too small for frozen central patch')
        chunks=[];counts={}
        for p in f.chunk_iterator(500000):
            cl=np.asarray(p.classification);x=np.asarray(p.x);y=np.asarray(p.y);z=np.asarray(p.z)
            keep=(x>=b[0,0])&(x<=b[1,0])&(y>=b[0,1])&(y<=b[1,1])
            k,n=np.unique(cl[keep],return_counts=True)
            for a,v in zip(k,n):counts[str(int(a))]=counts.get(str(int(a)),0)+int(v)
            m=keep&(cl==2);chunks.append(np.column_stack([x[m],y[m],z[m]]))
        ground=np.concatenate(chunks)
    if not 300<=len(ground)<=25000 or not np.isfinite(ground).all():raise ValueError(f'ground count/finite gate: {len(ground)}')
    return ground,b,{'classification_counts':counts,'n_ground':len(ground),'bounds_m':b.tolist(),**crs}
def evaluate(points,width):
    x,z=points[:,:2],points[:,2];idx=np.clip(np.floor(3*x/width).astype(int),0,2);results=[];residuals=[]
    for gap in BUFFERS:
        r=np.full((len(z),len(NAMES)),np.nan);distance=np.full(len(z),np.nan);folds=[]
        for i in range(3):
            for j in range(3):
                lo=width*np.array([i,j])/3;hi=width*np.array([i+1,j+1])/3
                te=(idx[:,0]==i)&(idx[:,1]==j)
                tr=~np.all((x>=lo-gap)&(x<=hi+gap),axis=1)&~te
                if not te.any():continue
                if tr.sum()<128:raise ValueError('insufficient training points')
                assert not np.any(tr&te)
                p=np.column_stack([predict(x[tr],z[tr],x[te],m,width) for m in MODELS])
                preds=np.column_stack([p,p.mean(axis=1),np.median(p,axis=1),p[:,[2,3]].mean(axis=1),p[:,[2,3,4]].mean(axis=1)])
                r[te]=preds-z[te,None];distance[te]=cKDTree(x[tr]).query(x[te])[0]
                folds.append({'block':[i,j],'n_train':int(tr.sum()),'n_test':int(te.sum()),'rmse_m':dict(zip(NAMES,np.sqrt(np.mean(r[te]**2,axis=0)).tolist()))})
        if not np.isfinite(r).all() or not np.isfinite(distance).all():raise ValueError('incomplete held-out coverage')
        results.append({'buffer_m':gap,'n_test':len(z),'rmse_m':dict(zip(NAMES,np.sqrt(np.mean(r*r,axis=0)).tolist())),'mae_m':dict(zip(NAMES,np.mean(abs(r),axis=0).tolist())),'bias_m':dict(zip(NAMES,np.mean(r,axis=0).tolist())),'nearest_train_median_m':float(np.median(distance)),'folds':folds})
        residuals.append(r)
    return results,np.asarray(residuals)
def run(out):
    out.mkdir(parents=True,exist_ok=True)
    c=boto3.client('s3',endpoint_url=ENDPOINT,config=Config(signature_version=UNSIGNED,connect_timeout=15,read_timeout=60,retries={'max_attempts':2},s3={'addressing_style':'path'}))
    records=[];catalog=[];selected=[]
    try:
        for page in c.get_paginator('list_objects_v2').paginate(Bucket=BUCKET,Prefix=PREFIX):
            catalog.extend({'Key':r['Key'],'Size':int(r['Size']),'ETag':r.get('ETag')} for r in page.get('Contents',[]))
            if len(catalog)>100000:raise ValueError('catalog cap')
        write(out/'catalog.json',catalog);selected=select_tiles(catalog);write(out/'selection.json',selected)
    except Exception as e:
        records.append({'status':'CATALOG_FAILED','error':str(e)[:1000]})
    for i,tile in enumerate(selected):
        rec={'patch':i,'tile':tile,'status':'FAILED'}
        p=out/f'tile-{i}.laz' if tile['Key'].lower().endswith('.laz') else out/f'tile-{i}.las'
        try:
            c.download_file(BUCKET,tile['Key'],str(p))
            if p.stat().st_size!=tile['Size']:raise ValueError('size mismatch')
            rec['tile_sha256']=sha(p)
            ground,b,meta=read_patch(p);rec.update(meta)
            pts=ground-[*b[0],0];width=b[1]-b[0]
            patch=out/f'tahoe-{i}.npz';np.savez_compressed(patch,points_m=ground,bounds_m=b,classification=np.full(len(ground),2,dtype=np.uint8))
            rec['patch_sha256']=sha(patch)
            result,residuals=evaluate(pts,width)
            rpath=out/f'residuals-{i}.npz';np.savez_compressed(rpath,residual_m=residuals,models=NAMES,buffers=BUFFERS)
            rec.update(status='SUCCESS',results=result,residual_sha256=sha(rpath))
        except Exception as e:rec['error']=str(e)[:1000]
        finally:
            if p.exists():p.unlink()
        records.append(rec);print('TAHOE_PATCH '+json.dumps({k:v for k,v in rec.items() if k not in ('results','embedded_wkt')},allow_nan=False),flush=True)
    good=[r for r in records if r['status']=='SUCCESS'];summary=[]
    for i,gap in enumerate(BUFFERS):
        if not good:break
        rmse={m:float(np.mean([r['results'][i]['rmse_m'][m] for r in good])) for m in NAMES}
        differences=[r['results'][i]['rmse_m']['equal_mean']-r['results'][i]['rmse_m']['local_plane128'] for r in good]
        summary.append({'buffer_m':gap,'equal_patch_rmse_m':rmse,'n_test':sum(r['n_ground'] for r in good),'paired_equal_minus_local128_m':differences})
    report={'evidence':'EXTERNAL_LAKE_TAHOE_2010_TRANSFER','source_doi':SOURCE,'endpoint':ENDPOINT,'catalog_n':len(catalog),'selected_tiles':selected,'records':records,'summary':summary,'n_success':len(good),'warning':'Three deterministic tiles at most, one acquisition. No acquisition-level confidence interval. Published metadata supplies vertical CRS if absent from LAS. Comparison uses held-out measured returns, not surveyed absolute accuracy. No substitution of failed tiles. Full density differs from earlier COPC sample.'}
    write(out/'report.json',report)
    print('TAHOE_RESULT '+json.dumps({k:v for k,v in report.items() if k!='records'},separators=(',',':'),allow_nan=False),flush=True)
    if len(good)<2:raise RuntimeError('fewer than two eligible patches; preserve failure record')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(9,5),layout='constrained')
    for m in NAMES:ax.plot([r['buffer_m'] for r in summary],[r['equal_patch_rmse_m'][m] for r in summary],marker='o',label=m)
    ax.set(xlabel='Additional exclusion buffer (m)',ylabel='Equal-patch RMSE (m)',title='Lake Tahoe 2010 — held-out ground returns');ax.legend(ncol=2,fontsize=8);ax.grid(alpha=.2)
    fig.savefig(out/'rmse.png',dpi=200);plt.close(fig)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(a.out)
