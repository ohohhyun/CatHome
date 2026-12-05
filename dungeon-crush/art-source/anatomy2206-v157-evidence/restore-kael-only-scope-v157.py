from pathlib import Path
import json,sys,copy
before=Path(sys.argv[1]).resolve();dest=Path(sys.argv[2]).resolve();assert before!=dest;read=lambda root,p:json.loads((root/p).read_text());write=lambda root,p,j:(root/p).write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
f='app/src/main/assets/actors.js';old=(before/f).read_text();text=(dest/f).read_text();start=text.index('const DATA=')+len('const DATA=');d,n=json.JSONDecoder().raw_decode(text[start:]);prior=json.JSONDecoder().raw_decode(old.split('const DATA=',1)[1])[0];d['heroes'][1:]=prior['heroes'][1:];d['enemies']=prior['enemies'];d['ultimates']=prior['ultimates'];(dest/f).write_text(text[:start]+json.dumps(d,separators=(',',':'))+text[start+n:]);f='app/src/main/assets/premium-art-data.js';(dest/f).write_bytes((before/f).read_bytes())
f='art-source/anatomy2206-review.json';a=read(before,f);b=read(dest,f)
for id in a['looks']:
 if id!='kael':b['looks'][id]=a['looks'][id]
otherraws={q['rawSha256']for id,l in a['looks'].items()if id!='kael'for points in l['banks'].values()for q in points}
for raw in otherraws:b['models'][raw]=a['models'][raw]
b['method']='Reviewed native source parts and physical registration applied only to basic Kael; all other35 runtime look banks and prior look records preserved.';write(dest,f,b)
f='art-source/anatomy2206-head-calibration.json';a=read(before,f);b=read(dest,f);old={q['id']:q for q in a['looks']};b['looks']=[q if q['id']=='kael'else old[q['id']]for q in b['looks']];write(dest,f,b)
f='art-source/anatomy2206-root-registration.json';a=read(before,f);b=read(dest,f);b['banks']=[q for q in a['banks']if q['id']!='kael']+[q for q in b['banks']if q['id']=='kael'];b['reviewedNonLocomotionLooks']=sorted(set(a.get('reviewedNonLocomotionLooks',[]))|{'kael'});b['method']='Only basic Kael roots changed by this checkpoint; all35 other look source roots and reviewed registration evidence preserved.';write(dest,f,b)
B=Path('/workspace/work/polish2206');prefix=(B/'update-reviews.py').read_text().split('# Keep the existing enemy')[0].replace("Path('/workspace/work/CatHome/dungeon-crush')",'Path('+repr(str(dest))+')');exec(compile(prefix,'<scoped-reviews>','exec'),{})
for f,key in [('art-source/premium-body-calibration.json','costumes')]:assert read(before,f)[key]==read(dest,f)[key],f
assert (before/'app/src/main/assets/premium-art-data.js').read_bytes()==(dest/'app/src/main/assets/premium-art-data.js').read_bytes()
print('Restored exact other35 runtime look banks and prior review/calibration records; only basic Kael changes.')
