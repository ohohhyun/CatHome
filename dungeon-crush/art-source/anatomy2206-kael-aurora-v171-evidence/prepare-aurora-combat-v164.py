from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,shutil,importlib.util
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v164-aurora-combat');D.mkdir(exist_ok=True);sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
new=[(162,2,'exec-9e849e60-a9a8-451c-81f2-cc90cf076012.png',['exec-ca630d29-fc10-47ff-8820-963fdea082d0.png'],'Repair clipped overheadsword from161; physicalbody/guards must be independently measured. Same actual downwardslam poses.'),(164,3,'exec-a43a1f08-00cd-4b1f-a98f-a1ae2d7f49f4.png',['exec-546498a8-1e5d-4fc4-a49a-23bbe3d97d2e.png'],'New magiccasting hand/body progression separate from swordattack, source anatomy/hand/weapon/alpha/physicalunit/actualruntime still pending.')]
for version,action,filename,inputs,reason in new:
 raw=Path('/workspace/generated_images')/filename;dest=R/'art-source/anatomy2206/incomplete-action-sources'/filename
 if not dest.exists():shutil.copyfile(raw,dest)
 assert sha(raw)==sha(dest)
 q=dict(id=f'kael-aurora-combat-action{action}-native-v{version}',kind='combat-part',basic=False,columns=4,rows=2,preferred=1000+version,targetAsset='kael-aurora-combat',offset=action*8,standingProbeIndices=[0,7],packingScale=1,mattePolicy='color-aware-v2',path=str(raw),approved=False,rejected=False,notPacked=True,actualImageInputs=[dict(path=str(Path('/workspace/generated_images')/n),sha256=sha(Path('/workspace/generated_images')/n))for n in inputs],generationInputs=f'Exactly{len(inputs)}actual image inputs listed bySHA.',repairReason=reason)
 (B/f'generation-{q["id"]}.json').write_text(json.dumps(q,indent=2)+'\n');pub=dict(q,path=str(dest.relative_to(R)),rawSha256=sha(raw),rawBytes=raw.stat().st_size,actualImageInputs=[dict(path='art-source/anatomy2206/incomplete-action-sources/'+Path(i['path']).name,sha256=i['sha256'])for i in q['actualImageInputs']]);(R/f'art-source/anatomy2206-in-progress-v11/{q["id"]}.json').write_text(json.dumps(pub,indent=2)+'\n')
spec=importlib.util.spec_from_file_location('packer',B/'prepare-art-v4.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
parts=[json.load(open(B/f'generation-kael-aurora-combat-action{action}-native-v{version}.json'))for action,version in[(0,159),(1,160),(2,162),(3,164)]]
# Explicit selected4sourceparts only; no global plan or109sharedmodels mutated.
base=dict(id='qa-kael-aurora-combat-v164',path='/workspace/generated_images/exec-9b83105c-c330-4bf5-9d87-5a30989f8c9a.png',kind='combat',basic=False,columns=4,rows=8)
m=p.pack(base,parts);assert not m['requiresReview'] and len(m['frames'])==32 and len(m['models'])==4;(D/'model.json').write_text(json.dumps(m,indent=2)+'\n');im=Image.open(m['source']).convert('RGBA')
for bank in range(4):
 ff=m['frames'][bank*8:bank*8+8];tw=max(f['rect'][2]for f in ff);th=max(f['rect'][3]for f in ff);cv=Image.new('RGB',(tw*4,(th+35)*2),'#203345');dr=ImageDraw.Draw(cv)
 for i,f in enumerate(ff):
  x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));z.save(D/f'pose-{bank*8+i}.png');xx=i%4*tw;yy=i//4*(th+35);cv.paste(z,(xx,yy+30),z);dr.text((xx+5,yy+5),f'{bank}/{i} native {w}x{h}',fill='white')
 cv.save(D/f'action{bank}-native.png')
print('32 isolated candidate sourceposes,4native density models, no production changes.',m['sha256'])
