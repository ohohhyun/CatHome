"""Read-only HD cutout pixel audit; does not authorize runtime integration."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,os,cv2,numpy as np,importlib.util,concurrent.futures
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=R/'art-source/anatomy2206-selection-candidates';D.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('core',R/'tools/audit-head-core.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core);core.O=B/'selection-head-v123';core.O.mkdir(exist_ok=True)
fd=cv2.FaceDetectorYN.create(str(B/'yunet.onnx'),'',(1024,1536),.6,.3,5000)
plan=[('kael-noel', 'exec-ced1e9d4-6d49-4265-9ec2-a3a4301dc28a.png', 1423, [180, 1250, 910, 1480]), ('kael-ember', 'exec-00eccb96-3060-4aac-8bd9-d674d9f1e16b.png', 1389, [180, 1250, 910, 1480])]
rows=[]
def face(im):
 a=np.array(im);rgb=a[:,:,:3].copy();rgb[a[:,:,3]<100]=96;fd.setInputSize(im.size);_,f=fd.detect(cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR));assert f is not None;f=max(f,key=lambda f:f[-1]);return dict(eye=[float((f[4]+f[6])/2),float((f[5]+f[7])/2)],mouth=[float((f[10]+f[12])/2),float((f[11]+f[13])/2)])
for id,filename,canonicalSole,region in plan:
 raw=Path('/workspace/generated_images')/filename;dest=D/filename
 if not dest.exists():os.link(raw,dest)
 ref=B/'keyart-references'/f'{id}.png';refdest=D/(id+'-canonical.png')
 if not refdest.exists():os.link(ref,refdest)
 canon=Image.open(ref).convert('RGBA');candidate=Image.open(raw).convert('RGBA');assert candidate.size==(1024,1536);f=face(canon);g=face(candidate);a=np.array(candidate);x0,y0,x1,y1=region;ys,xs=np.where(a[y0:y1,x0:x1,3]>=200);sole=int(ys.max()+y0)
 fp=dict(sourceFrame=0,eye=f['eye'],face=f,sole=canonicalSole,reference=(canonicalSole-f['eye'][1])/core.V['commonEyeRatio']);gp=dict(sourceFrame=0,eye=g['eye'],face=g,sole=sole,reference=(sole-g['eye'][1])/core.V['commonEyeRatio']);fake='selection-v123-'+id
 for kind,path,im in [('movement',ref,canon),('locomotion',ref,canon),('combat',raw,candidate)]:core.M[fake+'-'+kind]=dict(originalFile=str(path),originalSha256=hashlib.sha256(path.read_bytes()).hexdigest(),cells=[[0,0,*im.size]])
 core.V['looks'][fake]=dict(banks=dict(reaction=[fp],combo0=[gp]));alpha=a[:,:,3];border=np.concatenate([alpha[:5].ravel(),alpha[-5:].ravel(),alpha[:,:5].ravel(),alpha[:,-5:].ravel()]);row=dict(id=id,approved=False,raw=dict(file=str(dest.relative_to(R)),sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),width=1024,height=1536),actualImageInputs=[dict(file=str(refdest.relative_to(R)),sha256=hashlib.sha256(ref.read_bytes()).hexdigest())],canonicalLandmarks=fp,candidateLandmarks=gp,candidateBootRegion=region,alpha=dict(clearFraction=float((alpha<3).mean()),opaqueFraction=float((alpha>245).mean()),outerFivePixelMaximum=int(border.max()),outerFivePixelsAbove10=int((border>10).sum())),nativeSourcePixelsPerBodyUnit=gp['reference']/260,reviewed=False);rows.append(row)
 # Fixed physical-scale head crops, analytical preview only.
 cv=Image.new('RGB',(900,500),(25,40,55));d=ImageDraw.Draw(cv)
 for col,(label,im,p) in enumerate([('native painting',canon,fp),('transparent cutout',candidate,gp)]):
  k=260/p['reference'];e=p['eye'];box=(round(e[0]-35/k),round(e[1]-35/k),round(e[0]+35/k),round(e[1]+40/k));cr=im.crop(box).resize((420,450),Image.Resampling.LANCZOS);cv.paste(cr,(col*450,40),cr);d.text((col*450+5,5),id+' '+label+' fixed body unit',fill='white')
 cv.save(B/(id+'-selection-fixed-head-v123.png'))
for row,head in zip(rows,concurrent.futures.ThreadPoolExecutor(max_workers=2).map(core.check,['selection-v123-'+r['id']for r in rows])):row['headDiagnostic']=head
out=dict(approved=False,scope='Two current nativeHD selection cutouts only. Actual canonical sole outlines manually inspected at4x pixels (Noel1423,Ember1389), reflection/shadowbelow excluded; newcutout soles measured from boot alpha, detector eyes require manual visual confirmation. No facial fitting, nonuniform resize or runtime asset integration. All-motion and final desktop/tablet rendering remain required.',candidates=rows);(D/'diagnostic-v123.json').write_text(json.dumps(out,indent=2)+'\n')
for r in rows:print(r['id'],'eyes',r['canonicalLandmarks']['eye'],r['candidateLandmarks']['eye'],'soles',r['canonicalLandmarks']['sole'],r['candidateLandmarks']['sole'],'alpha',r['alpha'],'head',[(p['scale'],p['score'],p['needsReview'])for p in r['headDiagnostic']['rows']if p['bank']=='combo0'],flush=True)
