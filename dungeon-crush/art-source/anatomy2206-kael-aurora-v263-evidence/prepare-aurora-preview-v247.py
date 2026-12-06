from pathlib import Path
from PIL import Image
import json,hashlib,copy,shutil,os,statistics
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');P=Path('/dev/shm/dungeon-crush-2206/previews/aurora-v247');cfg=json.load(open(B/'v246-private-banks.json'));audit=json.load(open(B/'v244-full-source-audit.json'));ID='kael-aurora';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert not P.exists()
def cp(s,d):
 if Path(s).suffix.lower()in{'.png','.webp','.jpg','.jpeg','.ogg','.wav','.mp3','.zip','.webm','.onnx','.task'}:Path(d).symlink_to(Path(s).absolute());return d
 return shutil.copy2(s,d)
shutil.copytree(R,P,copy_function=cp,symlinks=True,ignore=shutil.ignore_patterns('build','.gradle','__pycache__','node_modules'));(P/'CANDIDATE-NOT-APPROVED.json').write_text(json.dumps(dict(approved=False,look=ID,scope='Source-bound V223 candidate only; no production changes or release approval.')))
def read(f):return json.load(open(P/f))
def write(f,x):(P/f).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
for probe in (P/'art-source/anatomy2206-calibration-probes').glob('*.png'):
 if probe.is_symlink():
  original=probe.resolve();probe.unlink();shutil.copyfile(original,probe)
manifest=read('generated-art-sources.json');entries={q.get('id'):q for q in manifest['assets']};newEntries={};models=cfg['models'];allraw={};unit=audit['models'];review=read('art-source/anatomy2206-review.json');oldLook=copy.deepcopy(review['looks'][ID]);banks=copy.deepcopy(cfg['banks']);points=copy.deepcopy(audit['banks']);boots=read('art-source/anatomy2206-boot-regions.json');overrides=read('art-source/anatomy2206-density-overrides.json');overrides[ID]={};cal=[]
for kind,m in models.items():
 key=ID+'-'+kind;e=copy.deepcopy(entries[key]);source=P/f'art-source/anatomy2206/{key}.png';source.unlink(missing_ok=True);shutil.copyfile(m['source'],source);dest=P/'app/src/main/assets'/e['file'];dest.unlink(missing_ok=True);im=Image.open(source).convert('RGBA');im.save(dest,'WEBP',lossless=True,method=4,exact=True);assert Image.open(dest).convert('RGBA').tobytes()==im.tobytes()
 e.update(originalFile=str(source.relative_to(P)),originalOutput=source.name,originalSha256=sha(source),sha256=sha(dest),width=im.width,height=im.height,columns=m['columns'],rows=m['rows'],frames=len(m['frames']),cells=[q['rect']for q in m['frames']],encoding='lossless WebP; source-native whole-body RGBA, no anatomy fitting',rawGeneratorSources=[dict(file=Path(z['rawPath']).name,sha256=z['rawSha256'],uniformResolutionScale=z.get('uniformResolutionScale',1),mattePolicy=z.get('mattePolicy','legacy-alpha-85-230'))for z in m['models']]);newEntries[key]=e
 for raw in m['models']:allraw[raw['rawSha256']]=raw
for name,rows in points.items():
 kind='locomotion'if name in['walk','run']else'movement'if name in['reaction','jump','dash']else'combat';m=models[kind];ann=json.load(open(B/f'annotations-v4/{m["id"]}.json'))['frames'];bank=banks[name];bank['src']=newEntries[ID+'-'+kind]['file'];bank['rootRegistrationVersion']=4
 for q,r in zip(rows,bank['frames']):
  original=ann[q['sourceFrame']];q.update({k:copy.deepcopy(original.get(k))for k in['pose','hip','feet','needsGroundReview','needsFaceReview']});q['reference']=round(q['reference'],6);r[-1]=q['reference'];q['feet']=q.get('feet')or[]
  # Never import false prone ear/face labels; current audit explicitly keeps these unknown.
  if name=='reaction'and q['frame']==7:q.update(eye=None,face=None)
  f=m['frames'][q['sourceFrame']];x,y,w,h=f['rect'];im=Image.open(m['source']).convert('RGBA').crop((x,y,x+w,y+h));proof=copy.deepcopy(q.get('proposedBootProof')or q.get('proof'));assert proof and proof['sourceCellPixelSha256']==hashlib.sha256(im.tobytes()).hexdigest();proof.update(reviewed=True,sole=q['sole'],rawIndex=q['rawIndex']);br=boots['sources'].setdefault(q['rawSha256'],dict(id=ID,bank=name,frames={}));br['frames'][str(q['rawIndex'])]=proof
 bank['reference']=bank['frames'][0][-1]
 for raw in {q['rawSha256']for q in rows}:
  u=unit[raw];ref=round(u['reference'],6);model=allraw[raw];active=next(q for q in rows if q['rawSha256']==raw);idx=u.get('guardSourceFrame',u.get('guardRawIndex'));contact=next((c for c in audit['sourceContacts']if c['rows'][0]['rawSha256']==raw),None);guards=[q for q in contact['rows']if q['rawIndex']in model['standingProbeIndices']]if contact else[q for q in rows if q['frame']in[0,7]];guard=next(q for q in guards if q['rawIndex']==idx);probe=next(p for p in model['probes']if p['index']==idx);pi=Image.open(probe['path']).convert('RGBA');digest=hashlib.sha256(pi.tobytes()).hexdigest();file=f'art-source/anatomy2206-calibration-probes/kael-aurora-v247-{raw[:12]}-{idx}.png';dest=P/file;dest.unlink(missing_ok=True);shutil.copyfile(probe['path'],dest)
  # Native probe crops and active/source annotation coordinates use the same extraction padding.
  f=next((f for f in m['frames']if f['rawSha256']==raw and f['rawIndex']==idx),None)
  if f:
   x,y,w,h=f['rect'];assert Image.open(m['source']).convert('RGBA').crop((x,y,x+w,y+h)).tobytes()==pi.tobytes()
  bp=dict(reviewed=True,sourceCellPixelSha256=digest,width=pi.width,height=pi.height,rawIndex=idx,bootRegions=[[0,max(0,pi.height-85),pi.width,pi.height]],sole=guard['sole']);boots['sources'].setdefault(raw,dict(id=ID,bank=name,frames={}))['frames'][str(idx)]=bp
  probes=[dict(index=g['rawIndex'],eye=g['eye'],sole=g['sole'],hip=g.get('hip'),span=g['sole']-g['eye'][1],faceUnit=g['face']['unit'],needsGroundReview=g.get('needsGroundReview',False))for g in guards]
  review['models'][raw]=dict(reference=ref,nativeEyeHeight=guard['sole']-guard['eye'][1],probes=probes,rawFile=Path(model['rawPath']).name,kind=model['kind'],standingProbeIndices=model['standingProbeIndices'])
  ev=dict(file=file,sha256=sha(dest),rawSha256=raw,rawIndex=idx,sourceCellPixelSha256=digest,eye=guard['eye'],sole=guard['sole']);overrides[ID].setdefault(name,{})[raw]=dict(reviewed=True,reference=ref,standingReferenceEvidence=ev,reason='Highest face confidence upright guard chosen before head-size diagnostics; source-native uniform density for the whole raw. Independent skull gate retained.')
  cal.append(dict(bank=name,rawSha256=raw,originalReference=ref,reference=ref,factor=1,retainedPhysicalReference=False,densityPolicy='reviewed-standing-source-reference',sourceUniformResolutionScale=1,facePixelScaleDiagnostic=None,standingPhysicalHeight=name.startswith('combo')or name=='cast',samples=0,medianCorrelation=None,requiresVisualReview=True,method='Highest-confidence actual upright source guard before independent head diagnostics; no per-frame scaling.'))
review['looks'][ID]=dict(cls=0,heightCm=185,banks=points,clipCalibration=cal);write('art-source/anatomy2206-review.json',review);write('art-source/anatomy2206-boot-regions.json',boots);write('art-source/anatomy2206-density-overrides.json',overrides)
pf=P/'app/src/main/assets/premium-art-data.js';s=pf.read_text();a=s.index('window.DungeonPremiumArtData=')+len('window.DungeonPremiumArtData=');data,n=json.JSONDecoder().raw_decode(s[a:]);data['costumes'][ID]['banks']=banks;pf.write_text(s[:a]+json.dumps(data,separators=(',',':'))+s[a+n:])
manifest['assets']=[newEntries.get(q.get('id'),q)for q in manifest['assets']];write('generated-art-sources.json',manifest)
for f in['premium-art-sources.json','art-source/anatomy2206/atlas-provenance.json']:
 v=read(f);v['assets']=[newEntries.get(q.get('id'),q)for q in v['assets']];write(f,v)
# Keep all other look data byte-for-byte equivalent in every selected metadata table.
v=read('art-source/anatomy2206-head-calibration.json');v['looks']=[dict(id=ID,calibration=cal)if q['id']==ID else q for q in v['looks']];write('art-source/anatomy2206-head-calibration.json',v)
# Store new root semantics explicitly; authored occluded estimates are never named internal pelvis measurements.
v=read('art-source/anatomy2206-root-registration.json');v['banks']=[q for q in v['banks']if q['id']!=ID]
for name,bank in banks.items():
 rows=points[name];projected=[dict(frame=i,eyeX=(q['eye'][0]-r[-3])*260/r[-1],eyeY=(q['eye'][1]-r[-2])*260/r[-1],supportY=(q['sole']-r[-2])*260/r[-1])for i,(q,r)in enumerate(zip(rows,bank['frames']))if q.get('eye')]
 extra=dict(contactHeightDifference=abs(projected[0]['supportY']-projected[4]['supportY']),eyeVerticalRange=max(q['eyeY']for q in projected)-min(q['eyeY']for q in projected),points=projected)if name in['walk','run']else dict(method='Source-front waist axis with one clip translation; three explicitly authored occluded estimates, no measured internal pelvis claim; unchanged fixed source density.',roots=[q for q in cfg['waistRootProposals']if q['bank']==name])
 v['banks'].append(dict(id=ID,bank=name,**extra))
write('art-source/anatomy2206-root-registration.json',v)
# Shared review updater prefix only; enemy/NPC/selection registries remain untouched.
s=(B/'update-reviews.py').read_text().split('# Keep the existing enemy')[0].replace("R=Path('/workspace/work/CatHome/dungeon-crush')",f'R=Path({str(P)!r})');exec(compile(s,'<scoped-review-prefix>','exec'),{})
for f,key in [('art-source/premium-body-calibration.json','costumes'),('locomotion-review.json','looks')]:
 old=json.load(open(R/f));new=read(f)
 if key=='costumes':old[key][ID]=new[key][ID]
 else:old[key]=[next(z for z in new[key]if z['id']==ID)if q['id']==ID else q for q in old[key]]
 write(f,old)
print('Prepared V247 isolated preview; 64poses, uniform 11 native sources, explicit waist/occlusion semantics. Production unchanged.',P)
