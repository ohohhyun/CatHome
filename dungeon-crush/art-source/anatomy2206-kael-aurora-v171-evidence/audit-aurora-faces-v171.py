from pathlib import Path
import json,importlib.util,copy
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');m=json.load(open(B/'packed-v4/qa-kael-aurora-combat-v171.json'));a=json.load(open(B/'v171-aurora-source-audit.json'));spec=importlib.util.spec_from_file_location('face',R/'tools/audit-anatomy-heads.py');t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t);t.DEST=Path('/dev/shm/dungeon-crush-2206/v171-aurora-combat/facial');t.DEST.mkdir(exist_ok=True)
meta=dict(originalFile=m['source'],originalSha256=m['sha256'],cells=[f['rect']for f in m['frames']]);neutral=t.review['looks']['kael-aurora']['banks']['reaction'][0];banks={n:copy.deepcopy(a['contacts'][i*8:i*8+8])for i,n in enumerate(['combo0','combo1','combo2','cast'])}
for raw,d in a['physicalModels'].items():t.review['models'][raw]=dict(reference=d['reference'])
out=[]
for mode in ['old-canonical','new-source-continuity']:
 id='qa-aurora171-face-'+mode
 if mode=='old-canonical':
  n=neutral;move=t.assets['kael-aurora-movement']
 else:
  n=copy.deepcopy(a['contacts'][0]);n['sourceFrame']=8;move=copy.deepcopy(meta);move['cells'][8]=meta['cells'][0] #Read-only virtual index8 alias: authoring helper hardcodes neutral8; original cell0 unchanged.
 for kind in['movement','locomotion']:t.assets[id+'-'+kind]=move
 t.assets[id+'-combat']=meta;t.review['looks'][id]=dict(banks=dict(reaction=[n],**banks));out.append(t.check(id))
(B/'v171-independent-face-audit.json').write_text(json.dumps(dict(approved=False,sourceSha256=m['sha256'],scope='Additional sourceface diagnostic at fixed independentbody units; does not replace either oldcanonical skull gate or visual acceptance. Newneutral sourcecell0 has read-only virtualcell8alias because existing authoringhelper requires8; sourcepixels unmodified.',records=out),indent=2)+'\n')
for r in out:print(r['id'],[(q['bank'],q['frame'],q['scale'],q['score'])for q in r['rows']if q['frame']in[0,7]])
