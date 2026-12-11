import argparse,subprocess,json,hashlib,time
from datetime import datetime,timezone
from pathlib import Path

def capture(out,count,exposure,gain,raw):
    if count<1 or exposure<1 or gain<=0: raise ValueError('Invalid acquisition settings')
    out=Path(out); out.mkdir(parents=True,exist_ok=False)
    camera=subprocess.run(['rpicam-hello','--list-cameras'],capture_output=True,text=True,check=True)
    (out/'camera_inventory.txt').write_text(camera.stdout+camera.stderr)
    for i in range(count):
        stem=out/f'frame_{i:03d}'; image=stem.with_suffix('.jpg'); metadata=stem.with_suffix('.json')
        cmd=['rpicam-still','--nopreview','--timeout','1500','--shutter',str(exposure),
             '--gain',str(gain),'--metadata',str(metadata),'--metadata-format','json','-o',str(image)]
        if raw: cmd+=['--raw']
        start=datetime.now(timezone.utc).isoformat()
        subprocess.run(cmd,check=True)
        files=[dict(path=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(out.glob(stem.name+'.*'))]
        with (out/'manifest.jsonl').open('a') as f:
            f.write(json.dumps(dict(command=cmd,command_start_utc=start,command_end_utc=datetime.now(timezone.utc).isoformat(),files=files))+'\n')
        time.sleep(.5)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--out',required=True); p.add_argument('--count',type=int,default=10)
    p.add_argument('--exposure-us',type=int,default=10000); p.add_argument('--gain',type=float,default=1); p.add_argument('--raw',action='store_true')
    a=p.parse_args(); capture(a.out,a.count,a.exposure_us,a.gain,a.raw)
