from pathlib import Path
from PIL import Image
import json,hashlib,sys
B=Path('/workspace/work/polish2206');version=sys.argv[1];rawSha=sys.argv[2];s={};exec((B/'annotate-models-v4.py').read_text().split('\ntry:\n')[0],s)
m=json.load(open(B/'packed-v4/bane-noel-combat.json'));a=json.load(open(B/'annotations-v4/bane-noel-combat.json'));assert m['sha256']==a['sourceSha256'];im=Image.open(m['source']).convert('RGBA');out=[]
try:
 for i in [19,20,21]:
  f=m['frames'][i];assert f['rawSha256']==rawSha;x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));p=B/f'v{version}-bane-noel-pose-{i}.png';z.save(p);bg=Image.new('RGBA',z.size,'#203345');bg.alpha_composite(z);bg.convert('RGB').save(B/f'v{version}-bane-noel-pose-{i}-view.png');out.append(dict(index=i,rawIndex=f['rawIndex'],path=str(p),rawSha256=f['rawSha256'],q=a['frames'][i],width=w,height=h,sourceCellPixelSha256=hashlib.sha256(z.tobytes()).hexdigest()))
 probe=next(q for q in m['models']if q['rawSha256']==rawSha)['probes'][0];p=Path(probe['path']);z=Image.open(p).convert('RGBA');q=s['detect'](z,True);bg=Image.new('RGBA',z.size,'#203345');bg.alpha_composite(z);bg.convert('RGB').save(B/f'v{version}-bane-noel-upright-native.png');report=dict(packedSha256=m['sha256'],probe=dict(**probe,q=q,sha256=hashlib.sha256(p.read_bytes()).hexdigest()),poses=out);(B/f'v{version}-bane-noel-native-proposals.json').write_text(json.dumps(report,indent=2)+'\n');print('probe',q['face']['eye'],q['sole']);print('poses',[(r['index'],r['width'],r['height'],r['q']['face']['eye'],r['q']['sole'])for r in out])
finally:s['pose'].close()
