from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib
B=Path('/workspace/work/polish2206');m=json.load(open(B/'packed-v4/bane-noel-combat.json'));a=json.load(open(B/'annotations-v4/bane-noel-combat.json'));assert not m['requiresReview']and m['sha256']==a['sourceSha256'];im=Image.open(m['source']).convert('RGBA');D=B/'v135-bane-noel-slam-native';D.mkdir(exist_ok=True);rows=[]
for i in range(8):
 f=m['frames'][i+16];x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));dest=D/f'{i}.png';z.save(dest);rows.append(dict(frame=i,path=str(dest),rawSha256=f['rawSha256'],rawIndex=f['rawIndex'],width=w,height=h,sourceCellPixelSha256=hashlib.sha256(z.tobytes()).hexdigest(),pngSha256=hashlib.sha256(dest.read_bytes()).hexdigest(),q=a['frames'][i+16],reviewed=False))
for batch in range(2):
 cv=Image.new('RGB',(800,1140),'#203345');d=ImageDraw.Draw(cv)
 for j,row in enumerate(rows[batch*4:batch*4+4]):
  z=Image.open(row['path']).convert('RGBA');x=j%2*400;y=j//2*570;cv.paste(z,(x+5,y+35),z);d.text((x+5,y+5),f'BaneNoel slam{row["frame"]} native{z.width}x{z.height}',fill='white');d.text((x+5,y+19),f'auto sole{row["q"]["sole"]} alpha{row["q"]["alphaBottom"]}',fill='grey')
 cv.save(B/f'v135-bane-noel-slam-native-{batch}.png')
(B/'v135-bane-noel-slam-proposals.json').write_text(json.dumps(rows,indent=2)+'\n');print([(r['frame'],r['width'],r['height'],r['q']['sole'],r['q']['face']['eye'])for r in rows])
