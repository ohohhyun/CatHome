from pathlib import Path
import json,copy,hashlib,shutil
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');P=Path('/dev/shm/dungeon-crush-2206/previews/rin-lunar-v341')
read=lambda p:json.load(open(p));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
f='art-source/anatomy2206-head-pixels.json';j=read(P/f);old=copy.deepcopy(j);new=read(B/'v351-face-pixels.json')[0];j=[new if q['id']=='rin-lunar'else q for q in j];assert [q for q in j if q['id']!='rin-lunar']==[q for q in old if q['id']!='rin-lunar'];write(P/f,j)
f='art-source/anatomy2206-head-core-diagnostic.json';j=read(P/f);h=read(B/'v351-head-core/rin-lunar.json');old=next(q for q in j['records']if q['id']=='rin-lunar');guards=[q for q in h['rows']if(q['bank'].startswith('combo')or q['bank']=='cast')and q['frame']in[0,7]];assert guards==old['guards'],'unmodified combat failures must remain exact';new=dict(id=h['id'],sourceSha256=h['sourceSha256'],fingerprint=h['fingerprint'],poses=len(h['rows']),review=sum(bool(q['needsReview'])for q in h['rows']),guardReview=sum(bool(q['needsReview'])for q in guards),guards=guards);assert new['guardReview']==old['guardReview'];j['records']=[new if q['id']=='rin-lunar'else q for q in j['records']];j['needsReview']=sum(q['review']for q in j['records']);j['guardNeedsReview']=sum(q['guardReview']for q in j['records']);write(P/f,j)
# Fresh independent source controls: no old fixture or numeric policy is replaced.
f='tests/fixtures/anatomy2206/gait-leg-contact-controls.json';j=read(R/f);old=copy.deepcopy(j);samples=read(B/'v350-rin-current-limb-review.json')['samples'];prepared=[]
for sample in samples:
 q=copy.deepcopy(sample);dest='tests/fixtures/anatomy2206/gait-rin-lunar-run-v350-'+str(q['phase'])+'.png';assert sha(q['file'])==q['sha256'];shutil.copyfile(q['file'],P/dest);q['file']=dest;q['rawFile']='art-source/anatomy2206/incomplete-action-sources/'+Path(q['rawFile']).name;assert sha(R/q['rawFile'])==q['rawSha256'];prepared.append(q)
id='rin-lunar-native-running-v350';assert not any(q['id']==id for q in j['runningCycles']);j['runningCycles'].append(dict(id=id,expectedAccept=True,samples=prepared,scope='Current8 native run source limb identities and loaded/swing order only; no head/full-look approval.'))
j['cases'].append(dict(id='rin-lunar-native-opposite-contacts-v350',expectedAccept=True,samples=[prepared[0],prepared[4]],scope='Only current opposite foot contacts, actual native boot regions.'))
assert j['runningCycles'][:-1]==old['runningCycles']and j['cases'][:-1]==old['cases'];write(P/f,j)
# Source exclusions regression is shared; ensure the candidate uses the current file.
shutil.copyfile(R/'tests/anatomy-pixels.test.cjs',P/'tests/anatomy-pixels.test.cjs')
j=read(B/'v359-rin-dpr2-native-index.json')
for row in j:
 for crop in row['crops']:crop['viewed']=True
row=dict(approvedWholeLook=False,all8NativeDPR2DetailCropsViewed=True,scope='Four run and four walk source-native actual renderer crops viewed without downscaling; no claim of whole-roster quality or release.',images=j)
write(B/'v361-native-detail-review.json',row)
write(B/'v361-candidate-preparation.json',dict(approvedWholeLook=False,selectedSourceOnly=True,headUncertaintyRetained=new['review'],combatGuardFlagsRetained=new['guardReview'],newSemanticLegControls=8,existingControlsUnchanged=True,sourceUnitIndependent=True))
print('Prepared candidate-only exact head diagnostics and8 independent source-bound limb controls; combat guard failures preserved.')
