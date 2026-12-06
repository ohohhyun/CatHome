from pathlib import Path
from PIL import Image
import importlib.util,json,hashlib,copy,sys
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v243-aurora-full');D.mkdir(parents=True,exist_ok=True);spec=importlib.util.spec_from_file_location('packer',B/'prepare-art-v4.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);p.O=D/'packed-v4';p.O.mkdir(exist_ok=True);(p.O/'probes').mkdir(exist_ok=True);entries=json.load(open(B/'v243-selected-models.json'));by={q['name']:q for q in entries};lookup={}
for e in entries:
 m=e['model'];ann=json.load(open(B/f'annotations-v4/{e["id"]}.json'));assert m['sha256']==ann['sourceSha256'];im=Image.open(m['source']).convert('RGBA')
 for f,q in zip(m['frames'],ann['frames']):
  x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));lookup[(f['rawSha256'],f['rawIndex'])]=dict(q=q,rgbaSha256=hashlib.sha256(z.tobytes()).hexdigest(),size=[w,h],sourceSha256=m['sha256'])
parts={k:copy.deepcopy(v['part'])for k,v in by.items()}
move=[copy.deepcopy(parts[n])for n in['walk-first','walk-opposite','reaction','jump','dash']];loc=[copy.deepcopy(parts[n])for n in['walk-first','walk-opposite','run-first','run-opposite']];models={};reused=[]
for kind,cols,rows,selected in[('movement',4,6,move),('locomotion',4,4,loc)]:
 base=dict(id=f'qa-aurora-full-{kind}-v243',path=selected[0]['path'],kind=kind,basic=False,columns=cols,rows=rows,assemblyOnly=True);m=p.pack(base,selected);assert not m['requiresReview'];im=Image.open(m['source']).convert('RGBA');frames=[]
 for f in m['frames']:
  old=lookup[(f['rawSha256'],f['rawIndex'])];x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));hsh=hashlib.sha256(z.tobytes()).hexdigest();assert old['size']==[w,h]and hsh==old['rgbaSha256'];frames.append(dict(old['q'],index=f['index']));reused.append(dict(kind=kind,index=f['index'],rawSha256=f['rawSha256'],rawIndex=f['rawIndex'],sourceCellPixelSha256=hsh,exactSourceAnnotationReuse=True))
 ann=dict(annotationVersion=2,id=m['id'],sourceSha256=m['sha256'],frames=frames,scope='Every copied annotation proven exact RGBA/dimensions/hash/nativeRaw+index from individually annotated6or8cell original. No landmarks resized or transplanted to different sourcepixels.');(B/f'annotations-v4/{m["id"]}.json').write_text(json.dumps(ann,indent=2)+'\n');models[kind]=m
models['combat']=json.load(open(B/'packed-v4/qa-kael-aurora-combat-v171.json'));(B/'v243-full-models.json').write_text(json.dumps(dict(models=models,reusedAnnotations=reused),indent=2)+'\n');print('Prepared isolated movement24/locomotion16/combat32models, exact40cell annotation reuse; no globalmodel or product changes.')
