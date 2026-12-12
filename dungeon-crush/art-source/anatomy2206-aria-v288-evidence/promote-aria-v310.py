from pathlib import Path
import json,hashlib,shutil,subprocess
R=Path('/workspace/work/CatHome/dungeon-crush');B=Path('/workspace/work/polish2206');P=Path('/dev/shm/dungeon-crush-2206/previews/aria-dash-v292');Q=Path('/dev/shm/dungeon-crush-2206/aria-promotion-v301');E=R/'art-source/anatomy2206-aria-v288-evidence'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def data(base):
 s=(base/'app/src/main/assets/actors.js').read_text();return json.JSONDecoder().raw_decode(s[s.index('const DATA=')+len('const DATA='):])[0]
plan=json.load(open(B/'v301-promotion-plan.json'));assert plan['approvedForProduction']and plan['sharedCachePolicy']['validated']and not plan['releaseApproved']
before=data(R);after=data(Q);old=before['heroes'][4];before['heroes'][4]=after['heroes'][4];assert before==after
same=['app/src/main/assets/premium-art-data.js','app/src/main/assets/engine.js','app/src/main/assets/motion.js']
unchanged={f:sha(R/f)for f in same}
for f in same:assert sha(R/f)==sha(P/f)
oldlooks=json.load(open(R/'art-source/anatomy2206-review.json'))['looks'];newlooks=json.load(open(Q/'art-source/anatomy2206-review.json'))['looks'];assert all(oldlooks[k]==newlooks[k]for k in oldlooks if k!='aria')
roots=json.load(open(B/'v285-historical-qa-sparse-checkout.json'));protected=roots.get('protectedOriginalFiles')or roots.get('protectedFiles');print('Original protection index keys',list(roots))
files=[(Q,q)for q in plan['preparedFiles']]+[(P,q)for q in plan['assets']+plan['probes']]
assert len({q['file']for _,q in files})==len(files)
for source,q in files:assert sha(source/q['file'])==q['sha256']
beforeHashes={q['file']:sha(R/q['file'])if(R/q['file']).exists()else None for _,q in files}
for source,q in files:
 dest=R/q['file'];dest.parent.mkdir(parents=True,exist_ok=True);tmp=dest.with_name(dest.name+'.v310.tmp');shutil.copyfile(source/q['file'],tmp);assert sha(tmp)==q['sha256'];tmp.replace(dest)
for f,h in unchanged.items():assert sha(R/f)==h
installed=data(R);installed['heroes'][4]=old;assert installed==data(Path('/dev/shm/dungeon-crush-2206/previews/aria-full-v276'))or all(installed['heroes'][i]==data(P)['heroes'][i]for i in range(6)if i!=4)
report=R/'art-source/anatomy2206-aria-source-approval-v301.json';j=json.load(open(report));j['productionIntegrated']=True;j['integrationEvidence']='art-source/anatomy2206-aria-v288-evidence/promotion-v310.json';report.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
proof=dict(productionIntegrated=True,releaseApproved=False,baseCommit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),files=[dict(**q,previousSha256=beforeHashes[q['file']])for _,q in files],other35RuntimeBankDataAndReviewUnchanged=True,unchangedFiles=unchanged,scope='Only reviewed basicAria source parts/data and shared hero resolution cache. Whole-game anatomy and remaining gait failures still block release.')
(E/'promotion-v310.json').write_text(json.dumps(proof,indent=2)+'\n')
j=json.load(open(E/'retention-index.json'));j['productionIntegrated']=True;j['evidence']=[dict(file=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size)for p in sorted(E.iterdir())if p.name!='retention-index.json'];(E/'retention-index.json').write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n');print('Installed',len(files),'verified files; other35runtime bank data preserved; no APK.')
