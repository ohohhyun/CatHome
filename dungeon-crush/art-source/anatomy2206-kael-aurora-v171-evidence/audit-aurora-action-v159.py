from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,sys,importlib.util,concurrent.futures
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v159-aurora-action');sys.path.insert(0,str(R/'tools'));from anatomy_boot_pixels import select_boot
m=json.load(open(B/'packed-v4/qa-kael-aurora-action0-v159.json'));a=json.load(open(B/'annotations-v4/qa-kael-aurora-action0-v159.json'));assert m['sha256']==a['sourceSha256'];im=Image.open(m['source']).convert('RGBA');rows=[]
for f,q in zip(m['frames'],a['frames']):
 x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));proof=dict(reviewed=True,width=w,height=h,bootRegions=[[0,h-75,w,h]],rawIndex=f['rawIndex'],sourceCellPixelSha256=hashlib.sha256(z.tobytes()).hexdigest());sole,xx,_=select_boot(z.tobytes(),w,h,proof);rows.append(dict(frame=f['index'],sourceFrame=f['index'],rawSha256=f['rawSha256'],rawIndex=f['rawIndex'],sole=sole,eye=q['face']['eye'],face=q['face'],proof=proof))
# Fixed rule: pick the highest face-confidence actual upright source endpoint, before head diagnostics.
guard=max((rows[i]for i in[0,7]),key=lambda q:q['face']['confidence']);V=json.load(open(R/'art-source/anatomy2206-review.json'));unit=(guard['sole']-guard['eye'][1])/V['commonEyeRatio']
for q in rows:q['reference']=unit
cv=Image.new('RGB',(1600,380),'#203345');dr=ImageDraw.Draw(cv)
for i,(f,row)in enumerate(zip(m['frames'],rows)):
 x,y,w,h=f['rect'];z=im.crop((x,y+h-90,x+w,y+h));xx=i%4*400;yy=i//4*190;cv.paste(z,(xx,yy+30),z);dr.text((xx+3,yy+3),f'{i}: sole{row["sole"]}',fill='white');dr.line((xx,yy+30+row['sole']-(h-90),xx+w-1,yy+30+row['sole']-(h-90)),fill='lime')
cv.save(D/'boots-native.png');(B/'v159-aurora-action-contact-proposals.json').write_text(json.dumps(dict(approved=False,guardIndex=guard['frame'],physicalReference=unit,rows=rows),indent=2)+'\n')
spec=importlib.util.spec_from_file_location('core',R/'tools/audit-head-core.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core);core.O=D/'head-core';core.O.mkdir(exist_ok=True);id='qa-kael-aurora-action0-v159';neutral=core.V['looks']['kael-aurora']['banks']['reaction'][0]
for kind in['movement','locomotion']:core.M[id+'-'+kind]=core.M['kael-aurora-movement']
core.M[id+'-combat']=dict(originalFile=m['source'],originalSha256=m['sha256'],cells=[f['rect']for f in m['frames']]);core.V['looks'][id]=dict(banks=dict(reaction=[neutral],combo0=rows));r=core.check(id)
def head(z,eye,ref):
 rr=36*ref/260;c=z.crop(tuple(round(v)for v in[eye[0]-rr,eye[1]-rr,eye[0]+rr,eye[1]+rr])).resize((192,192),Image.Resampling.LANCZOS);b=Image.new('RGBA',c.size,'#203345');b.alpha_composite(c);return b.convert('RGB')
nm=core.M['kael-aurora-movement'];ni=Image.open(R/nm['originalFile']).convert('RGBA');x,y,w,h=nm['cells'][neutral['sourceFrame']];base=head(ni.crop((x,y,x+w,y+h)),neutral['eye'],neutral['reference'])
for k in range(2):
 cv=Image.new('RGB',(1680,230),'#14202c');dr=ImageDraw.Draw(cv)
 for j in range(4):
  i=k*4+j;f=m['frames'][i];x,y,w,h=f['rect'];z=head(im.crop((x,y,x+w,y+h)),rows[i]['eye'],unit);xx=j*420;cv.paste(base,(xx+4,35));cv.paste(z,(xx+212,35));hr=next(q for q in r['rows']if q['bank']=='combo0'and q['frame']==i);dr.text((xx+4,3),f'neutral/current{i}: skull{hr["scale"]} NCC{hr["score"]}',fill='white');dr.text((xx+4,18),'FIXED source stature / no fitting',fill='orange')
 cv.save(D/f'head-pairs-{k}.png')
(B/'v159-aurora-action-head-audit.json').write_text(json.dumps(dict(approved=False,guardIndex=guard['frame'],physicalReference=unit,report=r),indent=2)+'\n');print('Guard',guard['frame'],'source unit',unit);print([(q['frame'],q['scale'],q['score'],q['needsReview'])for q in r['rows']if q['bank']=='combo0'])
