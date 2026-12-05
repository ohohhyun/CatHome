from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,shutil,importlib.util
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v169-aurora-combat');D.mkdir(exist_ok=True);sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();oldname='kael-aurora-combat-action1-native-v165';old=B/f'generation-{oldname}.json';before=json.load(open(old));raw=Path('/workspace/generated_images/exec-bc7d94cf-f611-4b1a-857f-750deb8d1aaf.png');inp=Path(before['path']);q=dict(before,id='kael-aurora-combat-action1-native-v168',path=str(raw),preferred=1168,approved=False,rejected=False,notPacked=True,actualImageInputs=[dict(path=str(inp),sha256=sha(inp))],generationInputs='Exactly1actual image input listed bySHA.',repairReason='Second alpha cleanup because165stillshows faintgray sticker outline around sunring/feathers/boots in native/DPR2proof. Requested actualbackground removal only, unchanged8poses/anatomy. Recheck fullnative contact/head/edges/runtime before any acceptance.');q.pop('rejectionReason',None);(B/f'generation-{q["id"]}.json').write_text(json.dumps(q,indent=2)+'\n');dest=R/'art-source/anatomy2206/incomplete-action-sources'/raw.name
if not dest.exists():shutil.copyfile(raw,dest)
assert sha(raw)==sha(dest);pub=dict(q,path=str(dest.relative_to(R)),rawSha256=sha(raw),rawBytes=raw.stat().st_size,actualImageInputs=[dict(path='art-source/anatomy2206/incomplete-action-sources/'+inp.name,sha256=sha(inp))]);(R/f'art-source/anatomy2206-in-progress-v11/{q["id"]}.json').write_text(json.dumps(pub,indent=2)+'\n')
for p in[old,R/f'art-source/anatomy2206-in-progress-v11/{oldname}.json']:
 j=json.load(open(p));j.update(rejected=True,rejectionReason='Native/DPR2 cleanup165retains visiblegray sticker outline, particularly ring/hair/feathers/bootperimeter. Original retained; never production integrated.168requests second cleanup.');p.write_text(json.dumps(j,indent=2)+'\n')
spec=importlib.util.spec_from_file_location('packer',B/'prepare-art-v4.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);parts=[json.load(open(B/f'generation-kael-aurora-combat-action{action}-native-v{v}.json'))for action,v in[(0,159),(1,168),(2,162),(3,166)]];base=dict(id='qa-kael-aurora-combat-v169',path=parts[0]['path'],kind='combat',basic=False,columns=4,rows=8,assemblyOnly=True);m=p.pack(base,parts);assert not m['requiresReview'] and len(m['models'])==4;(D/'model.json').write_text(json.dumps(m,indent=2)+'\n');im=Image.open(m['source']).convert('RGBA')
for bank in range(4):
 ff=m['frames'][bank*8:bank*8+8];tw=max(f['rect'][2]for f in ff);th=max(f['rect'][3]for f in ff);cv=Image.new('RGB',(tw*4,(th+35)*2),'#203345');dr=ImageDraw.Draw(cv)
 for i,f in enumerate(ff):
  x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));z.save(D/f'pose-{bank*8+i}.png');xx=i%4*tw;yy=i//4*(th+35);cv.paste(z,(xx,yy+30),z);dr.text((xx+5,yy+5),f'{bank}/{i} native {w}x{h}',fill='white')
 cv.save(D/f'action{bank}-native.png')
for name in ['audit-aurora-combat-v167.py','render-aurora-combat-v167.cjs']:
 (B/name.replace('v167','v169')).write_text((B/name).read_text().replace('v167','v169').replace('aurora167','aurora169'))
print('32scoped privateposes,8newcleanup168,other24source cells preserved. Product unchanged.',m['sha256'])
