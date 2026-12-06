from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,sys,importlib.util,copy,concurrent.futures
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v244-aurora-full');D.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(R/'tools'));from anatomy_boot_pixels import select_boot
items=json.load(open(B/'v243-selected-models.json'));models={};contacts=[];pts={};ratio=json.load(open(R/'art-source/anatomy2206-review.json'))['commonEyeRatio'];evidence=[]
for item in items:
 name=item['name'];m=item['model'];a=json.load(open(B/f'annotations-v4/{item["id"]}.json'));im=Image.open(m['source']).convert('RGBA');rows=[]
 for f,q in zip(m['frames'],a['frames']):
  x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));proof=dict(reviewed=False,width=w,height=h,rawIndex=f['rawIndex'],bootRegions=[[0,max(0,h-85),w,h]],sourceCellPixelSha256=hashlib.sha256(z.tobytes()).hexdigest());
  if name=='reaction' and f['index']==7:
   proof.update(reviewed=True,bootRegions=[[0,95,140,h]],semanticReview='Viewed exact native prone7 and marked boot region: golden boots at left, sword hilt outside. Original broad bottom proposal chose hilt row174; actual opaque boot sole row169. Eyes not visible; automatic detector ear candidate retained but never adopted as eyes.')
  sole,xx,_=select_boot(z.tobytes(),w,h,dict(proof,reviewed=True));row=dict(frame=f['index'],sourceFrame=f['index'],rawSha256=f['rawSha256'],rawIndex=f['rawIndex'],eye=q['face']['eye']if q['face']else None,face=q['face'],hip=q['hip'],pose=q['pose'],sole=sole,proposedBootProof=proof,needsGroundReview=q['needsGroundReview'],needsFaceReview=q['needsFaceReview'])
  if name=='reaction'and f['index']==7:
   row.update(eye=None,face=None,needsFaceReview=True,detectorFaceCandidateRetainedForReview=q['face'],occludedEyesProposed=True,semanticHeadNote='Nativepronebodyshowsback/side of silverhead and ear, no actual visible eyes. Automaticfacecandidate mustnot be used as eyes. Sourcebound occlusion proof pending close pixel review.')
  rows.append(row)
 guards=[rows[i]for i in item['part']['standingProbeIndices']];g=max(guards,key=lambda q:q['face']['confidence']);ref=(g['sole']-g['eye'][1])/ratio;raw=g['rawSha256'];models[raw]=dict(reference=ref,guardSourceFrame=g['sourceFrame'],guardEye=g['eye'],guardSole=g['sole'],guardConfidence=g['face']['confidence'],selectionRule='HighestYuNetconfidence actual unused uprightguard or idleguard BEFOREheadmetrics; onefixedphysicalunit for whole rawsource.',guardCandidates=[dict(index=v['frame'],eye=v['eye'],sole=v['sole'],faceConfidence=v['face']['confidence'])for v in guards])
 for q in rows:q['reference']=ref;pts[(q['rawSha256'],q['rawIndex'])]=q
 contacts.append(dict(name=name,id=item['id'],rows=rows,reference=ref,guard=g['frame']))
 cv=Image.new('RGB',(1600,360),'#203345');dr=ImageDraw.Draw(cv)
 for i,(f,q)in enumerate(zip(m['frames'],rows)):
  x,y,w,h=f['rect'];z=im.crop((x,y+h-90,x+w,y+h));xx=i%4*400;yy=i//4*180;cv.paste(z,(xx,yy+30),z);dr.text((xx+3,yy+3),f'{name}/{i}: ground{q["sole"]}',fill='white');dr.line((xx,yy+30+q['sole']-(h-90),xx+w-1,yy+30+q['sole']-(h-90)),fill='lime')
 cv.save(D/f'{name}-ground.png')
full=json.load(open(B/'v243-full-models.json'))['models'];banks={}
for kind,definitions in [('movement',[('reaction',range(8,16)),('jump',range(16,20)),('dash',range(20,24))]),('locomotion',[('walk',range(8)),('run',range(8,16))])]:
 for name,indices in definitions:
  arr=[]
  for i in indices:
   f=full[kind]['frames'][i];q=copy.deepcopy(pts[(f['rawSha256'],f['rawIndex'])]);q.update(sourceFrame=i,frame=len(arr));arr.append(q)
  banks[name]=arr
old=json.load(open(B/'v171-aurora-source-audit.json'));models.update(old['physicalModels'])
for i,n in enumerate(['combo0','combo1','combo2','cast']):banks[n]=copy.deepcopy(old['contacts'][i*8:i*8+8])
spec=importlib.util.spec_from_file_location('core',R/'tools/audit-head-core.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core);core.O=D/'head-core';core.O.mkdir(exist_ok=True);ids=[]
for mode in['full-new-neutral','old-canonical']:
 id='qa-aurora244-'+mode;ids.append(id)
 for kind,m in full.items():core.M[id+'-'+kind]=dict(originalFile=m['source'],originalSha256=m['sha256'],cells=[f['rect']for f in m['frames']])
 bb=copy.deepcopy(banks)
 if mode=='old-canonical':
  core.M[id+'-movement']=core.M['kael-aurora-movement']
  # Separate old-neutral-only look keeps reaction in its real image; othermovementstates audited in newneutral record.
  bb={k:v for k,v in bb.items()if k not in['jump','dash']};bb['reaction']=[core.V['looks']['kael-aurora']['banks']['reaction'][0]]
 core.V['looks'][id]=dict(banks=bb)
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:audits=list(pool.map(core.check,ids))
def head(z,eye,ref):
 rr=36*ref/260;c=z.crop(tuple(round(v)for v in[eye[0]-rr,eye[1]-rr,eye[0]+rr,eye[1]+rr])).resize((192,192),Image.Resampling.LANCZOS);b=Image.new('RGBA',c.size,'#203345');b.alpha_composite(c);return b.convert('RGB')
mi=Image.open(full['movement']['source']).convert('RGBA');n=banks['reaction'][0];f=full['movement']['frames'][8];x,y,w,h=f['rect'];base=head(mi.crop((x,y,x+w,y+h)),n['eye'],n['reference'])
for bank,rows in banks.items():
 kind='movement'if bank in['reaction','jump','dash']else'locomotion'if bank in['walk','run']else'combat';m=full[kind];im=Image.open(m['source']).convert('RGBA');cv=Image.new('RGB',(1680,460),'#14202c');dr=ImageDraw.Draw(cv)
 for i,q in enumerate(rows):
  xx=i%4*420;yy=i//4*230;cv.paste(base,(xx+4,yy+35))
  if q['eye']:
   f=m['frames'][q['sourceFrame']];x,y,w,h=f['rect'];z=head(im.crop((x,y,x+w,y+h)),q['eye'],q['reference']);cv.paste(z,(xx+212,yy+35))
  hr=next(v for v in audits[0]['rows']if v['bank']==bank and v['frame']==i);dr.text((xx+4,yy+3),f'newidle / {bank}:{i} core{hr["scale"]} NCC{hr["score"]}',fill='white');dr.text((xx+4,yy+18),'EXACT physicalsource units / eyesunknown kept',fill='orange')
 cv.save(D/f'{bank}-head-pairs.png')
report=dict(approved=False,productionIntegrated=False,scope='All64KaelAurora active poses plus16sourceguardiants. Nativeunit/head/contact diagnostic; no anatomy acceptance or render/state/native approval. Originalcanonical additionalcheck keeps real originalneutral and48combat/gaitposes; jump/dash/reaction fullyaudited with currentneutral.',models=models,sourceContacts=contacts,banks=banks,headAudits=audits,fullModelFile=str(B/'v243-full-models.json'));(B/'v244-full-source-audit.json').write_text(json.dumps(report,indent=2)+'\n');print('HIGHCONFIDENCE SIZE FAILS',[(q['bank'],q['frame'],q['scale'],q['score'])for q in audits[0]['rows']if q['score']>=.75 and(q['scale']is None or not .9<=q['scale']<=1.1)]);print('GUARDS',[(q['name'],q['guard'],q['reference'])for q in contacts]);print('FLAGS',[(r['id'],sum(q['needsReview']for q in r['rows']))for r in audits])
