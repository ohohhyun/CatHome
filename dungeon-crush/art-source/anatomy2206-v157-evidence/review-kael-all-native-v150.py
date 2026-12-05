from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v150-kael-all-native');D.mkdir(exist_ok=True);rows=[]
plan=[('movement','reaction',range(8,16)),('movement','jump',range(16,24)),('movement','dash',[24,26,29,31])]+[('combat',name,range(i*8,i*8+8))for i,name in enumerate(['combo0','combo1','combo2','cast'])]
for kind,bank,indices in plan:
 m=json.load(open(B/'packed-v4'/f'kael-{kind}.json'));a=json.load(open(B/'annotations-v4'/f'kael-{kind}.json'));assert a['sourceSha256']==m['sha256'];im=Image.open(m['source']).convert('RGBA');items=[]
 for i in indices:
  f=m['frames'][i];x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));row=dict(bank=bank,index=i,rawSha256=f['rawSha256'],rawIndex=f['rawIndex'],rect=f['rect'],sourceSha256=m['sha256'],sourceCellPixelSha256=hashlib.sha256(z.tobytes()).hexdigest(),fullNativeFigureViewed=False);rows.append(row);items.append((z,row))
 for k in range(0,len(items),3):
  subset=items[k:k+3];w=max(z.width for z,r in subset);h=max(z.height for z,r in subset);cv=Image.new('RGB',(w*len(subset),h+45),'#1a2938');d=ImageDraw.Draw(cv)
  for n,(z,row)in enumerate(subset):cv.paste(z,(n*w,45),z);d.text((n*w+5,5),f'{bank}/{row["index"]} {z.width}x{z.height}',fill='white');d.text((n*w+5,20),row['rawSha256'][:16]+'/'+str(row['rawIndex']),fill='orange')
  cv.save(D/f'{bank}-native-{k//3}.png')
(B/'v150-kael-all-native-proposals.json').write_text(json.dumps(dict(approved=False,rows=rows,folder=str(D),scope='Native full-figure pages no resampling; not root-motion registration.'),indent=2)+'\n');print('Prepared',len(rows),'native nonlocomotion figures /',len(list(D.glob('*.png'))),'pages')
