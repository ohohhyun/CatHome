from pathlib import Path
import json,shutil,subprocess,sys,hashlib
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');P=Path('/dev/shm/dungeon-crush-2206/previews/kael-v157');SNAP=B/'v157-before-production';assert not SNAP.exists();files=['app/src/main/assets/actors.js','app/src/main/assets/premium-art-data.js','art-source/anatomy2206-review.json','art-source/anatomy2206-head-calibration.json','art-source/anatomy2206-root-registration.json','art-source/anatomy2206-head-pixels.json','art-source/anatomy2206-head-core-diagnostic.json','art-source/premium-body-calibration.json','locomotion-review.json','generated-art-sources.json','premium-art-sources.json','art-source/anatomy2206/atlas-provenance.json']
for name in files:
 d=SNAP/name;d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/name,d)
subprocess.run([sys.executable,str(B/'integrate-reviewed-subset.py'),'--looks','kael','--approvals',str(B/'kael-source-approvals-v157.json')],check=True)
subprocess.run([sys.executable,str(R/'tools/normalize-anatomy-density.py'),'--apply'],check=True)
subprocess.run([sys.executable,str(R/'tools/register-anatomy-roots.py'),'--reviewed-looks','kael'],check=True)
subprocess.run([sys.executable,str(B/'restore-kael-only-scope-v157.py'),str(SNAP),str(R)],check=True)
for name in['art-source/anatomy2206-head-pixels.json','art-source/anatomy2206-head-core-diagnostic.json']:
 current=json.load(open(R/name));final=json.load(open(P/name))
 if isinstance(current,list):
  replacement=next(q for q in final if q['id']=='kael');current=[replacement if q['id']=='kael'else q for q in current]
 else:
  replacement=next(q for q in final['records']if q['id']=='kael');current['records']=[replacement if q['id']=='kael'else q for q in current['records']];current['needsReview']=sum(q['review']for q in current['records']);current['guardNeedsReview']=sum(q['guardReview']for q in current['records'])
 (R/name).write_text(json.dumps(current,ensure_ascii=False,indent=2)+'\n')
def data(root):return json.JSONDecoder().raw_decode((root/'app/src/main/assets/actors.js').read_text().split('const DATA=',1)[1])[0]
a=data(SNAP);b=data(R);candidate=data(P);assert b['heroes'][0]==candidate['heroes'][0];assert b['heroes'][1:]==a['heroes'][1:]and b['enemies']==a['enemies']and b['ultimates']==a['ultimates'];assert(R/'app/src/main/assets/premium-art-data.js').read_bytes()==(SNAP/'app/src/main/assets/premium-art-data.js').read_bytes()
x=json.load(open(SNAP/'art-source/anatomy2206-review.json'));y=json.load(open(R/'art-source/anatomy2206-review.json'));assert all(x['looks'][id]==y['looks'][id]for id in x['looks']if id!='kael');assert y['looks']['kael']==json.load(open(P/'art-source/anatomy2206-review.json'))['looks']['kael']
for kind in['movement','combat','locomotion']:
 p=R/f'art-source/anatomy2206/kael-{kind}.png';assert p.is_file()and not p.is_symlink();m=json.load(open(B/f'packed-v4/kael-{kind}.json'));assert hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256']
for name in['art-source/anatomy2206-head-pixels.json','art-source/anatomy2206-head-core-diagnostic.json']:
 old=json.load(open(SNAP/name));new=json.load(open(R/name));old=old if isinstance(old,list)else old['records'];new=new if isinstance(new,list)else new['records'];assert {q['id']:q for q in old if q['id']!='kael'}=={q['id']:q for q in new if q['id']!='kael'}
report=R/'art-source/anatomy2206-kael-source-approval-v157.json';j=json.load(open(report));j.update(productionIntegrated=True,other35RuntimeAndReviewRecordsUnchanged=True,runtimeChangeScope='Only basicKael3sourceatlases andhero0banks. All30paid banks,filebytes andother5base banks preserved. Wholegame/release remains unapproved.');report.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n');print('Integrated only reviewed basicKael68activeposes; exact other35runtime/review/head records preserved; NO release approval.')
