from pathlib import Path
from PIL import Image
import json,copy,hashlib
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');P=Path('/dev/shm/dungeon-crush-2206/previews/rin-lunar-v341');Q=Path('/dev/shm/dungeon-crush-2206/rin-gait-promotion-v363');Q.mkdir(exist_ok=True)
read=lambda b,f:json.load(open(b/f));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();prepared=[]
def write(f,j):
 p=Q/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n');prepared.append(f)
def paid(b):
 s=(b/'app/src/main/assets/premium-art-data.js').read_text();pre,payload=s.split('window.DungeonPremiumArtData=',1);d,n=json.JSONDecoder().raw_decode(payload);return pre,d,payload[n:]
pre,d,post=paid(R);pp,pd,po=paid(P);old=copy.deepcopy(d);assert pre==pp and post==po
for bank in ['walk','run']:d['costumes']['rin-lunar']['banks'][bank]=copy.deepcopy(pd['costumes']['rin-lunar']['banks'][bank])
assert d==pd
x=copy.deepcopy(d)
for bank in['walk','run']:x['costumes']['rin-lunar']['banks'][bank]=old['costumes']['rin-lunar']['banks'][bank]
assert x==old
f='app/src/main/assets/premium-art-data.js';(Q/f).parent.mkdir(parents=True,exist_ok=True);(Q/f).write_text(pre+'window.DungeonPremiumArtData='+json.dumps(d,separators=(',',':'))+post);prepared.append(f)
for f in['app/src/main/assets/actors.js','app/src/main/assets/premium-art.js','app/src/main/assets/engine.js','app/src/main/assets/motion.js']:assert sha(R/f)==sha(P/f),f
m=read(P,'generated-art-sources.json');e=next(q for q in m['assets']if q.get('id')=='rin-lunar-locomotion');raws={q['rawSha256']for q in read(P,'art-source/anatomy2206-review.json')['looks']['rin-lunar']['banks']['run']};assert len(raws)==3
# Preserve all other35look rows and unchanged6banks, including their old failures.
f='art-source/anatomy2206-review.json';a=read(R,f);b=read(P,f);assert all(a['looks'][k]==b['looks'][k]for k in a['looks']if k!='rin-lunar')
for name in a['looks']['rin-lunar']['banks']:
 if name not in['walk','run']:assert a['looks']['rin-lunar']['banks'][name]==b['looks']['rin-lunar']['banks'][name]
assert all(a['models'].get(k)==v for k,v in b['models'].items()if k not in raws)
# Durable pre-restart cell hashes are independent, not a just-rebuilt self-comparison.
proofs=read(B,'v328-rin-boot-proposals.json')+read(B,'v339-rin-contact-proposals.json');im=Image.open(P/e['originalFile']).convert('RGBA');cells=[]
for q in b['looks']['rin-lunar']['banks']['run']:
 x,y,w,h=e['cells'][q['sourceFrame']];z=im.crop((x,y,x+w,y+h));hsh=hashlib.sha256(z.tobytes()).hexdigest();prior=next(t for t in proofs if t['rawSha256']==q['rawSha256']and t.get('rawIndex',t['index'])==q['rawIndex']);assert hsh==prior['sourceCellPixelSha256'];cells.append(dict(phase=q['frame'],rawSha256=q['rawSha256'],rawIndex=q['rawIndex'],sourceCellPixelSha256=hsh))
# Oldwalk image pixels and physical unit unchanged; its actual toe4 moves the ground label1px.
om=next(q for q in read(R,'generated-art-sources.json')['assets']if q.get('id')==e['id']);oi=Image.open(R/om['originalFile']).convert('RGBA')
for i in range(8):
 def crop(img,rect):x,y,w,h=rect;return img.crop((x,y,x+w,y+h))
 assert crop(im,e['cells'][i]).tobytes()==crop(oi,om['cells'][i]).tobytes();assert a['looks']['rin-lunar']['banks']['walk'][i]['reference']==b['looks']['rin-lunar']['banks']['walk'][i]['reference']
for f in['generated-art-sources.json','art-source/anatomy2206/atlas-provenance.json']:
 j=read(R,f);j['assets']=[e if q.get('id')==e['id']else q for q in j['assets']];assert j==read(P,f);write(f,j)
write('art-source/anatomy2206-review.json',b)
for f,key,name in [('art-source/anatomy2206-head-calibration.json','looks','id'),('locomotion-review.json','looks','id'),('premium-art-review.json','assets','id')]:
 a=read(R,f);b=read(P,f);target=e['id']if key=='assets'else'rin-lunar';assert [q for q in a[key]if q[name]!=target]==[q for q in b[key]if q[name]!=target];write(f,b)
for f in['art-source/anatomy2206-head-pixels.json','art-source/anatomy2206-head-core-diagnostic.json','art-source/anatomy2206-density-overrides.json','art-source/anatomy2206-boot-regions.json','art-source/premium-body-calibration.json','art-source/locomotion-stability-review.json','art-source/run-timing-review.json','art-source/anatomy2206-root-registration.json']:
 write(f,read(P,f))
for f in['tests/fixtures/anatomy2206/gait-leg-contact-controls.json'] :write(f,read(P,f))
assets=[dict(file=f,sha256=sha(P/f))for f in[e['originalFile'],'app/src/main/assets/'+e['file']]]
probes=[]
for raw,q in read(P,'art-source/anatomy2206-density-overrides.json')['rin-lunar']['run'].items():
 f=q['standingReferenceEvidence']['file'];assert sha(P/f)==q['standingReferenceEvidence']['sha256'];probes.append(dict(file=f,sha256=sha(P/f)))
fixtures=[dict(file=f'tests/fixtures/anatomy2206/gait-rin-lunar-run-v350-{i}.png',sha256=sha(P/f'tests/fixtures/anatomy2206/gait-rin-lunar-run-v350-{i}.png'))for i in range(8)]
# Prior full1152actual gait audit still valid for exact source pixels/roots; latest128native renders separately repeated.
oldAudit=read(B,'v346-footwork-audit.json');row=next(q for q in oldAudit['audit']if q['id']=='rin-lunar');roots=read(P,'art-source/anatomy2206-root-registration.json')['banks'];roots={q['bank']:q for q in roots if q['id']=='rin-lunar'and q['bank']in['walk','run']}
for sample in row['samples']:
 r=roots[sample['bank']]['points'][sample['index']];assert abs(sample['normalizedHeadY']-r['eyeY'])<1e-8
plan=dict(approvedForProduction=False,releaseApproved=False,scope='Only RinLunar run8native source cells and walk/run registration; walk RGBA and per-source physical unit retained. Other35runtime looks plus RinLunar6other banks/code unchanged. Whole-look/combat source failures remain.',preparedFiles=[dict(file=f,sha256=sha(Q/f))for f in prepared],assets=assets,probes=probes,fixtures=fixtures,raws=sorted(raws),independentPreRestartCellProof=cells,actualGaitReuse=dict(sourceAudit='v346-footwork-audit.json',same32RinLunarRootSamples=True,remainingFailedRows=oldAudit['gaitFailures'],latest128NativeRenders='v356-native-render-audit.json'))
(B/'v363-promotion-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n');print('Prepared RinLunar-only',len(prepared),'metadata files,2assets,3probes,8fixtures; not installed.')
