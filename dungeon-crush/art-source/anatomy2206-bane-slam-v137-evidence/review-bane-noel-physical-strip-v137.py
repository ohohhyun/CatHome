from pathlib import Path
from PIL import Image,ImageDraw
import json
B=Path('/workspace/work/polish2206');m=json.load(open(B/'packed-v4/bane-noel-combat.json'));a=json.load(open(B/'annotations-v4/bane-noel-combat.json'));old=json.load(open(B/'v134-bane-noel-slam-audit.json'));new=json.load(open(B/'v137-bane-noel-slam-audit.json'));assert m['sha256']==new['packedSha256']==a['sourceSha256'];im=Image.open(m['source']).convert('RGBA');cv=Image.new('RGB',(1280,760),'#203345');d=ImageDraw.Draw(cv)
for i in range(8):
 f=m['frames'][16+i];x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));row=next((q for q in new['contacts']if q['index']==16+i),None);unit=new['unit']if row else old['unit'];sole=row['sole']if row else old['contacts'][i]['proposedSole'];sourceCellWidth=512 if row else 384;root=f['nominalOrigin'][0]+sourceCellWidth/2-f['nativeBBox'][0]+10;scale=260/unit;z=z.resize((round(w*scale),round(h*scale)),Image.Resampling.LANCZOS);xx=i%4*320;yy=i//4*380;cv.paste(z,(round(xx+160-root*scale),round(yy+340-sole*scale)),z);d.line((xx,yy+340,xx+319,yy+340),fill='#72cba1');d.text((xx+5,yy+5),f'slam{i} native density={unit:.3f}',fill='white');d.text((xx+5,yy+19),f'raw {f["rawSha256"][:12]} /{f["rawIndex"]}',fill='white')
cv.save(B/'v137-bane-noel-physical-eight-poses.png')
