from pathlib import Path
from PIL import Image
import json,hashlib
P=Path('/dev/shm/dungeon-crush-2206/previews/aurora-v247');B=Path('/workspace/work/polish2206');A=P/'app/src/main/assets';read=lambda f:json.load(open(P/f))
def write(f,j):(P/f).write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
M={q.get('id'):q for q in read('generated-art-sources.json')['assets']};changed=[]
f='premium-art-review.json';j=read(f)
for q in j['assets']:
 if q['id']not in['kael-aurora-movement','kael-aurora-combat']:continue
 m=M[q['id']];alpha=Image.open(P/m['originalFile']).convert('RGBA').getchannel('A');bounds=[];edges=[];corners=[]
 for i,(x,y,w,h)in enumerate(m['cells']):
  z=alpha.crop((x,y,x+w,y+h));box=z.point(lambda v:255 if v>200 else 0).getbbox();bounds.append(box);corners.append(z.getpixel((3,3)))
  if not box or min(box[0],box[1],w-box[2],h-box[3])<2:edges.append(i)
 assert not edges and all(x<=2 for x in corners);q.update(bounds=bounds,edgeFrames=edges,cornerAlpha=corners,cells=m['cells'],sha256=m['sha256']);changed.append(q['id'])
write(f,j)
f='art-source/run-timing-review.json';j=read(f)
for q in j['banks']:
 if q['id']not in['kael','kael-aurora']:continue
 m=M[q['id']+'-locomotion'];previous=q['sourceSha256'];distances=q.pop('lowerBodyPoseDistances',None)
 if distances is not None:q['previousLowerBodyPoseDistanceEvidence']=dict(sourceSha256=previous,values=distances,scope='Historical original source metric; not relabelled as a new source measurement.')
 q['sourceSha256']={m['file']:m['sha256']};q['phaseTimingEvidence']='Eight complete native source poses, equal eighth-cycle dwell and opposite contacts0/4; unchanged movement-parity regression. No source-pixel distance or facial fit changes timing.';q['nativeReview']='art-source/anatomy2206-kael-source-approval-v157.json'if q['id']=='kael'else'art-source/anatomy2206-kael-aurora-source-approval-v263.json';changed.append(q['id']+'/timing')
write(f,j)
f='art-source/locomotion-stability-review.json';j=read(f)
for q in j['banks']:
 role,name=q['id'].split('/')
 if role not in['kael','kael-aurora']:continue
 kind='movement'if name=='reaction'else'locomotion';m=M[role+'-'+kind];q['sourceSha256']={m['file']:m['sha256']};q['method']='Reviewed complete native source/actual opaque boot support, constant physical source unit and authored root; unchanged gait timing, no body/face fitting.';changed.append(q['id'])
write(f,j);(B/'v265-ledger-refresh.json').write_text(json.dumps(dict(scope='Only currentAurora selected source hashes/alpha reviews and inherited stale basicKael source hash ledgers. Historical lower-body distances archived with original hashes rather than falsely rebound. Runtime/gait timing/other34look records unchanged.',changed=changed),indent=2)+'\n');print('Updated selected ledgers',changed)
