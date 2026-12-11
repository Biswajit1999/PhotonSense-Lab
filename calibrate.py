import argparse,json
from pathlib import Path
import cv2,numpy as np

def collect(folder,cols,rows,square):
    obj=np.zeros((rows*cols,3),np.float32)
    obj[:,:2]=np.mgrid[0:cols,0:rows].T.reshape(-1,2)*square
    objects=[]; points=[]; accepted=[]; rejected=[]; size=None
    for path in sorted(Path(folder).iterdir()):
        if path.suffix.lower() not in ('.jpg','.jpeg','.png','.tif','.tiff'): continue
        im=cv2.imread(str(path),cv2.IMREAD_GRAYSCALE)
        if im is None: rejected.append(str(path)); continue
        shape=im.shape[::-1]
        if size is None: size=shape
        if size!=shape: raise ValueError('Image sizes differ')
        ok,corners=cv2.findChessboardCornersSB(im,(cols,rows))
        if not ok: rejected.append(str(path)); continue
        objects.append(obj.copy()); points.append(corners.astype(np.float32)); accepted.append(str(path))
    return objects,points,accepted,rejected,size

def calibrate(train,holdout,cols,rows,square,out):
    if min(cols,rows)<3 or square<=0: raise ValueError('Invalid checkerboard')
    obj,img,used,bad,size=collect(train,cols,rows,square)
    if len(obj)<10: raise ValueError('At least 10 successful diverse training views required')
    rms,K,d,_,_=cv2.calibrateCamera(obj,img,size,None,None)
    ho,hi,hu,hb,hs=collect(holdout,cols,rows,square)
    if hs!=size or len(ho)<3: raise ValueError('Need at least 3 holdout views at same resolution')
    errors=[]
    for o,i,name in zip(ho,hi,hu):
        ok,r,t=cv2.solvePnP(o,i,K,d)
        if not ok: raise RuntimeError('Pose failed: '+name)
        pred,_=cv2.projectPoints(o,r,t,K,d)
        err=np.sqrt(np.mean(np.sum((pred.reshape(-1,2)-i.reshape(-1,2))**2,axis=1)))
        errors.append(dict(file=name,rms_px=float(err)))
    out=Path(out); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(dict(training_rms_px=rms,K=K.tolist(),distortion=d.ravel().tolist(),
        image_size=size,square_mm=square,train_used=used,train_rejected=bad,holdout_rejected=hb,
        holdout_pose_fit_errors=errors,holdout_rms_px=float(np.sqrt(np.mean([e['rms_px']**2 for e in errors]))),
        caveat='Holdout poses are fitted using fixed intrinsics; not independent metric depth validation.'),indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('train'); p.add_argument('holdout')
    p.add_argument('--cols',type=int,required=True); p.add_argument('--rows',type=int,required=True)
    p.add_argument('--square-mm',type=float,required=True); p.add_argument('--out',required=True)
    a=p.parse_args(); calibrate(a.train,a.holdout,a.cols,a.rows,a.square_mm,a.out)
