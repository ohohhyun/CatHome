from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib
P=Path('/dev/shm/dungeon-crush-2206/previews/rin-lunar-v341');O=Path('/dev/shm/dungeon-crush-2206/v360-rin-head-pairs');O.mkdir(parents=True,exist_ok=True);V=json.load(open(P/'art-source/anatomy2206-review.json'))['looks']['rin-lunar'];M={q.get('id'):q for q in json.load(open(P/'generated-art-sources.json'))['assets']};head=json.load(open('/workspace/work/polish2206/v351-head-core/rin-lunar.json'));ims={k:Image.open(P/M['rin-lunar-'+k]['originalFile']).convert('RGBA')for k in['movement','locomotion','combat']}
def crop(bank,idx):
 q=V['banks'][bank][idx];kind='locomotion'if bank in['walk','run']else'movement'if bank in['reaction','jump','dash']else'combat';x,y,w,h=M['rin-lunar-'+kind]['cells'][q['sourceFrame']];z=ims[kind].crop((x,y,x+w,y+h));eye=q['eye'];rad=32*q['reference']/260;z=z.crop(tuple(round(v)for v in[eye[0]-rad,eye[1]-rad,eye[0]+rad,eye[1]+rad])).resize((224,224),Image.Resampling.LANCZOS);cv=Image.new('RGBA',(224,224),'#203747');cv.alpha_composite(z);return cv.convert('RGB')
neutral=crop('reaction',0);rows=[q for q in head['rows']if q['bank']=='run']
for start in range(0,len(rows),12):
 rr=rows[start:start+12];cv=Image.new('RGB',(1920,810),'#203747');d=ImageDraw.Draw(cv)
 for i,q in enumerate(rr):
  x=i%4*480;y=i//4*270;cv.paste(neutral,(x+5,y+44));cv.paste(crop(q['bank'],q['frame']),(x+245,y+44));d.text((x+5,y+5),f'{q["bank"]}/{q["frame"]} scale{q["scale"]} NCC{q["score"]}',fill='white');d.text((x+5,y+23),'Neutral / current pose, SAME physical unit',fill='white')
 cv.save(O/f'head-pairs-{start//12}.png')
(O/'index.json').write_text(json.dumps(dict(approved=False,sourceSha256=head['sourceSha256'],rows=rows,scope='8selected running uncertainty flags, native source crops at same physical body unit; manual review pending, no threshold changes.'),indent=2)+'\n');print('Prepared8 head comparisons, no automatic flags cleared.')
