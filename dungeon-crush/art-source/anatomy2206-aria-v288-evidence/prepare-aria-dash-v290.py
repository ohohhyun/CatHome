from pathlib import Path
import json,hashlib,os,shutil,importlib.util
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');raw=Path('/workspace/generated_images/exec-2f78d03b-c664-4766-9b39-e2b5f6914d12.png');h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();inputs=json.load(open(B/'v290-actual-image-inputs.json'));public=[]
for p in[raw,*[Path(q['path'])for q in inputs]]:
 d=R/'art-source/anatomy2206/incomplete-action-sources'/p.name
 if not d.exists():
  try:os.link(p,d)
  except OSError:shutil.copyfile(p,d)
 assert h(p)==h(d)
 if p!=raw:public.append(dict(path=str(d.relative_to(R)),sha256=h(d)))
q=dict(id='aria-dash-native-v290',kind='movement-part',basic=True,role='aria',bank='dash',columns=3,rows=3,standingProbeIndices=[8],targetAsset='aria-movement',offset=24,includeIndices=list(range(8)),mattePolicy='color-aware-v2',packingScale=1,path=str(raw),preferred=1290,approved=False,rejected=False,notPacked=True,rawSha256=h(raw),rawBytes=raw.stat().st_size,actualImageInputs=inputs,repairReason='V287 unchanged strict scoped anatomy test failed dash face-size .9 vs canonical. Requested localized 8-9percent anatomical head correction at unchanged eye centers and fixed adult body/limb geometry. Request did not automatically approve alpha, geometry, head or motion; all fresh measurements and actual transition review required.')
(B/'generation-aria-dash-native-v290.json').write_text(json.dumps(q,indent=2)+'\n');pub=dict(q,path=str((R/'art-source/anatomy2206/incomplete-action-sources'/raw.name).relative_to(R)),actualImageInputs=public);(R/'art-source/anatomy2206-in-progress-v11/aria-dash-native-v290.json').write_text(json.dumps(pub,indent=2)+'\n')
spec=importlib.util.spec_from_file_location('p',B/'prepare-art-v4.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);job={k:v for k,v in q.items()if k not in['targetAsset','offset','includeIndices']};job['id']='qa-aria-dash-v290';m=p.pack(job,[]);assert not m['requiresReview'],m['requiresReview'];print('Prepared isolated nine-cell source, no production integration',m['sha256'])
