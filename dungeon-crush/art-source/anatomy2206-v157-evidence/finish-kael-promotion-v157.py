from pathlib import Path
import json,hashlib
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');P=Path('/dev/shm/dungeon-crush-2206/previews/kael-v157');SNAP=B/'v157-before-production'
f='art-source/anatomy2206-review.json';a=json.load(open(R/f));b=json.load(open(P/f));x=a['looks']['kael'];y=b['looks']['kael'];key=lambda q:(q['bank'],q['rawSha256']);assert sorted(x['clipCalibration'],key=key)==sorted(y['clipCalibration'],key=key);x['clipCalibration']=y['clipCalibration'];assert x==y;(R/f).write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
f='art-source/anatomy2206-head-calibration.json';a=json.load(open(R/f));b=json.load(open(P/f));x=next(q for q in a['looks']if q['id']=='kael');y=next(q for q in b['looks']if q['id']=='kael');assert sorted(x['calibration'],key=key)==sorted(y['calibration'],key=key);x['calibration']=y['calibration'];assert x==y;(R/f).write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
# Continue only the postcondition section after the unordered-set serialization assertion.
s=(B/'promote-kael-v157.py').read_text();tail=s[s.index("x=json.load(open(SNAP/'art-source/anatomy2206-review.json'))"):];exec(compile(tail,'<promotion-postconditions>','exec'),globals());print('Only order of equal calibration rows canonicalized to viewed candidate; no values or thresholds changed.')
