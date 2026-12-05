from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,shutil,importlib.util
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v167-aurora-combat');D.mkdir(exist_ok=True);sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
for version,oldversion,action,name in[(165,160,1,'exec-e1c90852-47d7-4e35-9e04-8e7b3b955d01.png'),(166,164,3,'exec-caa67796-4936-4efa-86ba-08895dca2dc8.png')]:
 oldname=f'kael-aurora-combat-action{action}-native-v{oldversion}';old=B/f'generation-{oldname}.json';before=json.load(open(old));raw=Path('/workspace/generated_images')/name;inputs=[Path(before['path']),Path('/workspace/generated_images/exec-546498a8-1e5d-4fc4-a49a-23bbe3d97d2e.png')];q=dict(before,id=f'kael-aurora-combat-action{action}-native-v{version}',path=str(raw),preferred=1000+version,approved=False,rejected=False,notPacked=True,actualImageInputs=[dict(path=str(p),sha256=sha(p))for p in inputs],generationInputs='Exactly2image inputs listed bySHA in actualImageInputs.',repairReason='Native/DPR2 actual source revealed fuzzy pale edge around halo/hair/feathers/body. Imagegen cleanup requested unchanged8action poses/anatomy and clean159alpha as second reference. Fresh source anatomy/contacts/edges/actualrenders pending.')
 q.pop('rejectionReason',None);(B/f'generation-{q["id"]}.json').write_text(json.dumps(q,indent=2)+'\n');dest=R/'art-source/anatomy2206/incomplete-action-sources'/name
 if not dest.exists():shutil.copyfile(raw,dest)
 assert sha(raw)==sha(dest)
 pub=dict(q,path=str(dest.relative_to(R)),rawSha256=sha(raw),rawBytes=raw.stat().st_size,actualImageInputs=[dict(path='art-source/anatomy2206/incomplete-action-sources/'+p.name,sha256=sha(p))for p in inputs]);(R/f'art-source/anatomy2206-in-progress-v11/{q["id"]}.json').write_text(json.dumps(pub,indent=2)+'\n')
 for p in[old,R/f'art-source/anatomy2206-in-progress-v11/{oldname}.json']:
  j=json.load(open(p));j.update(rejected=True,rejectionReason='Actual native and desktopDPR2 inspected: pale gray sticker fringe around halo/hair/shoulderfeathers/fullbody; not acceptable for integration. PrivateV164 rendering mechanics pass does not approve source pixels. Replaced by unapproved cleanup candidate, original retained.');p.write_text(json.dumps(j,indent=2)+'\n')
spec=importlib.util.spec_from_file_location('packer',B/'prepare-art-v4.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);parts=[json.load(open(B/f'generation-kael-aurora-combat-action{action}-native-v{v}.json'))for action,v in[(0,159),(1,165),(2,162),(3,166)]];base=dict(id='qa-kael-aurora-combat-v167',path='/workspace/generated_images/exec-9b83105c-c330-4bf5-9a87-5a30989f8c9a.png',kind='combat',basic=False,columns=4,rows=8)
# Base is assembly-only; every one of32cells is supplied by selected new parts.
base.update(assemblyOnly=True,path=parts[0]['path']);m=p.pack(base,parts);assert not m['requiresReview'] and len(m['models'])==4;(D/'model.json').write_text(json.dumps(m,indent=2)+'\n');im=Image.open(m['source']).convert('RGBA')
for bank in range(4):
 ff=m['frames'][bank*8:bank*8+8];tw=max(f['rect'][2]for f in ff);th=max(f['rect'][3]for f in ff);cv=Image.new('RGB',(tw*4,(th+35)*2),'#203345');dr=ImageDraw.Draw(cv)
 for i,f in enumerate(ff):
  x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));z.save(D/f'pose-{bank*8+i}.png');xx=i%4*tw;yy=i//4*(th+35);cv.paste(z,(xx,yy+30),z);dr.text((xx+5,yy+5),f'{bank}/{i} native {w}x{h}',fill='white')
 cv.save(D/f'action{bank}-native.png')
for name in ['audit-aurora-combat-v164.py','render-aurora-combat-v164.cjs']:
 t=(B/name).read_text().replace('v164','v167').replace('aurora164','aurora167').replace('source-continuity','source-continuity');(B/name.replace('v164','v167')).write_text(t)
print('Prepared32newcandidateposes with16edgecleanup replacements; production untouched.',m['sha256'])
