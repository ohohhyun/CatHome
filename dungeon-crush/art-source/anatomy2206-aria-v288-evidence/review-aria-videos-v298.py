from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,subprocess
R=Path('/workspace/work/CatHome/dungeon-crush');SRC=R/'art-source/anatomy2206-aria-v288-evidence';O=Path('/dev/shm/dungeon-crush-2206/v298-aria-video-review');O.mkdir(parents=True,exist_ok=True);rows=[]
for kind in['walk','run']:
 source=SRC/(kind+'.webm');dur=float(json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(source)]))['format']['duration']);start=max(0,dur-7.2);D=O/kind;D.mkdir(exist_ok=True);subprocess.run(['ffmpeg','-v','error','-ss',str(start),'-i',str(source),'-t','7.2','-vf','fps=10,crop=430:280:410:200','-frames:v','72',str(D/'%03d.png')],check=True);frames=sorted(D.glob('*.png'));assert len(frames)==72
 for i in range(3):
  part=frames[i*24:(i+1)*24];cv=Image.new('RGB',(2150,1510),'#203747');d=ImageDraw.Draw(cv)
  for j,p in enumerate(part):
   x=j%5*430;y=j//5*302;cv.paste(Image.open(p),(x,y+22));d.text((x+4,y+3),f'{kind} native video {i*24+j:02} t{start+(i*24+j)*.1:.2f}',fill='white')
  cv.save(O/f'{kind}-{i}.png')
 rows.append(dict(kind=kind,videoSha256=hashlib.sha256(source.read_bytes()).hexdigest(),duration=dur,start=start,frames=72,fps=10,crop=[410,200,430,280],viewed=False))
# Native right dodge sequence, dense25Hz frames, including takeoff and full recovery.
source=SRC/'normal-dodge.webm';D=O/'dodge';D.mkdir(exist_ok=True);subprocess.run(['ffmpeg','-v','error','-ss','7.6','-i',str(source),'-t','1.12','-vf','fps=25,crop=680:350:370:145','-frames:v','28',str(D/'%03d.png')],check=True);frames=sorted(D.glob('*.png'));assert len(frames)==28
for start in range(0,28,14):
 cv=Image.new('RGB',(2720,1488),'#203747');d=ImageDraw.Draw(cv)
 for j,p in enumerate(frames[start:start+14]):
  x=j%4*680;y=j//4*372;cv.paste(Image.open(p),(x,y+22));d.text((x+4,y+3),f'DODGE native t{7.6+(start+j)/25:.2f}',fill='white')
 cv.save(O/f'dodge-{start//14}.png')
rows.append(dict(kind='dodge',videoSha256=hashlib.sha256(source.read_bytes()).hexdigest(),start=7.6,frames=28,fps=25,crop=[370,145,680,350],viewed=False));(O/'index.json').write_text(json.dumps(rows,indent=2)+'\n');print('Prepared native continuous video samples: walk72/run72/dodge28. No resize; no audio claim.')
