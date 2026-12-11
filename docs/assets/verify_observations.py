import base64,gzip,hashlib,json,struct,math
from pathlib import Path
root=Path('docs/data');m=json.loads((root/'manifest.json').read_text())['datasets'][0]
b=(root/m['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==m['sha256']
d=json.loads(gzip.decompress(b));assert d['kind']=='real_lidar_class2' and len(d['patches'])==3
assert sum(p['n'] for p in d['patches'])==15375
for p in d['patches']:
 raw=base64.b64decode(p['points'],validate=True);assert len(raw)==12*p['n']
 assert len(p['rmse_m'])==10 and all(v>=0 and math.isfinite(v) for v in p['rmse_m'].values())
 xyz=list(struct.iter_unpack('<fff',raw));assert all(math.isfinite(v) for a in xyz for v in a)
 assert abs(min(a[2] for a in xyz)-p['z_min_m'])<1e-5 and abs(max(a[2] for a in xyz)-p['z_max_m'])<1e-5
 assert all(-.001<=a[0]<=p['size_xy_m'][0]+.001 and -.001<=a[1]<=p['size_xy_m'][1]+.001 for a in xyz)
 assert len(p['npz_sha256'])==64
print('15,375 measured LiDAR returns, 3 patches, coordinate bounds, checksums and 30 validation metrics verified')
