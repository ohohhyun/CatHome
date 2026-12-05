from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,os,importlib.util
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v179-aurora-states');D.mkdir(exist_ok=True);sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
base='exec-546498a8-1e5d-4fc4-a49a-23bbe3d97d2e.png';walk='exec-6f4634af-031b-4149-ac2e-292c3381fd5d.png';run='exec-579a8764-78aa-49dd-ba0d-d080c633ec30.png'
configs=[
(172,'reaction','exec-2ab65649-4a12-46e4-ac2a-523b66757f3d.png',4,2,8,list(range(8)),[0,1,2,3],[base]),
(173,'dash','exec-65a3d089-97bf-406f-acd7-ce1dea397f07.png',3,2,20,list(range(4)),[4,5],[base]),
(174,'jump','exec-921ad431-72d9-4176-87ec-b867190055db.png',3,2,16,list(range(4)),[4,5],[base]),
(175,'walk-first',walk,3,2,0,list(range(4)),[4,5],[base]),
(176,'walk-opposite','exec-5c60ef35-6916-4b3f-a6b9-4211f7b1dd21.png',3,2,4,list(range(4)),[4,5],[walk,base]),
(177,'run-first',run,3,2,8,list(range(4)),[4,5],[walk,base]),
(178,'run-opposite','exec-40014b67-2abf-44d7-a83d-b21eb6888c81.png',3,2,12,list(range(4)),[4,5],[run])]
spec=importlib.util.spec_from_file_location('packer',B/'prepare-art-v4.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);out=[]
for version,name,fn,cols,nrows,offset,indices,guards,inputs in configs:
 raw=Path('/workspace/generated_images')/fn;dst=R/'art-source/anatomy2206/incomplete-action-sources'/fn
 if not dst.exists():os.link(raw,dst)
 assert sha(raw)==sha(dst)
 isloc=name.startswith(('walk','run'));id=f'kael-aurora-{name}-native-v{version}';q=dict(id=id,kind='locomotion-part'if isloc else'movement-part',basic=False,columns=cols,rows=nrows,preferred=1000+version,targetAsset='kael-aurora-'+('locomotion'if isloc else'movement'),offset=offset,includeIndices=indices,standingProbeIndices=guards,packingScale=1,mattePolicy='color-aware-v2',path=str(raw),approved=False,rejected=False,notPacked=True,actualImageInputs=[dict(path=str(Path('/workspace/generated_images')/n),sha256=sha(Path('/workspace/generated_images')/n))for n in inputs],generationInputs=f'Exactly{len(inputs)}actualimage inputs listedbySHA.',repairReason='Unify current new combat159/168/170/166 adult body/material/physicalheight with idle/hurt/landing/down/jump/dash/walk/run. Exact sourceparts only; leg-depth/boots/eyes/body/head/edges/actual continuous state/rendering review pending. No production approval.')
 (B/f'generation-{id}.json').write_text(json.dumps(q,indent=2)+'\n');pub=dict(q,path=str(dst.relative_to(R)),rawSha256=sha(raw),rawBytes=raw.stat().st_size,actualImageInputs=[dict(path='art-source/anatomy2206/incomplete-action-sources/'+n,sha256=sha(Path('/workspace/generated_images')/n))for n in inputs]);(R/f'art-source/anatomy2206-in-progress-v11/{id}.json').write_text(json.dumps(pub,indent=2)+'\n')
 job=dict(q,id=f'qa-aurora-{name}-v{version}',kind='locomotion'if isloc else'movement');job.pop('targetAsset');job.pop('offset');job.pop('includeIndices');m=p.pack(job,[]);out.append(dict(version=version,name=name,id=job['id'],model=m,part=q))
 if m['requiresReview']:print('EXTRACTION FAILED',name,m['requiresReview']);continue
 im=Image.open(m['source']).convert('RGBA');tw=max(f['rect'][2]for f in m['frames']);th=max(f['rect'][3]for f in m['frames']);cv=Image.new('RGB',(tw*cols,(th+35)*nrows),'#203345');dr=ImageDraw.Draw(cv)
 for i,f in enumerate(m['frames']):
  x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));z.save(D/f'{name}-{i}.png');xx=i%cols*tw;yy=i//cols*(th+35);cv.paste(z,(xx,yy+30),z);dr.text((xx+5,yy+5),f'{name}/{i} native{w}x{h}',fill='white')
 cv.save(D/f'{name}-native.png')
(B/'v179-selected-models.json').write_text(json.dumps(out,indent=2)+'\n');print('Prepared7isolated source QA models; production/global109 modelreport untouched.')
