from pathlib import Path
from PIL import Image,ImageDraw
import subprocess,json,hashlib
B=Path('/workspace/work/polish2206');D=Path('/dev/shm/dungeon-crush-2206/v255-live-frame-review');D.mkdir(parents=True,exist_ok=True);rows=[]
for kind in ['run']:
 src=Path('/dev/shm/dungeon-crush-2206')/f'v251-live-{kind}/live-{kind}.webm'; dur=float(json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(src)]))['format']['duration']);start=dur-7.2
 temp=Path('/dev/shm/dungeon-crush-2206')/f'v255-{kind}';temp.mkdir(exist_ok=True)
 subprocess.run(['ffmpeg','-v','error','-ss',str(start),'-i',str(src),'-t','7.2','-vf','fps=10,crop=430:280:410:200','-frames:v','72',str(temp/'%03d.png')],check=True)
 frames=sorted(temp.glob('*.png')); assert len(frames)==72
 for p in range(3):
  cv=Image.new('RGB',(430*5,302*5),'#182538');dr=ImageDraw.Draw(cv)
  for i,f in enumerate(frames[p*24:(p+1)*24]):
   x=i%5*430;y=i//5*302;cv.paste(Image.open(f),(x,y+22));dr.text((x+5,y+4),f'{kind} {p*24+i:02} video t={start+(p*24+i)/10:.2f}s',fill='white')
  dest=D/f'{kind}-native-video-page-{p}.png';cv.save(dest)
 rows.append(dict(kind=kind,videoSha256=hashlib.sha256(src.read_bytes()).hexdigest(),duration=dur,start=start,count=len(frames),fps=10,crop=[410,200,430,280],scope='Native video pixels cropped, no rescale/pose edit. Actual held joystick and equip. Visual review required; not source/root acceptance.'))
(D/'manifest.json').write_text(json.dumps(rows,indent=2));print('Captured 72 current-run native video frames; 3 pages to inspect.')
