from pathlib import Path
import json,hashlib
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');G=Path('/workspace/generated_images');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rows=[];inputs=[]
for f in sorted((R/'art-source/anatomy2206-in-progress-v11').glob('*.json')):
 q=json.load(open(f));p=Path(q['path']);p=p if p.is_absolute()else R/p;assert p.is_file(),p;h=sha(p);assert h==q['rawSha256'];orig=G/p.name;assert orig.is_file()and sha(orig)==h,(f,'originalmissing/mismatch')
 for v in q.get('actualImageInputs',[]):
  z=Path(v['path']);z=z if z.is_absolute()else R/z;assert z.is_file(),(f,z);assert sha(z)==v['sha256'],(f,'input mismatch',z);inputs.append(dict(metadata=str(f.relative_to(R)),path=v['path'],sha256=v['sha256']))
 rows.append(dict(metadata=str(f.relative_to(R)),id=q['id'],kind=q['kind'],rawSha256=h,rawBytes=p.stat().st_size,approved=q.get('approved',False),rejected=q.get('rejected'),preferred=q.get('preferred')))
result=dict(records=len(rows),unique=len({q['rawSha256']for q in rows}),rejected=sum(q['rejected']is True for q in rows),actualInputs=len(inputs));assert(result['records'],result['unique'],result['rejected'])==(304,301,73),result
(B/'v217-source-records.json').write_text(json.dumps(rows,indent=2)+'\n');(B/'v217-source-hash-verification.json').write_text(json.dumps(dict(passed=True,**result,allPublicPNGsMatchGeneratedOriginals=True,actualImageInputs=inputs),indent=2)+'\n');print('PASS',result)
