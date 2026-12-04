from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,importlib.util,concurrent.futures,math
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');spec=importlib.util.spec_from_file_location('core',R/'tools/audit-head-core.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core);core.O=B/'v128-running-head-core';core.O.mkdir(exist_ok=True)
ids=[]
def mm(m):return dict(originalFile=m['source'],originalSha256=m['sha256'],cells=[f['rect']for f in m['frames']])
def head(im,eye,unit):
 r=36*unit/260;c=im.crop(tuple(round(v)for v in[eye[0]-r,eye[1]-r,eye[0]+r,eye[1]+r])).resize((192,192),Image.Resampling.LANCZOS);bg=Image.new('RGBA',c.size,(29,45,60,255));bg.alpha_composite(c);return bg.convert('RGB')
for role in ['kael-aurora']:
 mods={k:json.load(open(B/'packed-v4'/f'{role}-{k}.json'))for k in ['movement','locomotion']};anns={k:json.load(open(B/'annotations-v4'/f'{role}-{k}.json'))for k in mods}
 for k in mods:assert mods[k]['sha256']==anns[k]['sourceSha256']
 over={r['rawSha256']:dict(reference=(r['sole']-r['eye'][1])/core.V['commonEyeRatio'])for r in json.load(open(B/'v128-running-boot-proposals.json'))if r['kind']=='guard'and r['rawIndex']==4};q=anns['movement']['frames'][8];neutral=dict(sourceFrame=8,reference=(q['sole']-q['face']['eye'][1])/core.V['commonEyeRatio'],eye=q['face']['eye'],face=q['face'],sole=q['sole']);id=role+'-run-v128';ids.append(id)
 walk=[dict(frame=i,sourceFrame=i+8,reference=over[f['rawSha256']]['reference'],eye=q['face']['eye'],face=q['face'],sole=q['sole'],rawSha256=f['rawSha256'],rawIndex=f['rawIndex'])for i,(f,q)in enumerate(zip(mods['locomotion']['frames'][8:],anns['locomotion']['frames'][8:]))]
 for kind in ['movement','locomotion','combat']:core.M[id+'-'+kind]=mm(mods['movement'if kind=='movement'else'locomotion'])
 core.V['looks'][id]=dict(banks=dict(reaction=[neutral],run=walk));f=mods['movement']['frames'][8];x,y,w,h=f['rect'];base=Image.open(mods['movement']['source']).convert('RGBA').crop((x,y,x+w,y+h));left=head(base,neutral['eye'],neutral['reference']);atlas=Image.open(mods['locomotion']['source']).convert('RGBA');pairs=[]
 for f,q in zip(mods['locomotion']['frames'][8:],anns['locomotion']['frames'][8:]):
  x,y,w,h=f['rect'];pairs.append((f"run{f['index']-8} {f['rawSha256'][:8]}",atlas.crop((x,y,x+w,y+h)),q,over[f['rawSha256']]['reference']))
 for model in mods['locomotion']['models']:
  raw=model['rawSha256']
  if raw not in{f['rawSha256']for f in mods['locomotion']['frames'][8:]}:continue
  for probe in model['probes']:
   p=Path(probe['path']);q=json.load(open(B/'annotations-v4'/('probe-'+p.stem+'.json')));assert q['sourceSha256']==hashlib.sha256(p.read_bytes()).hexdigest();point=dict(sourceFrame=0,reference=over[raw]['reference'],eye=q['face']['eye'],face=q['face'],sole=q['sole']);id=f'{role}-guard-v128-{raw[:8]}-{probe["index"]}';ids.append(id);im=Image.open(p).convert('RGBA');core.M[id+'-combat']=dict(originalFile=str(p),originalSha256=hashlib.sha256(p.read_bytes()).hexdigest(),cells=[[0,0,im.width,im.height]])
   for kind in ['movement','locomotion']:core.M[id+'-'+kind]=mm(mods[kind])
   core.V['looks'][id]=dict(banks=dict(reaction=[neutral],combo0=[point]));pairs.append((f'guard{probe["index"]} {raw[:8]}',im,q,over[raw]['reference']))
 for batch in range(math.ceil(len(pairs)/6)):
  cv=Image.new('RGB',(1260,460),(20,32,44));d=ImageDraw.Draw(cv)
  for j,(label,im,q,unit)in enumerate(pairs[batch*6:batch*6+6]):
   x=j%3*420;y=j//3*230;cv.paste(left,(x+4,y+35));cv.paste(head(im,q['face']['eye'],unit),(x+212,y+35));d.text((x+4,y+2),f'{role} {label}',fill='white');d.text((x+4,y+18),'fixed physical unit: NEUTRAL / CANDIDATE',fill='grey')
  cv.save(B/f'v128-{role}-run-head-pairs-{batch}.png')
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:out=list(pool.map(core.check,ids))
report=dict(approved=False,scope='Four paid looks actual32running+16unused upright source guards, independent native physical units. No per-frame fitting. Head diagnostic only; all anatomy/style/full motion approval separate.',records=out);(B/'v128-running-head-audit.json').write_text(json.dumps(report,indent=2)+'\n')
for r in out:print(r['id'],[(q['bank'],q['frame'],q['scale'],q['score'],q['needsReview'])for q in r['rows']])
