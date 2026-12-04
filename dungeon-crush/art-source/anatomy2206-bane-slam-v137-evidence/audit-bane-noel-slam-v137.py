from pathlib import Path
from PIL import Image,ImageDraw
import cv2,numpy as np,json,hashlib,sys,importlib.util
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');sys.path.insert(0,str(R/'tools'));from anatomy_boot_pixels import select_boot
j=json.load(open(B/'v137-bane-noel-native-proposals.json'));m=json.load(open(B/'packed-v4/bane-noel-combat.json'));assert j['packedSha256']==m['sha256'];ann=json.load(open(B/'annotations-v4/bane-noel-combat.json'));assert ann['sourceSha256']==m['sha256'];rows=[dict(index=0,path=j['probe']['path'],q=j['probe']['q'])]+j['poses'];regions=[[[65,615,165,719],[265,615,410,719]],[[85,510,180,624],[360,500,520,624]],[[75,340,155,444],[420,345,508,444]],[[75,370,160,471],[360,375,490,471]]]
cv=Image.new('RGB',(1150,470),'#203345');dr=ImageDraw.Draw(cv)
for i,(row,roi)in enumerate(zip(rows,regions)):
 im=Image.open(row['path']).convert('RGBA');proof=dict(reviewed=True,width=im.width,height=im.height,sourceCellPixelSha256=hashlib.sha256(im.tobytes()).hexdigest(),bootRegions=roi);sole,x,_=select_boot(im.tobytes(),im.width,im.height,proof);row.update(bootProof=proof,sole=sole,soleX=x,contactReviewed=True,reviewScope='Actual viewed native boots/gauntlets only; not head/style/wholeart approval')
 top=min(v[1]for v in roi);xx=i%2*575;yy=i//2*235;c=im.crop((0,top,im.width,im.height));cv.paste(c,(xx,yy+25),c)
 for l,t,r,b in roi:dr.rectangle((xx+l,yy+25+t-top,xx+r-1,yy+25+b-top-1),outline='orange')
 dr.line((xx,yy+25+sole-top,xx+im.width,yy+25+sole-top),fill='lime');dr.text((xx+5,yy+5),f'{row["index"]} boot{sole}',fill='white')
 if row['index']in[20,21]:
  hand=[[195,270,315,444],[315,270,420,444]]if row['index']==20 else[[225,350,300,440],[330,350,360,440]];hp=dict(proof,bootRegions=hand);hs,hx,_=select_boot(im.tobytes(),im.width,im.height,hp);row.update(handProof=hp,handSole=hs,individualHandSoles=[select_boot(im.tobytes(),im.width,im.height,dict(proof,bootRegions=[region]))[0]for region in hand]);assert all(s<region[3]-2 for s,region in zip(row['individualHandSoles'],hand)), 'Contact ROI truncates object or includes leg below gauntlet'
  for l,t,r,b in hand:dr.rectangle((xx+l,yy+25+t-top,xx+r-1,yy+25+b-top-1),outline='#ff77bb')
  dr.text((xx+160,yy+5),f'gauntlet{hs} difference{hs-sole}',fill='#ff88bb')
cv.save(B/'v137-bane-noel-contacts.png')
spec=importlib.util.spec_from_file_location('core',R/'tools/audit-head-core.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core);core.O=B/'v137-bane-noel-head';core.O.mkdir(exist_ok=True);ref=B/'keyart-references/bane-noel.png';canon=Image.open(ref).convert('RGBA');fd=cv2.FaceDetectorYN.create(str(B/'yunet.onnx'),'',canon.size,.6,.3,5000);_,f=fd.detect(cv2.cvtColor(np.array(canon)[:,:,:3],cv2.COLOR_RGB2BGR));f=max(f,key=lambda z:z[-1]);eye=[float((f[4]+f[6])/2),float((f[5]+f[7])/2)];mouth=[float((f[10]+f[12])/2),float((f[11]+f[13])/2)];cp=dict(sourceFrame=0,reference=(1420-eye[1])/core.V['commonEyeRatio'],eye=eye,face=dict(eye=eye,mouth=mouth),sole=1420)
unit=(rows[0]['sole']-rows[0]['q']['face']['eye'][1])/core.V['commonEyeRatio'];old=json.load(open(B/'v134-bane-noel-slam-audit.json'));oldUnit=old['unit'];fake='bane-noel-slam-v137'
core.M[fake+'-movement']=dict(originalFile=str(ref),originalSha256=hashlib.sha256(ref.read_bytes()).hexdigest(),cells=[[0,0,*canon.size]])
probe=Path(j['probe']['path']);core.M[fake+'-locomotion']=dict(originalFile=str(probe),originalSha256=hashlib.sha256(probe.read_bytes()).hexdigest(),cells=[[0,0,*Image.open(probe).size]])
core.M[fake+'-combat']=dict(originalFile=m['source'],originalSha256=m['sha256'],cells=[f['rect']for f in m['frames'][16:24]])
frameRows=[]
for i in range(8):
 q=ann['frames'][16+i];source=next((v for v in rows if v['index']==16+i),None);u=unit if source else oldUnit;sole=source['sole']if source else old['contacts'][i]['proposedSole'];frameRows.append(dict(sourceFrame=i,reference=u,eye=q['face']['eye'],face=q['face'],sole=sole))
core.V['looks'][fake]=dict(banks=dict(reaction=[cp],run=[dict(sourceFrame=0,reference=unit,eye=rows[0]['q']['face']['eye'],face=rows[0]['q']['face'],sole=rows[0]['sole'])],combo0=frameRows));out=core.check(fake)
def head(im,e,u):
 d=36*u/260;crop=im.crop(tuple(round(v)for v in[e[0]-d,e[1]-d,e[0]+d,e[1]+d])).resize((192,192),Image.Resampling.LANCZOS);bg=Image.new('RGBA',crop.size,'#203345');bg.alpha_composite(crop);return bg
cv=Image.new('RGB',(1680,690),'#162534');dr=ImageDraw.Draw(cv);left=head(canon,eye,cp['reference']);atlas=Image.open(m['source']).convert('RGBA')
for i in range(9):
 if i==0:im=Image.open(probe).convert('RGBA');e=rows[0]['q']['face']['eye'];u=unit;label='own unused upright'
 else:
  f=m['frames'][15+i];x,y,w,h=f['rect'];im=atlas.crop((x,y,x+w,y+h));e=frameRows[i-1]['eye'];u=frameRows[i-1]['reference'];label=f'slam{i-1}'
 x=i%4*420;y=i//4*230;cv.paste(left,(x+3,y+30));cv.paste(head(im,e,u),(x+211,y+30));dr.text((x+3,y+5),f'canonical / {label} ownraw physical density',fill='white')
cv.save(B/'v137-bane-noel-head-pairs.png');report=dict(approved=False,packedSha256=m['sha256'],sourceRawSha256=rows[1]['rawSha256'],unit=unit,existingRawUnit=oldUnit,unitRule='Each source uses only its own unused upright; one unit shared by all its new poses; never fit a crouch to standing height.',head=out,contacts=rows);(B/'v137-bane-noel-slam-audit.json').write_text(json.dumps(report,indent=2)+'\n');print('newunit',unit,'oldunit',oldUnit,'heads',[(r['bank'],r['frame'],r['scale'],r['score'],r['needsReview'])for r in out['rows']]);print('hands',[(r['index'],r.get('handSole'),r['sole'])for r in rows])
