from pathlib import Path
from PIL import Image,ImageDraw
import cv2,numpy as np,json,hashlib,sys,importlib.util
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');sys.path.insert(0,str(R/'tools'));from anatomy_boot_pixels import select_boot
rows=json.load(open(B/'v134-bane-noel-slam-proposals.json'));regions=[[[60,410,145,505],[170,410,317,505]],[[45,390,160,475],[200,390,346,475]],[[30,420,140,511],[200,420,341,511]],[[40,350,150,447],[230,350,374,447]],[[60,255,135,346],[330,260,385,346]],[[75,265,150,363],[330,270,384,363]],[[80,375,170,458],[220,375,356,458]],[[60,410,145,505],[170,410,316,505]]]
cv=Image.new('RGB',(1600,710),'#203345');dr=ImageDraw.Draw(cv)
for i,(row,roi)in enumerate(zip(rows,regions)):
 im=Image.open(row['path']).convert('RGBA');roi=[[l,t,min(r,im.width),im.height]for l,t,r,b in roi];proof=dict(reviewed=False,width=im.width,height=im.height,sourceCellPixelSha256=hashlib.sha256(im.tobytes()).hexdigest(),bootRegions=roi);proof['reviewed']=True;sole,x,_=select_boot(im.tobytes(),im.width,im.height,proof);row.update(proposedBootProof=proof,proposedSole=sole,proposedX=x,contactReviewed=False)
 top=min(q[1]for q in roi);xx=i%4*400;yy=i//4*355;c=im.crop((0,top,im.width,im.height));cv.paste(c,(xx,yy+25),c)
 for l,t,r,b in roi:dr.rectangle((xx+l,yy+25+t-top,xx+r-1,yy+25+b-top-1),outline='orange')
 dr.line((xx,yy+25+sole-top,xx+im.width,yy+25+sole-top),fill='lime');dr.text((xx+5,yy+3),f'{i} boot{sole} auto{row["q"]["sole"]}',fill='white')
 if i in[4,5]:
  hand=[[155,235,250,im.height],[250,235,330,im.height]];hproof=dict(proof,bootRegions=hand);hs,hx,_=select_boot(im.tobytes(),im.width,im.height,hproof);row.update(proposedHandProof=hproof,proposedHandSole=hs)
  for l,t,r,b in hand:dr.rectangle((xx+l,yy+25+t-top,xx+r-1,yy+25+b-top-1),outline='#ff77bb')
  dr.text((xx+5,yy+16),f'hand{hs} minusboot{hs-sole}',fill='#ff88bb')
cv.save(B/'v134-bane-noel-slam-contact-proposals.png');(B/'v134-bane-noel-slam-contact-proposals.json').write_text(json.dumps(rows,indent=2)+'\n')
spec=importlib.util.spec_from_file_location('core',R/'tools/audit-head-core.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core);core.O=B/'v134-bane-noel-head';core.O.mkdir(exist_ok=True);ref=B/'keyart-references/bane-noel.png';canon=Image.open(ref).convert('RGBA');fd=cv2.FaceDetectorYN.create(str(B/'yunet.onnx'),'',canon.size,.6,.3,5000);_,f=fd.detect(cv2.cvtColor(np.array(canon)[:,:,:3],cv2.COLOR_RGB2BGR));f=max(f,key=lambda z:z[-1]);eye=[float((f[4]+f[6])/2),float((f[5]+f[7])/2)];mouth=[float((f[10]+f[12])/2),float((f[11]+f[13])/2)];canonicalSole=1420;cp=dict(sourceFrame=0,reference=(canonicalSole-eye[1])/core.V['commonEyeRatio'],eye=eye,face=dict(eye=eye,mouth=mouth),sole=canonicalSole)
unit=(rows[0]['proposedSole']-rows[0]['q']['face']['eye'][1])/core.V['commonEyeRatio'];other=(rows[7]['proposedSole']-rows[7]['q']['face']['eye'][1])/core.V['commonEyeRatio'];assert abs(unit/other-1)<.01
m=json.load(open(B/'packed-v4/bane-noel-combat.json'));fake='bane-noel-slam-v134'
for kind in ['movement','locomotion']:core.M[fake+'-'+kind]=dict(originalFile=str(ref),originalSha256=hashlib.sha256(ref.read_bytes()).hexdigest(),cells=[[0,0,*canon.size]])
core.M[fake+'-combat']=dict(originalFile=m['source'],originalSha256=m['sha256'],cells=[q['rect']for q in m['frames'][16:24]]);core.V['looks'][fake]=dict(banks=dict(reaction=[cp],combo0=[dict(sourceFrame=i,reference=unit,eye=row['q']['face']['eye'],face=row['q']['face'],sole=row['proposedSole'])for i,row in enumerate(rows)]));out=core.check(fake)
def head(im,e,u):
 d=36*u/260;crop=im.crop(tuple(round(v)for v in[e[0]-d,e[1]-d,e[0]+d,e[1]+d])).resize((192,192),Image.Resampling.LANCZOS);bg=Image.new('RGBA',crop.size,'#203345');bg.alpha_composite(crop);return bg
cv=Image.new('RGB',(1680,460),'#162534');dr=ImageDraw.Draw(cv);left=head(canon,eye,cp['reference'])
for i,row in enumerate(rows):
 x=i%4*420;y=i//4*230;cv.paste(left,(x+3,y+30));cv.paste(head(Image.open(row['path']).convert('RGBA'),row['q']['face']['eye'],unit),(x+211,y+30));dr.text((x+3,y+5),f'Noel slam{i} canonical / fixedphysicalhead',fill='white')
cv.save(B/'v134-bane-noel-slam-head-pairs.png');(B/'v134-bane-noel-slam-audit.json').write_text(json.dumps(dict(approved=False,sourceSha256=m['sha256'],canonicalEye=eye,canonicalSole=canonicalSole,unit=unit,otherGuardUnit=other,head=out,contacts=rows),indent=2)+'\n');print('guardunits',unit,other,'heads',[(q['frame'],q['scale'],q['score'],q['needsReview'])for q in out['rows']if q['bank']=='combo0']);print('actualhands',[(q['frame'],q.get('proposedHandSole'),q['proposedSole'])for q in rows])
