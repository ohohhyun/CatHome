from pathlib import Path
from PIL import Image,ImageDraw
import cv2,numpy as np,json,hashlib
B=Path('/workspace/work/polish2206');D=Path('/dev/shm/dungeon-crush-2206/v189-jump-waist');D.mkdir(exist_ok=True);records=[]
for v in[174,182,187]:
 m=json.load(open(B/f'packed-v4/qa-aurora-jump-v{v}.json'));ann=json.load(open(B/f'annotations-v4/qa-aurora-jump-v{v}.json'));im=Image.open(m['source']).convert('RGBA');rows=[];cv=Image.new('RGB',(1080,1080),'#203345');dr=ImageDraw.Draw(cv)
 for f,q in zip(m['frames'],ann['frames']):
  x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));a=np.array(z);hsv=cv2.cvtColor(a[:,:,:3],cv2.COLOR_RGB2HSV);mask=((hsv[:,:,0]>=38)&(hsv[:,:,0]<=100)&(hsv[:,:,1]>70)&(a[:,:,3]>200)).astype('uint8');mask[:round(h*.3)]=0;mask[round(h*.72):]=0;_,la,stats,cent=cv2.connectedComponentsWithStats(mask,8);k=max(range(1,len(stats)),key=lambda k:stats[k][4]);p=cent[k];eye=np.array(q['face']['eye']);d=float(np.linalg.norm(p-eye));rows.append(dict(index=f['index'],eye=eye.tolist(),emeraldBelt=p.tolist(),sourceCellPixelSha256=hashlib.sha256(a.tobytes()).hexdigest(),pixelDistance=d,proposedMarkerReviewed=False));i=f['index'];xx=i%3*360;yy=i//3*540;cv.paste(z,(xx,yy+25),z)
  for label,point,color in [('actualeye',eye,'orange'),('actualgreenwaist',p,'cyan')]:
   cx,cy=point;dr.ellipse((xx+cx-4,yy+25+cy-4,xx+cx+4,yy+25+cy+4),outline=color,width=2)
  dr.line((xx+eye[0],yy+25+eye[1],xx+p[0],yy+25+p[1]),fill='cyan');dr.text((xx+3,yy+3),f'V{v}/{i} distance{d:.2f}',fill='white')
 ref=np.mean([q['pixelDistance']for q in rows[4:]])
 for q in rows:q['ratioToOwnUprightMean']=q['pixelDistance']/ref
 print(v,[round(q['ratioToOwnUprightMean'],3)for q in rows]);cv.save(D/f'waist-v{v}.png');records.append(dict(version=v,packedSha256=m['sha256'],rows=rows))
(B/'v189-actual-eye-belt-diagnostic.json').write_text(json.dumps(dict(approved=False,scope='Sourcebound actualeye and visibleemeraldBeltpixel component distance diagnostic, not invisiblebone inference or automatic anatomicalfitting. Manualmarkerreview pending.',records=records),indent=2)+'\n')
