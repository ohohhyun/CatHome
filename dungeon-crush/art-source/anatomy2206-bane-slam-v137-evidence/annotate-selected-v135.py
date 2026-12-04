from pathlib import Path
import sys
B=Path('/workspace/work/polish2206');s={};exec((B/'annotate-models-v4.py').read_text().split('\ntry:\n')[0],s)
json=s['json'];Image=s['Image'];hashlib=s['hashlib']
try:
 for id in sys.argv[1:]:
  m=json.load(open(B/'packed-v4'/f'{id}.json'));assert not m['requiresReview'];im=Image.open(m['source']).convert('RGBA');rows=[]
  for f in m['frames']:
   x,y,w,h=f['rect'];r=s['detect'](im.crop((x,y,x+w,y+h)),m['kind']=='combat');r['index']=f['index'];rows.append(r)
  report=dict(annotationVersion=3 if m['kind']=='combat'else 2,id=id,sourceSha256=m['sha256'],models={k:hashlib.sha256((B/v).read_bytes()).hexdigest()for k,v in dict(face='yunet.onnx',pose='pose-landmarker.task').items()},frames=rows,needsFaceReview=[r['index']for r in rows if r['needsFaceReview']],needsGroundReview=[r['index']for r in rows if r['needsGroundReview']]);(B/'annotations-v4'/f'{id}.json').write_text(json.dumps(report,indent=2));print(id,m['sha256'],report['needsFaceReview'],report['needsGroundReview'])
finally:s['pose'].close()
