"""Export actual class-2 Autzen 2023 points and held-out validation records."""
import argparse,base64,gzip,hashlib,io,json,zipfile
from pathlib import Path
import numpy as np
EXPECTED='50c95ca1a95616782dda8195e0e69cd40ad7c7b1855537ba99416eedce01bc35'
def sha(b):return hashlib.sha256(b).hexdigest()
def run(archive,key,out):
 raw=Path(archive).read_bytes()
 if sha(raw)!=EXPECTED:raise ValueError('artifact checksum mismatch')
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  report=json.loads(z.read('transfer.json'));source=json.loads(z.read('autzen2023_source.json'));records=[]
  for r in report['records']:
   if r['status']!='SUCCESS' or r['acquisition']!='autzen2023':continue
   b=z.read(f"autzen2023_{r['patch']}.npz");assert sha(b)==r['sha256']
   with np.load(io.BytesIO(b),allow_pickle=False) as a:
    s=a['axis_to_m'];bounds=a['bounds_native'];p=a['points_native']
   assert np.allclose(s,source['axis_to_m'],rtol=0,atol=1e-12)
   assert len(p)==r['n_ground']==r['n_test'] and np.isfinite(p).all()
   # Shift x/y to patch origin BEFORE float32 conversion; retain absolute NAVD88 elevation in meters.
   origin=[float(bounds[0,0]*s[0]),float(bounds[0,1]*s[1])]
   points=(p*s-[*origin,0]).astype('<f4')
   assert np.max(np.abs(points.astype(float)-(p*s-[*origin,0])))<1e-4
   records.append({'patch':r['patch'],'n':len(points),'shape':list(points.shape),'npz_sha256':r['sha256'],'origin_xy_m':origin,'size_xy_m':((bounds[1]-bounds[0])*s[:2]).tolist(),'z_min_m':float(points[:,2].min()),'z_max_m':float(points[:,2].max()),'points':base64.b64encode(points.tobytes()).decode(),'rmse_m':r['rmse'],'coverage':r['coverage'],'folds':r['folds']})
 assert len(records)==3 and sum(r['n'] for r in records)==15375
 result={'schema':1,'kind':'real_lidar_class2','artifact_id':16532317186,'run_id':48804529921,'artifact_sha256':EXPECTED,'source':source,'dtype':'float32-le','points_encoding':'base64','patches':records,'notes':'All acquired class-2 points from three patches in one external acquisition. Local horizontal coordinates in metres; vertical NAVD88 height converted from US survey feet to metres. Float32 browser copy; not independent surveyed accuracy.'}
 packed=gzip.compress(json.dumps(result,separators=(',',':'),allow_nan=False).encode(),compresslevel=9,mtime=0)
 Path(out).write_bytes(packed)
 assert sum(r['n'] for r in json.loads(gzip.decompress(packed))['patches'])==15375
 print('EXPORT_META '+json.dumps({'file':str(out),'dataset':key,'points':15375,'patches':3,'bytes':len(packed),'sha256':sha(packed)}))
 enc=base64.b64encode(packed).decode()
 for i in range(0,len(enc),4096):print('DATA_CHUNK '+str(i//4096)+' '+enc[i:i+4096])
 print('DATA_DONE '+str(len(enc)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('dataset',choices=['autzen2023']);p.add_argument('--out',required=True);a=p.parse_args();run(a.archive,a.dataset,a.out)
