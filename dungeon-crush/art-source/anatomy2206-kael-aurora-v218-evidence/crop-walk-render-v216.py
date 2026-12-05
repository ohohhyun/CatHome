from PIL import Image,ImageDraw
from pathlib import Path
import json,math
B=Path('/workspace/work/polish2206');D=B/'v214-changed-render';d=json.load(open(B/'v214-actual-full-render.json'));r=d['results'][-1];im=Image.open(D/'walk-desktop-dpr2.png');items=[]
for q in r['renders']:
 p=q['packet'];a=p['args'];m=p['m'];xx=[m['a']*a[4]+m['e'],m['a']*(a[4]+a[6])+m['e']];yy=[m['d']*a[5]+m['f'],m['d']*(a[5]+a[7])+m['f']];box=[math.floor(min(xx))-3,math.floor(min(yy))-3,math.ceil(max(xx))+3,math.ceil(max(yy))+3];assert box[0]>=0 and box[1]>=0 and box[2]<=im.width and box[3]<=im.height;items.append((q,im.crop(box)))
for n in range(4):
 sub=items[n*4:n*4+4];tw=max(z.width for q,z in sub);th=max(z.height for q,z in sub);cv=Image.new('RGB',(tw*4,th+30),'#203345');dr=ImageDraw.Draw(cv)
 for i,(q,z)in enumerate(sub):cv.paste(z,(i*tw,30));dr.text((i*tw+3,4),f'walk/{q["index"]} dir{q["dir"]} actual nativeDPR2',fill='white')
 cv.save(D/f'walk-native-capture-page-{n}.png')
print('All16full source rectangles inside actualDPR2canvas;4native captured pages written.')
