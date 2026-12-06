from pathlib import Path
import json,hashlib,os,importlib.util,sys,shutil
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');old=json.load(open(B/sys.argv[1]));ver=int(sys.argv[2]);raw=Path(sys.argv[3]);inputs=[Path(p)for p in sys.argv[4:]];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();newid=old['id'].split('-native-v')[0]+'-native-v'+str(ver);newid=newid.replace('-head-head','-head');q=dict(old,id=newid,path=str(raw),preferred=1000+ver,approved=False,rejected=False,notPacked=True,actualImageInputs=[dict(path=str(p),sha256=sha(p))for p in inputs],generationInputs=f'Exactly{len(inputs)} actualimageinputs, SHA-bound.',repairReason='Further head-only correction after independent facepixel gate failure. Fixed adult body/limb geometry and near/far leg identity requested; NOT approved until strict source extraction, actual upright units, both head diagnostics, native geometry/leg semantics and actual rendering/transitions pass.');q.pop('rejectionReason',None);pubInputs=[]
for p in [raw,*inputs]:
 dest=R/'art-source/anatomy2206/incomplete-action-sources'/p.name
 if not dest.exists():
  try:os.link(p,dest)
  except OSError:shutil.copyfile(p,dest)
 assert sha(p)==sha(dest)
 if p!=raw:pubInputs.append(dict(path=str(dest.relative_to(R)),sha256=sha(dest)))
(B/f'generation-{newid}.json').write_text(json.dumps(q,indent=2)+'\n');pub=dict(q,path='art-source/anatomy2206/incomplete-action-sources/'+raw.name,rawSha256=sha(raw),rawBytes=raw.stat().st_size,actualImageInputs=pubInputs);(R/f'art-source/anatomy2206-in-progress-v11/{newid}.json').write_text(json.dumps(pub,indent=2)+'\n')
spec=importlib.util.spec_from_file_location('p',B/'prepare-art-v4.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);job=dict(q,id='qa-aurora-head-v'+str(ver),kind='locomotion'if'locomotion'in old['kind']else'movement');[job.pop(k,None)for k in['targetAsset','offset','includeIndices']];m=p.pack(job,[]);assert not m['requiresReview'];print('New isolated',m['id'],'unapproved')
