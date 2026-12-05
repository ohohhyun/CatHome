from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,shutil,importlib.util
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();spec=importlib.util.spec_from_file_location('packer',B/'prepare-art-v4.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
for version,action,filename,inputs,rejected,reason in [
(160,1,'exec-be9e17e0-d6aa-4b6e-a6ec-ac2fce9e6e25.png',['exec-546498a8-1e5d-4fc4-a49a-23bbe3d97d2e.png','exec-edd34274-4a84-4ec7-9878-c3eb06393825.png'],False,'New8actual rising sword uppercut poses, using159costume and basicV149actionONLY. Source/contacts/head/body/trajectory/native/browser checks pending.'),
(161,2,'exec-ca630d29-fc10-47ff-8820-963fdea082d0.png',['exec-546498a8-1e5d-4fc4-a49a-23bbe3d97d2e.png'],True,'Second upperrow pose swordtip touches original top edge(y0) and is clipped. Do not pack/integrate any part until corrected; source retained.')]:
 raw=Path('/workspace/generated_images')/filename;dest=R/'art-source/anatomy2206/incomplete-action-sources'/filename;shutil.copyfile(raw,dest);assert sha(raw)==sha(dest)
 q=dict(id=f'kael-aurora-combat-action{action}-native-v{version}',kind='combat-part',basic=False,columns=4,rows=2,preferred=1000+version,targetAsset='kael-aurora-combat',offset=action*8,standingProbeIndices=[0,7],packingScale=1,mattePolicy='color-aware-v2',path=str(raw),approved=False,rejected=rejected,notPacked=True,actualImageInputs=[dict(path=str(Path('/workspace/generated_images')/n),sha256=sha(Path('/workspace/generated_images')/n))for n in inputs],generationInputs=f'Exactly{len(inputs)}actual image inputs listed bySHA.',repairReason=reason)
 if rejected:q['rejectionReason']=reason
 (B/f'generation-{q["id"]}.json').write_text(json.dumps(q,indent=2)+'\n');pub=dict(q,path=str(dest.relative_to(R)),rawSha256=sha(raw),rawBytes=raw.stat().st_size,actualImageInputs=[dict(path='art-source/anatomy2206/incomplete-action-sources/'+Path(i['path']).name,sha256=i['sha256'])for i in q['actualImageInputs']]);(R/f'art-source/anatomy2206-in-progress-v11/{q["id"]}.json').write_text(json.dumps(pub,indent=2)+'\n')
 if rejected:continue
 job=dict(q,id=f'qa-kael-aurora-action{action}-v{version}',kind='combat');job.pop('targetAsset');job.pop('offset');m=p.pack(job,[]);assert not m['requiresReview'];D=Path(f'/dev/shm/dungeon-crush-2206/v{version}-aurora-action');D.mkdir(exist_ok=True);(D/'model.json').write_text(json.dumps(m,indent=2));im=Image.open(m['source']).convert('RGBA');tw=max(f['rect'][2]for f in m['frames']);th=max(f['rect'][3]for f in m['frames']);cv=Image.new('RGB',(tw*4,(th+35)*2),'#203345');dr=ImageDraw.Draw(cv)
 for i,f in enumerate(m['frames']):
  x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));z.save(D/f'pose-{i}.png');xx=i%4*tw;yy=i//4*(th+35);cv.paste(z,(xx,yy+30),z);dr.text((xx+5,yy+5),str(i)+' native '+str((w,h)),fill='white')
 cv.save(D/'all8-native.png');print('Prepared private',q['id'],m['sha256'])
