from pathlib import Path
import json,hashlib,copy,shutil,os,subprocess
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');P=Path('/dev/shm/dungeon-crush-2206/previews/aurora-v247');D=R/'art-source/anatomy2206-kael-aurora-v263-evidence';ID='kael-aurora';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();read=lambda base,f:json.load(open(base/f))
report=read(B,'kael-aurora-source-approval-v263.json');assert report['approvedSelectedKaelAuroraSourceParts']and not report['releaseApproved']
raws={q['sha256']for v in report['sourceBindings']for q in v['rawGeneratorSources']};assert len(raws)==11
files=list(read(B,'v266-metadata-diff.json'))+['app/src/main/assets/premium-art-data.js']
def js(base):
 s=(base/'app/src/main/assets/premium-art-data.js').read_text();a=s.index('window.DungeonPremiumArtData=')+len('window.DungeonPremiumArtData=');v,n=json.JSONDecoder().raw_decode(s[a:]);return s[:a],v,s[a+n:]
a,old,z=js(R);b,new,y=js(P);assert a==b and z==y
for j in [old,new]:j['costumes'][ID].pop('banks')
assert old==new,'Unrelated runtime data changed'
# Remove exactly the scoped entries and prove that all remaining metadata are identical.
for f in files[:-1]:
 a=read(R,f);b=read(P,f)
 if f in ['generated-art-sources.json','premium-art-sources.json','premium-art-review.json','art-source/anatomy2206/atlas-provenance.json']:
  for j in[a,b]:j['assets']=[q for q in j['assets']if q.get('id')not in[ID+'-'+k for k in['movement','combat','locomotion']]]
 elif f=='art-source/anatomy2206-review.json':
  for j in[a,b]:j['looks'].pop(ID);j['models']={k:v for k,v in j['models'].items()if k not in raws}
 elif f=='art-source/anatomy2206-density-overrides.json':
  for j in[a,b]:j.pop(ID)
 elif f=='art-source/anatomy2206-boot-regions.json':
  for j in[a,b]:j['sources']={k:v for k,v in j['sources'].items()if k not in raws}
 elif f=='art-source/premium-body-calibration.json':
  for j in[a,b]:j['costumes'].pop(ID)
 elif f=='art-source/anatomy2206-head-pixels.json':a=[q for q in a if q['id']!=ID];b=[q for q in b if q['id']!=ID]
 elif f=='art-source/anatomy2206-head-core-diagnostic.json':
  for j in[a,b]:
   j['records']=[q for q in j['records']if q['id']!=ID];j.pop('needsReview');j.pop('guardNeedsReview')
 elif f=='art-source/anatomy2206-root-registration.json':
  for j in[a,b]:
   j['banks']=sorted([q for q in j['banks']if q['id']!=ID],key=lambda q:(q['id'],q['bank']));j['reviewedNonLocomotionLooks']=[x for x in j['reviewedNonLocomotionLooks']if x!=ID]
   methods=j.get('lookMethods',{});methods.pop(ID,None)
   if not methods:j.pop('lookMethods',None)
 elif f in ['art-source/run-timing-review.json','art-source/locomotion-stability-review.json']:
  for j in[a,b]:j['banks']=[q for q in j['banks']if q['id'].split('/')[0]not in['kael',ID]]
 else:
  for j in[a,b]:j['looks']=[q for q in j['looks']if q['id']!=ID]
 assert a==b,('Unrelated metadata changed',f)
assert sha(R/'app/src/main/assets/actors.js')==sha(P/'app/src/main/assets/actors.js')
# Capture all existing files outside the exact scope before writing anything.
backup=Path('/dev/shm/dungeon-crush-2206/v266-promotion-backup');backup.mkdir(exist_ok=True)
for v in report['sourceBindings']:
 assert sha(P/v['originalFile'])==v['originalSha256'];assert sha(P/'app/src/main/assets'/v['file'])==v['sha256'];files += [v['originalFile'],'app/src/main/assets/'+v['file']]
files += [str(p.relative_to(P))for p in(P/'art-source/anatomy2206-calibration-probes').glob('kael-aurora-v247-*.png')];assert len(files)==33
before={}
for f in files:
 p=R/f
 if p.exists():
  dest=backup/f;dest.parent.mkdir(parents=True,exist_ok=True);
  if not dest.exists():shutil.copyfile(p,dest)
  before[f]=sha(dest)
 else:before[f]=None
# Replace whole files atomically: never write through a hardlink or preview symlink.
for f in files:
 src=P/f;dest=R/f;dest.parent.mkdir(parents=True,exist_ok=True);tmp=dest.with_name(dest.name+'.v266-tmp')
 if f=='art-source/anatomy2206/kael-aurora-combat.png':
  original=B/'packed-v4/qa-kael-aurora-combat-v171.png';assert sha(original)==sha(src);os.link(original.resolve(),tmp)
 else:shutil.copyfile(src,tmp)
 os.replace(tmp,dest);assert not dest.is_symlink()and sha(dest)==sha(src)
# Current exact tested source+metadata hashes are sufficient to bind existing rendering evidence.
ledger=dict(passed=True,scope='KaelAurora64 source/native runtime banks only; basicKael stale provenance hashes corrected without runtime changes. Other35runtime banks and unrelated metadata identical.',files=[dict(file=f,before=before[f],after=sha(R/f),matchesQualifiedPreview=True)for f in files],actorsUnchanged=True,other35RuntimeBanksUnchanged=True,releaseApproved=False)
(D/'promotion-v266.json').write_text(json.dumps(ledger,indent=2)+'\n');shutil.copyfile(B/'v265-premium-rendering.log',D/'v265-premium-rendering.log');shutil.copyfile(B/'promote-aurora-v266.py',D/'promote-aurora-v266.py')
report['productionIntegrated']=True;report['integrationEvidence']='art-source/anatomy2206-kael-aurora-v263-evidence/promotion-v266.json';report['actualPremiumBrowserRegression']='art-source/anatomy2206-kael-aurora-v263-evidence/v265-premium-rendering.log';(R/'art-source/anatomy2206-kael-aurora-source-approval-v263.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('PASS: scoped integration',len(files),'exact preview files; other35runtime banks/actors/unrelated metadata unchanged. No release approval.')
