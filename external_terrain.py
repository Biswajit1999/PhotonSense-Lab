"""PS-03: external acquisition transfer of frozen terrain comparators."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from laspy import CopcReader,Bounds
from terrain_strong_benchmark import evaluate
SOURCES=(
 ('chicago','https://data.pointcloud.org/chicago-downtown/chicago-downtown.copc.laz'),
 ('copenhagen','https://data.pointcloud.org/denmark/copenhagen-kastellet.copc.laz'),
 ('autzen2023','https://data.pointcloud.org/autzen-2023/autzen-2023/autzen-2023.copc.laz'),
)
FRACTIONS=((.4,.4),(.5,.5),(.6,.6))
SIDE_M=30.48
RES_M=.6096
def scales(crs):
    if crs is None or not crs.is_projected or len(crs.axis_info)!=3:raise ValueError('explicit projected horizontal and vertical CRS required')
    axes=crs.axis_info
    if [a.direction.lower() for a in axes]!=['east','north','up']:raise ValueError('unexpected CRS axis directions')
    s=np.array([a.unit_conversion_factor for a in axes],float)
    if not np.isfinite(s).all() or np.any(s<=0):raise ValueError('unverified units')
    return s
def patch_bounds(lo,hi,s,fraction):
    c=lo[:2]+np.asarray(fraction)*(hi[:2]-lo[:2]);half=SIDE_M/(2*s[:2])
    b=np.stack((c-half,c+half))
    if np.any(b[0]<lo[:2]) or np.any(b[1]>hi[:2]):raise ValueError('patch outside source extent')
    return b
def aggregate(records):
    ok=[r for r in records if r['status']=='SUCCESS' and r['coverage']>=.95]
    result={}
    for name,_ in SOURCES:
        rows=[r for r in ok if r['acquisition']==name]
        if len(rows)<2:continue
        result[name]={'n_patches':len(rows),'n_test':sum(r['n_test'] for r in rows),'mean_patch_rmse_m':{m:float(np.mean([r['rmse'][m] for r in rows])) for m in rows[0]['rmse']}}
    if not result:return {'acquisitions':result,'n_acquisitions':0}
    names=list(next(iter(result.values()))['mean_patch_rmse_m'])
    means={m:float(np.mean([r['mean_patch_rmse_m'][m] for r in result.values()])) for m in names}
    delta=[r['mean_patch_rmse_m']['nested_extended']-r['mean_patch_rmse_m']['local_plane128'] for r in result.values()]
    return {'acquisitions':result,'n_acquisitions':len(result),'equal_acquisition_mean_rmse_m':means,'paired_nested_minus_fixed_local128_m':delta,'paired_difference_range_m':[min(delta),max(delta)]}
def run(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);records=[]
    for name,url in SOURCES:
        try:
            with CopcReader.open(url,http_num_threads=2) as reader:
                h=reader.header;crs=h.parse_crs();s=scales(crs)
                metadata={'acquisition':name,'url':url,'header_mins':h.mins.tolist(),'header_maxs':h.maxs.tolist(),'crs_wkt':crs.to_wkt(),'axis_to_m':s.tolist()}
                (out/f'{name}_source.json').write_text(json.dumps(metadata,indent=2))
                prior=[]
                for i,frac in enumerate(FRACTIONS):
                    r={'acquisition':name,'patch':i,'fraction':frac,'source':url}
                    try:
                        b=patch_bounds(h.mins,h.maxs,s,frac)
                        if any(np.all(b[0]<old[1]) and np.all(old[0]<b[1]) for old in prior):raise ValueError('preselected patch overlaps prior patch')
                        prior.append(b)
                        points=reader.query(bounds=Bounds(mins=b[0],maxs=b[1]),resolution=RES_M/min(s[:2]))
                        xyz=np.column_stack([points.x,points.y,points.z]);cl=np.asarray(points.classification)
                        mask=(cl==2)&np.all((xyz[:,:2]>=b[0])&(xyz[:,:2]<=b[1]),axis=1);ground=xyz[mask]
                        if len(ground)<300 or len(ground)>25000 or not np.isfinite(ground).all():raise ValueError(f'ground count/finite gate: {len(ground)}')
                        pts=(ground-[*b[0],0])*s;width=(b[1]-b[0])*s[:2]
                        path=out/f'{name}_{i}.npz';np.savez_compressed(path,points_native=ground,bounds_native=b,axis_to_m=s)
                        r.update(status='SUCCESS',bounds_native=b.tolist(),n_ground=len(ground),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),**evaluate(pts,width))
                        if r['coverage']<.95:r['status']='LOW_COVERAGE'
                    except Exception as e:r.update(status='FAILED',error=str(e)[:500])
                    records.append(r);print('PS03_PATCH '+json.dumps({k:v for k,v in r.items() if k!='folds'},allow_nan=False),flush=True)
        except Exception as e:
            r={'acquisition':name,'source':url,'status':'FAILED_SOURCE','error':str(e)[:500]}
            records.append(r);print('PS03_SOURCE '+json.dumps(r),flush=True)
    a=aggregate(records);report={'evidence':'EXTERNAL_ACQUISITION_TERRAIN_TRANSFER_PILOT','records':records,'aggregate':a,'warning':'At most three independent acquisitions; descriptive paired range, no reliable acquisition-level CI. Same-acquisition holdout elevation, not surveyed accuracy. Fixed fractional bounding-box patches may fail; no replacements. TIN fallback outside hull. No algorithmic novelty claim.'}
    (out/'transfer.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    print('PS03_RESULT '+json.dumps(a,allow_nan=False))
    if a['n_acquisitions']<2:raise RuntimeError('fewer than two qualifying external acquisitions')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args();run(a.out)
