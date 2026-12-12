from pathlib import Path
import json,hashlib,copy,shutil,subprocess
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');P=Path('/dev/shm/dungeon-crush-2206/previews/rin-lunar-v341');Q=Path('/dev/shm/dungeon-crush-2206/rin-gait-promotion-v363');E=R/'art-source/anatomy2206-rin-lunar-gait-v364-evidence';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();read=lambda p:json.load(open(p))
plan=read(B/'v363-promotion-plan.json');assert plan['approvedForProduction']and not plan['releaseApproved'];report=R/'art-source/anatomy2206-rin-lunar-gait-approval-v370.json';assert read(report)['approvedSelectedGaitSources']and not read(report)['productionIntegrated']
protected=read(B/'v285-historical-qa-sparse-checkout.json')['protectedRootSha256'];assert all(sha(R.parent/f)==h for f,h in protected.items())
def paid(b):s=(b/'app/src/main/assets/premium-art-data.js').read_text();return json.JSONDecoder().raw_decode(s.split('window.DungeonPremiumArtData=',1)[1])[0]
a=paid(R);b=paid(Q);check=copy.deepcopy(b)
for name in['walk','run']:check['costumes']['rin-lunar']['banks'][name]=a['costumes']['rin-lunar']['banks'][name]
assert check==a
for f in['app/src/main/assets/actors.js','app/src/main/assets/premium-art.js','app/src/main/assets/engine.js','app/src/main/assets/motion.js']:assert sha(R/f)==sha(P/f)
unchanged={f:sha(R/f)for f in['app/src/main/assets/actors.js','app/src/main/assets/premium-art.js','app/src/main/assets/engine.js','app/src/main/assets/motion.js','premium-art-sources.json']}
for f,key in [('art-source/anatomy2206-review.json','looks')]:
 a=read(R/f)[key];b=read(Q/f)[key];assert all(a[k]==b[k]for k in a if k!='rin-lunar');assert all(a['rin-lunar']['banks'][k]==b['rin-lunar']['banks'][k]for k in a['rin-lunar']['banks']if k not in['walk','run'])
for f,key in [('art-source/anatomy2206-head-core-diagnostic.json','records'),('art-source/anatomy2206-head-calibration.json','looks'),('locomotion-review.json','looks')]:
 a=read(R/f)[key];b=read(Q/f)[key];assert [q for q in a if q['id']!='rin-lunar']==[q for q in b if q['id']!='rin-lunar']
a=read(R/'art-source/anatomy2206-head-pixels.json');b=read(Q/'art-source/anatomy2206-head-pixels.json');assert [q for q in a if q['id']!='rin-lunar']==[q for q in b if q['id']!='rin-lunar']
files=[(Q,q)for q in plan['preparedFiles']]+[(P,q)for q in plan['assets']+plan['probes']+plan['fixtures']];assert len({q['file']for _,q in files})==len(files)
for base,q in files:assert sha(base/q['file'])==q['sha256']
before={q['file']:sha(R/q['file'])if(R/q['file']).exists()else None for _,q in files}
for base,q in files:
 dest=R/q['file'];dest.parent.mkdir(parents=True,exist_ok=True);tmp=dest.with_name(dest.name+'.v375.tmp');shutil.copyfile(base/q['file'],tmp);assert sha(tmp)==q['sha256'];tmp.replace(dest)
assert all(sha(R.parent/f)==h for f,h in protected.items());assert all(sha(R/f)==h for f,h in unchanged.items())
j=read(report);j['productionIntegrated']=True;j['integrationEvidence']=str((E/'promotion-v375.json').relative_to(R));report.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
proof=dict(productionIntegrated=True,approvedWholeLook=False,releaseApproved=False,baseCommit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),files=[dict(**q,previousSha256=before[q['file']])for _,q in files],other35RuntimeLooksAndRinLunar6NonGaitBanksUnchanged=True,unchangedFiles=unchanged,protectedOriginalFiles=protected,scope='Only selected native8run and walk/run registration/source tests integrated into unreleased branch. Whole source/combat/selection/native/hardware failures remain. No APK.')
(E/'promotion-v375.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n');index=read(E/'retention-index.json');index['productionIntegrated']=True;index['evidence']=[dict(file=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size)for p in sorted(E.iterdir())if p.name!='retention-index.json'];(E/'retention-index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n');print('Installed',len(files),'exact selected files; other35looks/6nongait banks/code and30original app files preserved. No APK.')
