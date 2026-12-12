from pathlib import Path
import json,copy,hashlib
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');P=Path('/dev/shm/dungeon-crush-2206/previews/aria-dash-v292');Q=Path('/dev/shm/dungeon-crush-2206/aria-promotion-v301');Q.mkdir(exist_ok=True);sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();read=lambda base,f:json.load(open(base/f));prepared=[]
def write(f,j):
 p=Q/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n');prepared.append(f)
def actors(base):
 s=(base/'app/src/main/assets/actors.js').read_text();a=s.index('const DATA=')+len('const DATA=');d,n=json.JSONDecoder().raw_decode(s[a:]);return s,a,d,n
s,a,D,n=actors(R);ps,pa,PD,pn=actors(P);assert s[:a]==ps[:pa]and s[a+n:]==ps[pa+pn:];old=copy.deepcopy(D);D['heroes'][4]=copy.deepcopy(PD['heroes'][4]);test=copy.deepcopy(D);test['heroes'][4]=old['heroes'][4];assert test==old;assert sha(R/'app/src/main/assets/premium-art-data.js')==sha(P/'app/src/main/assets/premium-art-data.js');p=Q/'app/src/main/assets/actors.js';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s[:a]+json.dumps(D,separators=(',',':'))+s[a+n:]);prepared.append(str(p.relative_to(Q)))
manifest=read(P,'generated-art-sources.json');selected={q['id']:q for q in manifest['assets']if q.get('id')in['aria-movement','aria-locomotion','aria-combat']};assert len(selected)==3;raws={q['sha256']for e in selected.values()for q in e['rawGeneratorSources']};assert len(raws)==11;pv=read(P,'art-source/anatomy2206-review.json');rv=read(R,'art-source/anatomy2206-review.json');assert not any(q['rawSha256']in raws for id,l in rv['looks'].items()if id!='aria'for pp in l['banks'].values()for q in pp);rv['looks']['aria']=copy.deepcopy(pv['looks']['aria']);rv['models'].update({k:pv['models'][k]for k in raws});write('art-source/anatomy2206-review.json',rv)
for f in['generated-art-sources.json','premium-art-sources.json','art-source/anatomy2206/atlas-provenance.json']:
 j=read(R,f);new=copy.deepcopy(j);new['assets']=[copy.deepcopy(selected.get(q.get('id'),q))for q in j['assets']]
 if new!=j:write(f,new)
f='art-source/anatomy2206-head-calibration.json';j=read(R,f);j['looks']=[dict(id='aria',calibration=pv['looks']['aria']['clipCalibration'])if q['id']=='aria'else q for q in j['looks']];write(f,j)
f='art-source/anatomy2206-head-pixels.json';j=read(R,f);new=next(q for q in read(P,f)if q['id']=='aria');write(f,[new if q['id']=='aria'else q for q in j])
f='art-source/anatomy2206-head-core-diagnostic.json';j=read(R,f);new=next(q for q in read(P,f)['records']if q['id']=='aria');j['records']=[new if q['id']=='aria'else q for q in j['records']];j['needsReview']=sum(q['review']for q in j['records']);j['guardNeedsReview']=sum(q['guardReview']for q in j['records']);write(f,j)
f='art-source/anatomy2206-density-overrides.json';j=read(R,f);j['aria']=read(P,f)['aria'];write(f,j)
f='art-source/anatomy2206-boot-regions.json';j=read(R,f);pb=read(P,f)['sources'];j['sources'].update({k:pb[k]for k in raws if k in pb});write(f,j)
f='locomotion-review.json';j=read(R,f);new=next(q for q in read(P,f)['looks']if q['id']=='aria');new['ratioMeaning']='Independent upright-guard eye-to-boot ratio; not crouched run0 eye span.';j['looks']=[new if q['id']=='aria'else q for q in j['looks']];write(f,j)
f='art-source/premium-body-calibration.json';j=read(R,f);look=pv['looks']['aria'];banks=D['heroes'][4];rows={};byfile={q['file']:q for q in selected.values()}
for name,points in look['banks'].items():
 index=0 if name in['reaction','run','walk','jump','dash']else 7
 q=points[index];r=banks[name]['frames'][index];src=banks[name]['sources'][r[0]];rows[name]=dict(src=src,sha256=byfile[src]['sha256'],frame=index,rect=r[1:5],eyeY=q['eye'][1],soleY=q['sole'],reference=r[-1])
j['base']['aria']=dict(cls=4,banks=rows);write(f,j)
f='art-source/anatomy2206-root-registration.json';j=read(R,f);newrows=[q for q in read(P,f)['banks']if q['id']=='aria'];newrows=[q for q in newrows if q['bank']!='dash'];newrows.append(dict(id='aria',bank='dash',method='Previously authored horizontal raw-canvas axes preserved under exact native bbox relayout; fresh actual boot contacts and one unused upright8 density. Authored axes are not internal pelvis measurements.',rawSha256=next(q['rawSha256']for q in look['banks']['dash']),frames=[dict(index=q['frame'],rawIndex=q['rawIndex'],eye=q['eye'],sole=q['sole'],reference=q['reference'],root=r[-3:-1])for q,r in zip(look['banks']['dash'],banks['dash']['frames'])]));j['banks']=[q for q in j['banks']if q['id']!='aria']+newrows;j['reviewedNonLocomotionLooks']=sorted(set(j.get('reviewedNonLocomotionLooks',[]))|{'aria'});j.setdefault('lookMethods',{})['aria']=dict(scope='Current68 source figures and continuous normal-input rendering reviewed. Source pose landmarks are authored registration anchors, not measured hidden joints.',walkRun='Existing constant face-to-neutral-axis offset, real source-bound boots and smooth two-step flight; no per-frame scaling.',reactionJumpCombat='One source-guard clip translation applied to authored pose anchors; jump uses own upright leg span. Full figures and actual transitions reviewed.',dash='Old authored raw-canvas X axes retained through relayout; actual source-boot Y and one upright8 unit; no pose-model re-registration.');write(f,j)
f='art-source/run-timing-review.json';j=read(R,f)
for q in j['banks']:
 if q['id']!='aria':continue
 prev=q['sourceSha256'];dist=q.pop('lowerBodyPoseDistances',None)
 if dist is not None:q['previousLowerBodyPoseDistanceEvidence']=dict(sourceSha256=prev,values=dist,scope='Historical F9 source measurements, not relabelled as new art.')
 e=selected['aria-locomotion'];q['sourceSha256']={e['file']:e['sha256']};q['nativeReview']='art-source/anatomy2206-aria-source-approval-v301.json';q['phaseTimingEvidence']='Eight complete native poses, unchanged equal eighth-cycle dwell and opposite contacts0/4; actual continuous joystick review. No timing fit to facial/body pixels.'
write(f,j)
f='art-source/locomotion-stability-review.json';j=read(R,f)
for q in j['banks']:
 role,bank=q['id'].split('/')
 if role!='aria':continue
 e=selected['aria-movement'if bank=='reaction'else'aria-locomotion'];q['sourceSha256']={e['file']:e['sha256']};q['method']='Reviewed native full source, actual opaque boot support, fixed own-source units and authored registration; unchanged gait/physics timing.'
write(f,j)
# Publish exact prepared-file hashes and only the selected native/RGBA assets.
assets=[]
for e in selected.values():
 for f,expected in[(e['originalFile'],e['originalSha256']),('app/src/main/assets/'+e['file'],e['sha256'])]:assert sha(P/f)==expected;assets.append(dict(file=f,sha256=expected,bytes=(P/f).stat().st_size))
probes=[]
for bank,records in read(P,'art-source/anatomy2206-density-overrides.json')['aria'].items():
 for raw,q in records.items():
  f=q['standingReferenceEvidence']['file']
  if not(R/f).exists():probes.append(dict(file=f,sha256=sha(P/f),bytes=(P/f).stat().st_size))
plan=dict(approvedForProduction=False,releaseApproved=False,preparedFiles=[dict(file=f,sha256=sha(Q/f))for f in prepared],assets=assets,probes=probes,raws=sorted(raws),scope='Prepared reviewable patch only. Aria basic68 gameplay art/banks and selected source evidence; other35runtime looks and unrelated metadata preserved. No source promotion until scoped approval report is complete.');(B/'v301-promotion-plan.json').write_text(json.dumps(plan,indent=2)+'\n');print('Prepared Aria-only patch',len(prepared),'metadata files,',len(assets),'native/runtime assets,',len(probes),'new probes; not applied.')
