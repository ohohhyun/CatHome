"""Integrate approved native-pixel atlases. No anatomy warp or per-frame scaling."""
from pathlib import Path
from PIL import Image
import json, hashlib, statistics, math, shutil, re, os, argparse, copy, tempfile, errno
B=Path('/workspace/work/polish2206'); R=Path('/workspace/work/CatHome/dungeon-crush'); A=R/'app/src/main/assets'
ROLES=['kael','rin','bane','sera','aria','elian']; CM=[185,170,200,165,160,190]; EYE=349/418.681
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
parser=argparse.ArgumentParser(description='Integrate only explicitly reviewed new source parts; other runtime assets and look data remain intact.')
parser.add_argument('--looks',nargs='+',required=True)
parser.add_argument('--approvals',type=Path,required=True)
parser.add_argument('--dry-run',action='store_true')
parser.add_argument('--preview-root',type=Path,help='Disposable candidate preview under /dev/shm; never approves production sources.')
args=parser.parse_args();selected=set(args.looks)
candidatePreview=args.preview_root is not None
if candidatePreview:
    preview=args.preview_root.resolve()
    if not preview.is_relative_to(Path('/dev/shm/dungeon-crush-2206/previews')) or preview==Path('/dev/shm/dungeon-crush-2206/previews'):
        raise SystemExit('Candidate preview must be a separate child under /dev/shm/dungeon-crush-2206/previews')
    assert preview.is_dir() and (preview/'CANDIDATE-NOT-APPROVED.json').is_file()
    R=preview;A=R/'app/src/main/assets'
def atomic_source(source,final):
    source=Path(source).resolve()
    if final.exists() and not final.is_symlink() and os.path.samefile(source,final):return
    fd,name=tempfile.mkstemp(prefix='.'+final.name+'.',dir=final.parent);os.close(fd);os.unlink(name)
    try:
        try:os.link(source,name)
        except OSError as e:
            if e.errno!=errno.EXDEV:raise
            shutil.copyfile(source,name)
        os.replace(name,final)
    finally:
        if os.path.lexists(name):os.unlink(name)
def atomic_webp(image,dest):
    fd,name=tempfile.mkstemp(prefix='.'+dest.name+'.',suffix='.webp',dir=dest.parent);os.close(fd)
    try:
        image.save(name,'WEBP',lossless=True,method=4,exact=True);os.replace(name,dest)
    finally:
        if os.path.lexists(name):os.unlink(name)
priorReview=read(R/'art-source/anatomy2206-review.json');priorProvenance=read(R/'art-source/anatomy2206/atlas-provenance.json')
assert selected and selected<=set(priorReview['looks']),selected
allModels={x['id']:x for x in read(B/'packed-v4-report.json')};assert len(allModels)==109
expected={look+'-'+kind for look in selected for kind in ['movement','combat','locomotion']};M={key:allModels[key]for key in expected}
assert len(M)==3*len(selected)
assert not [(key,m['requiresReview'])for key,m in M.items()if m['requiresReview']]
ANN={k:read(B/'annotations-v4'/f'{k}.json')for k in M}
for key,m in M.items():
    if sha(Path(m['source']))!=m['sha256'] or ANN[key]['sourceSha256']!=m['sha256'] or len(ANN[key]['frames'])!=len(m['frames']):
        raise SystemExit('Integration BLOCKED before any writes: stale atlas or pose annotations for '+key)
    for model in m['models']:
        if sha(Path(model['rawPath']))!=model['rawSha256']:
            raise SystemExit('Integration BLOCKED before any writes: changed generator source for '+key)
        for probe in model['probes']:
            probeAnn=read(B/'annotations-v4'/('probe-'+Path(probe['path']).stem+'.json'))
            if probeAnn['sourceSha256']!=sha(Path(probe['path'])):
                raise SystemExit('Integration BLOCKED before any writes: stale source probe for '+key)
currentManifest=read(R/'generated-art-sources.json');currentEntries={q.get('id'):q for q in currentManifest['assets']};approvals=read(args.approvals).get('assets',{});missing=[]
for key,m in M.items():
    if m['sha256']==currentEntries[key]['originalSha256']:
        continue
    approval=approvals.get(key,{})
    newRaw={q['rawSha256']for q in m['models']}-{q['sha256']for q in currentEntries[key].get('rawGeneratorSources',[])}
    annotations=B/'annotations-v4'/f'{key}.json'
    probeHashes={Path(p['path']).stem:sha(B/'annotations-v4'/('probe-'+Path(p['path']).stem+'.json'))for model in m['models']for p in model['probes']}
    valid=approval.get('approvedNewParts')is True and approval.get('packedSha256')==m['sha256'] and approval.get('annotationsSha256')==sha(annotations) and approval.get('probeAnnotationsSha256')==probeHashes and newRaw<=set(approval.get('reviewedNewRawSha256',[])) and all(approval.get(field)for field in ['anatomyReview','weaponIdentityReview','matteEdgeReview','reviewedAllFramesOfNewSources'])
    if not valid:missing.append(key)
if missing and not candidatePreview:
    raise SystemExit('Integration BLOCKED before any writes: explicit pixel/anatomy/weapon/matte review is missing for '+', '.join(sorted(missing)))
if args.dry_run:
    print('Dry-run: selected source approvals valid; no files written:',', '.join(sorted(selected)))
    raise SystemExit(0)
PROBES={}; models=copy.deepcopy(priorReview['models']); seenRaw=set(); registry={}; issues=[]
for k,m in M.items():
 for model in m['models']:
  key=model['rawSha256']
  if key in seenRaw:continue
  seenRaw.add(key)
  probes=[]
  for p in model['probes']:
   q=read(B/'annotations-v4'/('probe-'+Path(p['path']).stem+'.json'))
   if q.get('face') and q.get('eyeSpan',0)>50:
    probes.append(dict(index=p['index'],eye=q['face']['eye'],sole=q['sole'],hip=q.get('hip'),span=q['eyeSpan'],faceUnit=q['face']['unit'],needsGroundReview=q['needsGroundReview']))
  assert probes,(k,'missing calibration probes')
  span=probes[0]['span']if model['kind']=='movement'else statistics.median(q['span']for q in probes)
  models[key]=dict(reference=round(span/EYE,6),nativeEyeHeight=span,probes=probes,rawFile=Path(model['rawPath']).name,kind=model['kind'],standingProbeIndices=model.get('standingProbeIndices'))
for k,m in M.items():
 if m['kind']=='npc':continue
 source=Path(m['source']);final=R/'art-source/anatomy2206'/source.name;final.parent.mkdir(parents=True,exist_ok=True);atomic_source(source,final)
 if m['kind']=='locomotion':dest=A/'art/locomotion2203'/source.with_suffix('.webp').name.replace('-locomotion.webp','.webp')
 elif m['basic']:dest=A/'art/anatomy2206'/source.with_suffix('.webp').name
 else:dest=A/'art/premium'/source.with_suffix('.webp').name
 dest.parent.mkdir(parents=True,exist_ok=True);im=Image.open(source).convert('RGBA');
 if not dest.exists():atomic_webp(im,dest)
 elif Image.open(dest).convert('RGBA').tobytes()!=im.tobytes():atomic_webp(im,dest)
 assert Image.open(dest).convert('RGBA').tobytes()==im.tobytes()
 registry[k]=dict(id=k,file=str(dest.relative_to(A)),width=im.width,height=im.height,columns=m['columns'],rows=m['rows'],frames=len(m['frames']),cells=[f['rect']for f in m['frames']],sha256=sha(dest),originalFile=str(final.relative_to(R)),originalOutput=final.name,originalSha256=sha(final),tool='OpenAI image_gen',opaqueRgbPSNR=99,encoding='lossless WebP; exact approved authoring RGBA',packaged=True,rawGeneratorSources=[dict(file=Path(z['rawPath']).name,sha256=z['rawSha256'],uniformResolutionScale=z.get('uniformResolutionScale',1),mattePolicy=z.get('mattePolicy','legacy-alpha-85-230'))for z in m['models']])
def bank(key,indices,basic=False,name=''):
 m=M[key];ann=ANN[key]['frames'];frames=[];bounds=[];references=[];soles=[];landmarks=[]
 for i in indices:
  f=m['frames'][i];q=ann[i];x,y,w,h=f['rect'];ref=models[f['rawSha256']]['reference'];sole=q['sole'];bounds.append(f['bounds'])
  # The foot ROI excludes weapons and trailing capes. Pose-free cases stay flagged for manual review.
  hip=q.get('hip');pivotX=hip[0]if hip else(q['face']['eye'][0]if q.get('face')else w/2)
  pivotY=sole
  if name=='run':pivotY+=ref*[0,.025,.06,.025,0,.025,.06,.025][indices.index(i)]
  if name=='jump':
   model=models[f['rawSha256']];hips=[p['sole']-p['hip'][1]for p in model['probes']if p['hip']];leg=statistics.median(hips)if hips else ref*.48
   if hip:
    phase=indices.index(i)/max(1,len(indices)-1);t=math.sin(phase*math.pi)**2;pivotY=sole*(1-t)+(hip[1]+leg)*t
  r=[x,y,w,h,round(pivotX,4),round(pivotY,4),ref];frames.append([0]+r if basic else r);soles.append(sole);references.append(ref)
  landmarks.append(dict(frame=len(frames)-1,sourceFrame=i,rawIndex=f['rawIndex'],rawSha256=f['rawSha256'],eye=q.get('face',{}).get('eye')if q.get('face')else None,face=q.get('face'),pose=q.get('pose'),sole=sole,reference=ref,hip=hip,semanticHeadRegionReview=q.get('semanticHeadRegionReview'),pelvisPixelReview=q.get('pelvisPixelReview'),groundPixelReview=q.get('groundPixelReview'),feet=q['feet'],needsGroundReview=q['needsGroundReview'],needsFaceReview=q['needsFaceReview']))
 out=dict(frames=frames,reference=references[0],bounds=bounds,facing=1,bodyScale=1,fullBody=True,anatomyVersion=2,authoredPivots=[[r[-3],r[-2]]for r in frames])
 if basic:out['sources']=[registry[key]['file']]
 else:out['src']=registry[key]['file']
 if name in ['walk','run']:
  out.update(authoredPivots=[[r[-3],r[-2]]for r in frames],runTimes=[i/8 for i in range(8)],contactFrames=[0,4],alternateFeet=True,soles=soles,cycles=1,stride=260*(.68 if name=='walk'else 1))
 if name=='dash':out['stops']=[.12,.48,.82,1]
 return out,landmarks
actorfile=A/'actors.js';text=actorfile.read_text();start=text.index('const DATA=')+len('const DATA=');D,consumed=json.JSONDecoder().raw_decode(text[start:]);premiumfile=A/'premium-art-data.js';ps=premiumfile.read_text();prefix,payload=ps.split('window.DungeonPremiumArtData=',1);P=json.loads(payload.strip().removesuffix(';'))
review=copy.deepcopy(priorReview);review.update(version='2.20.6',method='Reviewed new native source parts integrated selectively; whole figures, source-pixel landmarks and explicit upright physical density; no facial fitting or per-frame anatomical scaling.',heightCm=dict(zip(ROLES,CM)),commonEyeRatio=EYE,models=models)
for cls,role in enumerate(ROLES):
 for theme in ['', '-noel','-ember','-lunar','-aurora','-abyss']:
  id=role+theme
  if id not in selected:continue
  basic=not bool(theme);clips={};points={};move=id+'-movement';combat=id+'-combat';loc=id+'-locomotion'
  plan=dict(walk=(loc,list(range(8))),run=(loc,list(range(8,16))),reaction=(move,list(range(8,16))),jump=(move,list(range(16,24 if basic else 20))),dash=(move,[24,26,29,31]if basic else list(range(20,24))))
  plan.update({name:(combat,list(range(i*8,i*8+8)))for i,name in enumerate(['combo0','combo1','combo2','cast'])})
  for name,(source,indices)in plan.items():clips[name],points[name]=bank(source,indices,basic,name)
  if basic:D['heroes'][cls]=dict(id=role,**clips)
  else:P['costumes'][id].update(banks=clips,complete=True)
  review['looks'][id]=dict(cls=cls,heightCm=CM[cls],banks=points)
actorfile.write_text(text[:start]+json.dumps(D,separators=(',',':'))+text[start+consumed:]);P['bodyCalibrationVersion']=2;premiumfile.write_text(prefix+'window.DungeonPremiumArtData='+json.dumps(P,separators=(',',':'))+';\n')
manifest=read(R/'generated-art-sources.json');byfile={v['file']:v for v in registry.values()};manifest['assets']=[byfile.pop(x['file'],x)for x in manifest['assets']]+list(byfile.values());manifest.update(version='2.20.6',activeCharacterFrames=408,premiumCharacterFrames=1920,locomotionFrames=576,anatomyAtlases=12);write(R/'generated-art-sources.json',manifest)
pr=read(R/'premium-art-sources.json');pr['version']='2.20.6';pr['assets']=[registry.get(x['id'],x)for x in pr['assets']];write(R/'premium-art-sources.json',pr)
write(R/'art-source/anatomy2206-review.json',review)
write(R/'art-source/anatomy2206/atlas-provenance.json',dict(version='2.20.6',process='Alpha matte cleanup, uniform image-resolution reduction where recorded, and connected whole-figure relayout; aspect ratios and anatomy retained, never head/limb warp.',assets=list({q['id']:q for q in priorProvenance['assets']+list(registry.values())}.values())))
if candidatePreview:
 write(R/'CANDIDATE-NOT-APPROVED.json',dict(approved=False,selectedLooks=sorted(selected),missingProductionApprovals=sorted(missing),purpose='Disposable visual QA only; never package or publish this root.'))
print('Candidate preview only'if candidatePreview else'Integrated',len(registry),'atlases;',sum(len(b['frames'])for h in D['heroes']for k,b in h.items()if k!='id'),'basic poses;',sum(len(b['frames'])for c in P['costumes'].values()for b in c['banks'].values()),'paid poses')
