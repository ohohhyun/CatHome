from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,sys,importlib.util,concurrent.futures,copy
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v171-aurora-combat');sys.path.insert(0,str(R/'tools'));from anatomy_boot_pixels import select_boot
m=json.load(open(B/'packed-v4/qa-kael-aurora-combat-v171.json'));a=json.load(open(B/'annotations-v4/qa-kael-aurora-combat-v171.json'));assert m['sha256']==a['sourceSha256'];im=Image.open(m['source']).convert('RGBA');rows=[];V=json.load(open(R/'art-source/anatomy2206-review.json'));models={}
for f,q in zip(m['frames'],a['frames']):
 x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));proof=dict(reviewed=False,width=w,height=h,bootRegions=[[0,h-75,w,h]],rawIndex=f['rawIndex'],sourceCellPixelSha256=hashlib.sha256(z.tobytes()).hexdigest());sole,xx,_=select_boot(z.tobytes(),w,h,dict(proof,reviewed=True));rows.append(dict(frame=f['index']%8,sourceFrame=f['index'],rawSha256=f['rawSha256'],rawIndex=f['rawIndex'],sole=sole,eye=q['face']['eye'],face=q['face'],proof=proof))
for raw in {q['rawSha256']for q in rows}:
 guard=max((q for q in rows if q['rawSha256']==raw and q['frame']in[0,7]),key=lambda q:q['face']['confidence']);ref=(guard['sole']-guard['eye'][1])/V['commonEyeRatio'];models[raw]=dict(reference=ref,guardFrame=guard['sourceFrame'],guardRawIndex=guard['rawIndex'],guardConfidence=guard['face']['confidence'],guardEye=guard['eye'],guardSole=guard['sole'],selectionRule='HighestYuNet confidence actual upright endpoint0/7 before diagnostic, one unit for all8 poses, no anatomical fitting.')
for q in rows:q['reference']=models[q['rawSha256']]['reference']
for bank in range(4):
 cv=Image.new('RGB',(1600,360),'#203345');dr=ImageDraw.Draw(cv)
 for i in range(8):
  f=m['frames'][bank*8+i];row=rows[bank*8+i];x,y,w,h=f['rect'];z=im.crop((x,y+h-90,x+w,y+h));xx=i%4*400;yy=i//4*180;cv.paste(z,(xx,yy+30),z);dr.text((xx+3,yy+3),f'{bank}/{i}: sole{row["sole"]}',fill='white');dr.line((xx,yy+30+row['sole']-(h-90),xx+w-1,yy+30+row['sole']-(h-90)),fill='lime')
 cv.save(D/f'boots{bank}-native.png')
spec=importlib.util.spec_from_file_location('core',R/'tools/audit-head-core.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core);core.O=D/'head-core';core.O.mkdir(exist_ok=True);mm=dict(originalFile=m['source'],originalSha256=m['sha256'],cells=[f['rect']for f in m['frames']]);oldNeutral=core.V['looks']['kael-aurora']['banks']['reaction'][0];newNeutral=copy.deepcopy(rows[0]);banks={n:rows[j*8:j*8+8]for j,n in enumerate(['combo0','combo1','combo2','cast'])};ids=[]
for mode,neutral in [('old-canonical',oldNeutral),('new-source-continuity',newNeutral)]:
 id='qa-kael-aurora171-'+mode;ids.append(id)
 for kind in['movement','locomotion']:core.M[id+'-'+kind]=core.M['kael-aurora-movement']if mode=='old-canonical'else mm
 core.M[id+'-combat']=mm;core.V['looks'][id]=dict(banks=dict(reaction=[neutral],**banks))
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:audits=list(pool.map(core.check,ids))
def head(z,eye,ref):
 rr=36*ref/260;c=z.crop(tuple(round(v)for v in[eye[0]-rr,eye[1]-rr,eye[0]+rr,eye[1]+rr])).resize((192,192),Image.Resampling.LANCZOS);b=Image.new('RGBA',c.size,'#203345');b.alpha_composite(c);return b.convert('RGB')
f=m['frames'][0];x,y,w,h=f['rect'];base=head(im.crop((x,y,x+w,y+h)),rows[0]['eye'],rows[0]['reference'])
for bank in range(4):
 cv=Image.new('RGB',(1680,460),'#14202c');dr=ImageDraw.Draw(cv)
 for i in range(8):
  f=m['frames'][bank*8+i];row=rows[bank*8+i];x,y,w,h=f['rect'];z=head(im.crop((x,y,x+w,y+h)),row['eye'],row['reference']);xx=i%4*420;yy=i//4*230;cv.paste(base,(xx+4,yy+35));cv.paste(z,(xx+212,yy+35));r=audits[1]['rows'][1+bank*8+i];dr.text((xx+4,yy+3),f'newneutral / {bank}:{i} core{r["scale"]} NCC{r["score"]}',fill='white');dr.text((xx+4,yy+18),'FIXED4physicalsource units / no fit',fill='orange')
 cv.save(D/f'head-pairs{bank}.png')
report=dict(approved=False,productionIntegrated=False,scope='32 private source candidates only. Original canonical diagnostic retained; new-reference continuity is additional diagnostic, never replaces old baseline. Native material edges/otherstates/actualoutfit/runtime/native/fullgame approval pending.',packedSha256=m['sha256'],physicalModels=models,contacts=rows,headAudits=audits)
(B/'v171-aurora-source-audit.json').write_text(json.dumps(report,indent=2)+'\n');print('Units',models);print('HighConfidence new-reference mismatches',[(q['bank'],q['frame'],q['scale'],q['score'])for q in audits[1]['rows']if q['score']>=.75 and(q['scale']is None or not .9<=q['scale']<=1.1)])
# Private intercepted PAID banks, exact product renderer/functions; real production file untouched.
s=(R/'app/src/main/assets/premium-art-data.js').read_text();start=s.index('window.DungeonPremiumArtData=')+len('window.DungeonPremiumArtData=');data,n=json.JSONDecoder().raw_decode(s[start:]);banks=data['costumes']['kael-aurora']['banks']
for bi,name in enumerate(['combo0','combo1','combo2','cast']):
 frames=[];bounds=[]
 for f,q in zip(m['frames'][bi*8:bi*8+8],rows[bi*8:bi*8+8]):
  x,y,w,h=f['rect'];model=next(v for v in m['models']if v['rawSha256']==f['rawSha256']);cellWidth=Image.open(model['rawPath']).width/model['columns'];root=f['nominalOrigin'][0]+cellWidth/2-f['nativeBBox'][0]+10;frames.append([x,y,w,h,root,q['sole'],q['reference']]);bounds.append(f['bounds'])
 banks[name]=dict(banks[name],src='art/__private-aurora-v171.png',frames=frames,reference=frames[0][6],bounds=bounds,soles=[q[5]for q in frames],bodyScale=1)
patched=s[:start]+json.dumps(data,separators=(',',':'))+s[start+n:];(B/'v171-private-premium.js').write_text(patched);(B/'v171-private-banks.json').write_text(json.dumps(dict(packedSource=m['source'],packedSha256=m['sha256'],productionPremiumSha256=hashlib.sha256(s.encode()).hexdigest(),patchedSha256=hashlib.sha256(patched.encode()).hexdigest(),banks={k:banks[k]for k in['combo0','combo1','combo2','cast']},scope='Only intercepted QA response modifies4banks of KaelAurora; no actual production mutation or anatomy approval.'),indent=2)+'\n')
