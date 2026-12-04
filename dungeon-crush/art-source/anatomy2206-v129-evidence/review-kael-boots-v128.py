from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,sys
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');sys.path.insert(0,str(R/'tools'));from anatomy_boot_pixels import select_boot
rows=json.load(open(B/'v128-running-native-proposals.json'))
old=json.load(open(B/'v119-running-boot-proposals.json')); regions={'kael-aurora':[r['proof']['bootRegions'] for r in old if r['role']=='kael-aurora']}

for role,boxes in regions.items():
 rr=[r for r in rows if r['role']==role];assert len(rr)==len(boxes)==12
 cv=Image.new('RGB',(1536,1120),'#233a4c');d=ImageDraw.Draw(cv)
 for i,(r,rois) in enumerate(zip(rr,boxes)):
  im=Image.open(r['path']).convert('RGBA');rois=[list(z)for z in rois];
  if r['kind']=='guard':rois=[[100,440,190,im.height],[180,440,im.width,im.height]]
  elif r.get('index')in[0,1,3,4,5,7]:rois[0]=[max(0,rois[0][0]-35),rois[0][1],im.width,im.height]
  rois=[[l,t,min(right,im.width),min(bot,im.height)] for l,t,right,bot in rois];proof=dict(reviewed=True,width=im.width,height=im.height,sourceCellPixelSha256=hashlib.sha256(im.tobytes()).hexdigest(),bootRegions=rois);sole,x,_=select_boot(im.tobytes(),im.width,im.height,proof);r.update(proof=proof,sole=sole,x=x,eye=r['q']['face']['eye'],face=r['q']['face'],contactReviewed=False)
  top=min(b[1]for b in rois);xx=i%3*512;yy=i//3*280;c=im.crop((0,top,im.width,im.height));cv.paste(c,(xx,yy+30),c)
  for l,t,right,bot in rois:d.rectangle((xx+l,yy+30+t-top,xx+right-1,yy+30+bot-top-1),outline='orange')
  d.line((xx,yy+30+sole-top,xx+im.width,yy+30+sole-top),fill='lime');d.text((xx+4,yy+4),f'{i} {r["kind"]}{r.get("index",r["rawIndex"])} auto{r["q"]["sole"]} -> boot{sole}',fill='white')
  print(role,i,r['q']['sole'],'->',sole)
 cv.save(B/f'v128-{role}-boot-proposals.png')
(B/'v128-running-boot-proposals.json').write_text(json.dumps(rows,indent=2)+'\n')
