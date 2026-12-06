from pathlib import Path
from PIL import Image,ImageDraw
import json,math,hashlib
B=Path('/workspace/work/polish2206');D=Path('/dev/shm/dungeon-crush-2206/v257-native-dpr2');D.mkdir(parents=True,exist_ok=True);R=Path('/dev/shm/dungeon-crush-2206/v249-aurora-full-render');a=json.load(open(B/'v249-actual-full-render.json'));result=next(r for r in a['results']if r['size']['width']==1920 and r['size']['dpr']==2);rows=[]
for bank in['reaction','walk','run','jump','dash','combo0','combo1','combo2','cast']:
 im=Image.open(R/f'{bank}-desktop-dpr2.png').convert('RGB');selected=[q for q in result['renders']if q['bank']==bank and q['dir']==1];cells=[]
 for q in selected:
  p=q['packet'];m=p['m'];s=p['args'];xx=[m['a']*s[4]+m['e'],m['a']*(s[4]+s[6])+m['e']];yy=[m['d']*s[5]+m['f'],m['d']*(s[5]+s[7])+m['f']];rect=[math.floor(min(xx))-3,math.floor(min(yy))-3,math.ceil(max(xx))+3,math.ceil(max(yy))+3];assert rect[0]>=0 and rect[1]>=0 and rect[2]<=im.width and rect[3]<=im.height,(bank,q['index'],rect);z=im.crop(rect);cells.append((q,z,rect))
 for start in range(0,len(cells),4):
  subset=cells[start:start+4];w=max(z.width for _,z,_ in subset);h=max(z.height for _,z,_ in subset);cv=Image.new('RGB',(w*2,(h+25)*2),'#203345');dr=ImageDraw.Draw(cv)
  for j,(q,z,rect)in enumerate(subset):x=j%2*w;y=j//2*(h+25);cv.paste(z,(x,y+25));dr.text((x+3,y+3),f'{bank}/{q["index"]} ACTUAL PC D2 native pixels',fill='white');rows.append(dict(bank=bank,index=q['index'],dir=1,sourceFile=str(R/f'{bank}-desktop-dpr2.png'),sourceRect=rect,nativeRGBSha256=hashlib.sha256(z.tobytes()).hexdigest(),page=f'{bank}-{start//4}.png',boardRect=[x,y+25,x+z.width,y+25+z.height]))
  cv.save(D/f'{bank}-{start//4}.png')
(D/'index.json').write_text(json.dumps(dict(viewed=False,scope='64rightdirection actual PC DPR2 sourcebody crops from unchanged renderer; exact native screenshot pixels, no resize. Otherdirection numeric128 + actual heldjoystick/video separate.',rows=rows),indent=2)+'\n');print('Cropped64 native actualPC D2 poses, no clip/resize;16pages need views.')
