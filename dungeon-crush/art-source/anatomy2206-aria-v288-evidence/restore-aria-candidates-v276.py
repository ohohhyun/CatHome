from pathlib import Path
from PIL import Image
import json,hashlib,importlib.util,numpy as np,io,os
B=Path('/workspace/work/polish2206');s=importlib.util.spec_from_file_location('lib',B/'packed-atlas-cache-lib-v264.py');lib=importlib.util.module_from_spec(s);s.loader.exec_module(lib);sha=lambda b:hashlib.sha256(b).hexdigest();saved=[]
for kind in['movement','combat','locomotion']:
 m=json.load(open(B/f'packed-v4/aria-{kind}.json'));p=Path(m['source']);raw=lib.reconstruct(m);assert sha(raw)==m['sha256'];target=p.resolve();assert str(target).startswith('/dev/shm/')or(p.is_file()and p.read_bytes()==raw)
 if not target.exists():target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
 for model in m['models']:
  job=dict(id='exact-probe-rebuild',path=model['rawPath'],kind=model['kind'],basic=model['basic'],columns=model['columns'],rows=model['rows'],packingScale=model.get('uniformResolutionScale',1),mattePolicy=model.get('mattePolicy'),componentOwnership=model.get('componentOwnership','nearest-whole-figure'));_,(ff,_)=lib.p.extract(job)
  for probe in model['probes']:
   p=Path(probe['path']);ann=json.load(open(B/'annotations-v4'/('probe-'+p.stem+'.json')))
   if p.exists():assert sha(p.read_bytes())==ann['sourceSha256'];continue
   z=ff[probe['index']]['image'];h,w=z.shape[:2];cv=np.zeros((h+20,w+20,4),np.uint8);cv[10:10+h,10:10+w]=z;buf=io.BytesIO();Image.fromarray(cv).save(buf,'PNG');raw=buf.getvalue();assert sha(raw)==ann['sourceSha256'];target=Path('/dev/shm/dungeon-crush-2206/v276-probes')/p.name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);p.unlink(missing_ok=True);p.symlink_to(target);saved.append(dict(file=str(p),sha256=sha(raw)))
 print('Restored exactAria',kind,flush=True)
(B/'v276-restored-probes.json').write_text(json.dumps(saved,indent=2)+'\n')
