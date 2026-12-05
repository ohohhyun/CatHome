from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,shutil,importlib.util
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v159-aurora-action');D.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def retain(p):
 p=Path(p);d=R/('art-source/anatomy2206/incomplete-action-sources/'+p.name if p.parent==Path('/workspace/generated_images')else'art-source/anatomy2206-in-progress-v11/guides/kael-aurora-neutral-v158.png')
 if not d.exists():shutil.copyfile(p,d)
 assert sha(p)==sha(d);return str(d.relative_to(R))
old=B/'generation-kael-aurora-combat-action0-native-v158.json';j=json.load(open(old));raw=Path(j['path']);pub=dict(j,path=retain(raw),rawSha256=sha(raw),rawBytes=raw.stat().st_size,actualImageInputs=[dict(path=retain(q['path']),sha256=q['sha256'])for q in j['actualImageInputs']]);pub['rejectionReason']='Native dark composite shows faint surrounding bloom; highest halo spike touches top edge and clear cell padding insufficient. Initial raw unpremultiplied RGB display exaggerated colored matte; dark composite used for actual visual finding. Not packed or integrated.';j['rejectionReason']=pub['rejectionReason'];old.write_text(json.dumps(j,indent=2)+'\n');(R/'art-source/anatomy2206-in-progress-v11/kael-aurora-combat-action0-native-v158.json').write_text(json.dumps(pub,indent=2)+'\n')
raw=Path('/workspace/generated_images/exec-546498a8-1e5d-4fc4-a49a-23bbe3d97d2e.png');inp=Path(j['path']);q=dict(j,id='kael-aurora-combat-action0-native-v159',path=str(raw),reference=str(inp),preferred=1010,rejected=False,approved=False,notPacked=True,standingProbeIndices=[0,7],actualImageInputs=[dict(path=str(inp),sha256=sha(inp))],generationInputs='Exactly1image listed bySHA in actualImageInputs.',repairReason='Remove soft bloom/colored low-alpha matte and restore complete halo/cell padding. Keep eight action poses and adult body. No production approval.');q.pop('rejectionReason',None);(B/'generation-kael-aurora-combat-action0-native-v159.json').write_text(json.dumps(q,indent=2)+'\n');pub=dict(q,path=retain(raw),reference=retain(inp),rawSha256=sha(raw),rawBytes=raw.stat().st_size,actualImageInputs=[dict(path=retain(inp),sha256=sha(inp))]);(R/'art-source/anatomy2206-in-progress-v11/kael-aurora-combat-action0-native-v159.json').write_text(json.dumps(pub,indent=2)+'\n')
spec=importlib.util.spec_from_file_location('packer',B/'prepare-art-v4.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
# Separate eight-cell QA model; production atlases and shared packed-v4-report remain untouched.
job=dict(q,id='qa-kael-aurora-action0-v159',kind='combat');job.pop('targetAsset');job.pop('offset');m=p.pack(job,[]);assert not m['requiresReview'];(D/'model.json').write_text(json.dumps(m,indent=2)+'\n')
im=Image.open(m['source']).convert('RGBA');cv=Image.new('RGB',(max(f['rect'][2]for f in m['frames'])*4,max(f['rect'][3]for f in m['frames'])*2+70),'#203345');dr=ImageDraw.Draw(cv);tw=cv.width//4;th=(cv.height-70)//2
for i,f in enumerate(m['frames']):
 x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));z.save(D/f'pose-{i}.png');xx=i%4*tw;yy=i//4*(th+35);cv.paste(z,(xx,yy+30),z);dr.text((xx+5,yy+5),str(i)+' native '+str((w,h)),fill='white')
cv.save(D/'all8-native.png');print('Eight QA source poses prepared, zero production edits.',m['sha256'])
